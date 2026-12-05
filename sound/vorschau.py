"""Vorschau: simuliert die Kanalsteuerung (Szenen, Abläufe, Vorrang) und mischt
das Ergebnis als Stereo-Datei (Kanal A = links, Kanal B = rechts).

Die Logik entspricht dem, was die Firmware tun soll:
- Jeder Kanal spielt höchstens eine Datei; ein neuer Play-Befehl bricht die
  laufende Datei ab. Der Klang startet 100–300 ms nach dem Befehl (zufällig).
- Ein Ablauf belegt seine Kanäle für seine Dauer. Höherer Vorrang verdrängt
  niedrigeren nur auf den eigenen Kanälen; der andere Kanal spielt weiter.
- Szenen (Hintergrund) nutzen nur freie, nicht belegte Kanäle.
"""

import heapq
import wave

import numpy as np

from klangsynthese import RATE

KANAELE = ("A", "B")


def simuliere(acfg: dict, gruppen: dict, info: dict):
    vcfg = acfg["vorschau"]
    rng = np.random.default_rng(vcfg.get("seed", 0))
    vmin, vmax = (v / 1000 for v in acfg["dfplayer"]["startverzoegerung_ms"])
    vorhalt = acfg["dfplayer"]["licht_vorhalt_ms"] / 1000
    prio = acfg["vorrang"]
    p_hint = prio["hintergrund"]
    dauer = float(vcfg["dauer_s"])

    zustand = {z: acfg["zustand_start"].get(z) == "an" for z in acfg["zustaende"]}
    laeuft = {k: None for k in KANAELE}      # Index in abspielungen
    belegung = {k: [] for k in KANAELE}      # (vorrang, ablauf-instanz, bis)
    abspielungen, log = [], []
    warteschlange, zaehler = [], [0]

    def plane(t, art, daten):
        zaehler[0] += 1
        heapq.heappush(warteschlange, (t, zaehler[0], art, daten))

    def notiere(t, text):
        log.append(f"{int(t // 60):d}:{t % 60:05.2f}  {text}")

    def oberste_belegung(k, t):
        belegung[k] = [b for b in belegung[k] if b[2] > t]
        return max(belegung[k], key=lambda b: b[0]) if belegung[k] else None

    def spielt(k, t):
        i = laeuft[k]
        return i is not None and abspielungen[i]["stop"] > t

    def stoppe(k, t, grund):
        if spielt(k, t):
            a = abspielungen[laeuft[k]]
            a["stop"] = max(a["start"], t)
            a["abgebrochen"] = True
            notiere(t, f"Kanal {k}  ■ {a['name']} abgebrochen ({grund})")

    def spiele(k, t, gruppe, vol_prozent, quelle):
        g = gruppen[gruppe]
        d = g.dateien[rng.integers(len(g.dateien))]
        stoppe(k, t, "neuer Befehl")
        start = t + rng.uniform(vmin, vmax)
        abspielungen.append({"kanal": k, "start": start, "stop": start + len(d.audio) / RATE,
                             "audio": d.audio, "gain": vol_prozent / 100, "name": d.name,
                             "abgebrochen": False})
        laeuft[k] = len(abspielungen) - 1
        notiere(t, f"Kanal {k}  ▶ {d.name} ({vol_prozent:.0f} %, {quelle}, hörbar ab +{(start - t) * 1000:.0f} ms)")
        return abspielungen[-1]["stop"]

    # Szenen und Vorschau-Ereignisse einplanen
    for name in acfg["szenen"]:
        plane(rng.uniform(0.3, 3.0), "szene", name)
    for e in vcfg.get("ereignisse", []):
        plane(float(e["t_s"]), "ablauf", e["ablauf"])

    while warteschlange:
        t, _, art, daten = heapq.heappop(warteschlange)
        if t >= dauer:
            break

        if art == "szene":
            sz = acfg["szenen"][daten]
            bed = sz.get("bedingung")
            if bed and not zustand[bed.rsplit("_", 1)[0]]:
                plane(t + 1.0, "szene", daten)
                continue
            frei = [k for k in sz["kanaele"]
                    if (oberste_belegung(k, t) is None or oberste_belegung(k, t)[0] <= p_hint) and not spielt(k, t)]
            if not frei:
                plane(t + rng.uniform(0.5, 1.5), "szene", daten)
                continue
            k = frei[rng.integers(len(frei))]
            vol = rng.uniform(*sz["lautstaerke_prozent"])
            ende = spiele(k, t, sz["gruppe"], vol, f"Szene {daten}")
            plane(ende + rng.uniform(*sz["pause_ms"]) / 1000, "szene", daten)

        elif art == "ablauf":
            a = acfg["ablaeufe"][daten]
            p = prio[a["vorrang"]]
            inst = (daten, t)
            notiere(t, f"══ Ablauf {daten} startet (Vorrang {a['vorrang']})")
            for k in KANAELE:
                if info[daten]["maske"] & (1 if k == "A" else 2):
                    oben = oberste_belegung(k, t)
                    if spielt(k, t) and (oben is None or oben[0] < p):
                        stoppe(k, t, f"Kanal frei für {daten}")
                    belegung[k].append((p, inst, t + info[daten]["dauer_ms"] / 1000))
            for s in a["schritte"]:
                if "gruppe" in s:
                    plane(t + s["t"] / 1000, "schritt", (inst, p, s))
                else:
                    plane(t + s["t"] / 1000 + vorhalt, "licht", (inst, s["licht"]))

        elif art == "schritt":
            inst, p, s = daten
            k = s["kanal"]
            oben = oberste_belegung(k, t)
            if oben is not None and oben[1] != inst and oben[0] > p:
                notiere(t, f"Kanal {k}  – {s['gruppe']} übersprungen (Kanal von höherem Vorrang belegt)")
                continue
            spiele(k, t, s["gruppe"], s.get("lautstaerke_prozent", 100), f"Ablauf {inst[0]}")

        elif art == "licht":
            inst, ereignis = daten
            z, wert = ereignis.rsplit("_", 1)
            zustand[z] = wert == "an"
            notiere(t, f"☼ Licht: {ereignis}")

    # Mischen
    n = int(dauer * RATE)
    spuren = {k: np.zeros(n, dtype=np.float32) for k in KANAELE}
    for a in abspielungen:
        i = int(a["start"] * RATE)
        if i >= n:
            continue
        m = min(int((a["stop"] - a["start"]) * RATE), len(a["audio"]), n - i)
        seg = a["audio"][:m] * a["gain"]
        if a["abgebrochen"] and m > 0:
            r = min(m, int(0.015 * RATE))
            seg[m - r:] *= np.linspace(1, 0, r)
        spuren[a["kanal"]][i:i + m] += seg
    return spuren["A"], spuren["B"], log


def schreibe_stereo(pfad, links, rechts):
    stereo = np.stack([links, rechts], axis=1)
    spitze = np.max(np.abs(stereo))
    if spitze > 0.99:
        stereo *= 0.99 / spitze
    with wave.open(str(pfad), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
