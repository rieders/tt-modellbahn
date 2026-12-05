"""Sound-Pipeline für den Lichtknoten (2 DFPlayer = Kanal A und B).

Liest klaenge.yaml (Einzeldateien) und ablauf.yaml (Ablaufpläne, Szenen, Vorrang)
und erzeugt in ausgabe/:
    sd/NN/NNN_name.mp3   SD-Karten-Inhalt (identisch für beide DFPlayer)
    sound_map.csv        Übersicht aller Dateien mit Länge und empfohlenem Kanal
    firmware/sound_map.h Dateien und Gruppen als C-Tabellen
    firmware/ablauf.h    Ablaufpläne, Szenen, Vorrang als C-Tabellen
    vorschau.wav         Stereo-Probehören (A = links, B = rechts)
    vorschau.txt         Zeitleiste der Vorschau inkl. Lichtereignissen

Aufruf (Windows, ohne .exe-Starter):
    .venv\\Scripts\\python.exe erzeuge.py
    .venv\\Scripts\\python.exe erzeuge.py --firmware-ziel ..\\..\\tt-firmware\\lichtknoten\\esp32\\include

Die Header gehören in das private Firmware-Repo; ausgabe/ ist per .gitignore
ausgeschlossen.
"""

import argparse
import csv
import io
import re
import shutil
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

import klangsynthese as ks
from vorschau import simuliere, schreibe_stereo

BASIS = Path(__file__).resolve().parent
STIMMEN_DIR = BASIS / ".cache" / "stimmen"
AUSGABE = BASIS / "ausgabe"
RATE = ks.RATE
MASKE = {"A": 1, "B": 2, "AB": 3}
KANAL_NR = {"A": 0, "B": 1}


# ================================================================ Datenmodell

@dataclass
class Datei:
    gruppe: str
    ordner: int
    nummer: int
    kanal: str
    name: str
    audio: np.ndarray

    @property
    def laenge_ms(self) -> int:
        return round(len(self.audio) / RATE * 1000)

    @property
    def sd_pfad(self) -> str:
        return f"{self.ordner:02d}/{self.nummer:03d}_{self.name}.mp3"


@dataclass
class Gruppe:
    id: str
    ordner: int
    ordner_name: str
    kanal: str
    dateien: list = field(default_factory=list)

    @property
    def laenge_max_ms(self) -> int:
        return max(d.laenge_ms for d in self.dateien)


def c_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s).upper().strip("_")


def prozent_zu_dfplayer(p) -> int:
    return max(0, min(30, round(float(p) * 30 / 100)))


# ================================================================ Sprache

_stimmen_cache = {}


def sprich(text: str, s: dict) -> np.ndarray:
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        sys.exit("piper-tts fehlt: .venv\\Scripts\\python.exe -m pip install piper-tts")
    modell = s["modell"]
    if modell not in _stimmen_cache:
        pfad = STIMMEN_DIR / f"{modell}.onnx"
        if not pfad.exists():
            sys.exit(f"Stimme fehlt: {pfad}\nHerunterladen: .venv\\Scripts\\python.exe -m "
                     f"piper_tts.download_voices --download-dir .cache/stimmen {modell}")
        _stimmen_cache[modell] = PiperVoice.load(pfad)
    cfg = SynthesisConfig(length_scale=s.get("length_scale"), noise_scale=s.get("noise_scale"),
                          noise_w_scale=s.get("noise_w_scale"))
    puffer = io.BytesIO()
    with wave.open(puffer, "wb") as w:
        _stimmen_cache[modell].synthesize_wav(text, w, syn_config=cfg)
    puffer.seek(0)
    with wave.open(puffer, "rb") as w:
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # Auf RATE umtasten; tonhoehe < 1 macht die Stimme tiefer (und langsamer –
    # length_scale gleicht das Tempo aus).
    n_neu = int(len(x) * RATE / rate / s.get("tonhoehe", 1.0))
    return ks.resample_laenge(x, n_neu)


# ================================================================ Klänge erzeugen

def erzeuge_variante(v: dict, stimmen: dict) -> np.ndarray:
    if "sprache" in v:
        x = sprich(v["sprache"], stimmen[v["stimme"]])
        effekt = v.get("effekt")
        if effekt == "lautsprecher":
            x = ks.lautsprecher(x)
        elif effekt == "werkstatt":
            x = ks.werkstatt(x)
        x = ks.trimme(x)
    elif "synth" in v:
        art = v["synth"]
        if art not in ks.ERZEUGER:
            sys.exit(f"Unbekannter Erzeuger: {art}")
        param = {k: w for k, w in v.items() if k not in ("synth", "seed", "name")}
        x = ks.ERZEUGER[art](np.random.default_rng(v.get("seed", 0)), **param)
        if art not in ("vogel", "feuer"):  # Vögel trimmen selbst, Feuer hat feste Länge
            x = ks.trimme(x)
    else:
        sys.exit(f"Variante ohne Quelle: {v}")
    return ks.normiere(x, 0.89)


def erzeuge_gruppen(cfg: dict) -> dict:
    ordner_nr = {name: nr for nr, name in cfg["ordner"].items()}
    naechste = {nr: 1 for nr in cfg["ordner"]}
    gruppen = {}
    for g in cfg["gruppen"]:
        nr = ordner_nr[g["ordner"]]
        gr = Gruppe(g["id"], nr, g["ordner"], g["kanal"])
        mehrere = len(g["varianten"]) > 1
        zaehler = {}
        for v in g["varianten"]:
            basis = v.get("name", g["id"])
            zaehler[basis] = zaehler.get(basis, 0) + 1
            name = f"{basis}_{zaehler[basis]}" if mehrere else basis
            audio = erzeuge_variante(v, cfg["stimmen"])
            gr.dateien.append(Datei(g["id"], nr, naechste[nr], g["kanal"], name, audio))
            naechste[nr] += 1
            if naechste[nr] > 256:
                sys.exit(f"Ordner {nr:02d}: mehr als 255 Dateien (DFPlayer-Grenze)")
        gruppen[g["id"]] = gr
    return gruppen


def schreibe_sd(gruppen: dict, ziel: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ziel.exists():
        shutil.rmtree(ziel)  # nur erzeugte Ausgabe
    tmp = AUSGABE / "tmp.wav"
    for g in gruppen.values():
        for d in g.dateien:
            pfad = ziel / d.sd_pfad
            pfad.parent.mkdir(parents=True, exist_ok=True)
            pcm = (np.clip(d.audio, -1, 1) * 32767).astype(np.int16)
            if ffmpeg:
                with wave.open(str(tmp), "wb") as w:
                    w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
                    w.writeframes(pcm.tobytes())
                subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(tmp),
                                "-codec:a", "libmp3lame", "-b:a", "128k", "-ac", "1",
                                "-map_metadata", "-1", "-id3v2_version", "0", "-write_id3v1", "0",
                                str(pfad)], check=True)
            else:  # DFPlayer spielt auch WAV
                with wave.open(str(pfad.with_suffix(".wav")), "wb") as w:
                    w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
                    w.writeframes(pcm.tobytes())
    tmp.unlink(missing_ok=True)
    if not ffmpeg:
        print("Hinweis: ffmpeg nicht gefunden – SD-Dateien als WAV geschrieben.")


# ================================================================ Abläufe prüfen

def pruefe_ablaeufe(acfg: dict, gruppen: dict) -> dict:
    """Prüft alle Ablaufpläne, gibt je Ablauf Dauer und Kanalmaske zurück."""
    vmin, vmax = acfg["dfplayer"]["startverzoegerung_ms"]
    # Der Vorgänger endet spätestens bei t + vmax + Länge; ein neuer Befehl bricht ihn sofort ab.
    reserve = vmax
    ereignisse = {f"{z}_{x}" for z in acfg["zustaende"] for x in ("an", "aus")}
    info, fehler = {}, 0
    for name, a in acfg["ablaeufe"].items():
        if a["vorrang"] not in acfg["vorrang"]:
            sys.exit(f"{name}: unbekannter Vorrang {a['vorrang']}")
        print(f"\nAblauf {name} (Vorrang {a['vorrang']})")
        ende_kanal, maske, dauer = {}, 0, 0
        for s in sorted(a["schritte"], key=lambda s: s["t"]):
            if "gruppe" in s:
                g = gruppen.get(s["gruppe"])
                if g is None:
                    sys.exit(f"{name}: unbekannte Gruppe {s['gruppe']}")
                k = s["kanal"]
                maske |= MASKE[k]
                warn = ""
                if k not in g.kanal:
                    warn += f"  ! empfohlen ist Kanal {g.kanal}"
                frei_ab = ende_kanal.get(k, -10**9) + reserve
                if s["t"] < frei_ab:
                    warn += f"  ! überlappt Vorgänger um bis zu {frei_ab - s['t']} ms – frühestens t={frei_ab}"
                    fehler += 1
                ende = s["t"] + g.laenge_max_ms
                ende_kanal[k] = ende
                dauer = max(dauer, ende)
                print(f"  {s['t']:6d} ms  {k}  {s['gruppe']:<20s} bis {g.laenge_max_ms:5d} ms → {ende:6d}{warn}")
            elif "licht" in s:
                if s["licht"] not in ereignisse:
                    sys.exit(f"{name}: unbekanntes Lichtereignis {s['licht']}")
                dauer = max(dauer, s["t"])
                print(f"  {s['t']:6d} ms  ☼  {s['licht']}")
        info[name] = {"maske": maske, "dauer_ms": dauer + vmax}
    if fehler:
        print(f"\n{fehler} Überlappung(en) – Startversätze in ablauf.yaml anpassen.")
    return info


# ================================================================ Ausgabe-Tabellen

KOPF = "// Automatisch erzeugt von tt-modellbahn/sound/erzeuge.py – nicht von Hand ändern.\n"


def schreibe_csv(gruppen: dict, pfad: Path) -> None:
    with open(pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["sound_id", "gruppe", "ordner", "nummer", "sd_pfad", "laenge_ms", "kanal_empfohlen"])
        for g in gruppen.values():
            for d in g.dateien:
                w.writerow([f"SND_{c_name(d.name)}", g.id, d.ordner, d.nummer, d.sd_pfad, d.laenge_ms, d.kanal])


def schreibe_sound_map_h(gruppen: dict, pfad: Path) -> None:
    z = [KOPF, "#pragma once\n#include <stdint.h>\n\n",
         "// Kanal-Masken (empfohlener Kanal)\n#define KANAL_A 0x01\n#define KANAL_B 0x02\n#define KANAL_AB 0x03\n\n",
         "typedef struct {\n  uint8_t ordner;      // DFPlayer-Ordner 01..99\n  uint8_t nummer;      // Datei 001..255\n"
         "  uint16_t laenge_ms;\n  uint8_t kanal_maske;  // empfohlen\n} SoundDatei;\n\n",
         "typedef struct {\n  uint8_t ordner;\n  uint8_t erste;        // erste Nummer, Varianten fortlaufend\n"
         "  uint8_t anzahl;       // Anzahl Varianten (Firmware wählt zufällig)\n  uint16_t laenge_max_ms;\n"
         "  uint8_t kanal_maske;\n  uint8_t erste_datei;  // Index in SOUND_DATEIEN\n} SoundGruppe;\n\n"]
    dateien = [d for g in gruppen.values() for d in g.dateien]
    z.append("enum SoundId {\n" + "".join(f"  SND_{c_name(d.name)},\n" for d in dateien) + "  SND_ANZAHL\n};\n\n")
    z.append("static const SoundDatei SOUND_DATEIEN[SND_ANZAHL] = {\n")
    z += [f"  {{{d.ordner:2d}, {d.nummer:3d}, {d.laenge_ms:5d}, KANAL_{d.kanal}}},  // {d.sd_pfad}\n" for d in dateien]
    z.append("};\n\n")
    z.append("enum SoundGruppeId {\n" + "".join(f"  GRP_{c_name(g.id)},\n" for g in gruppen.values()) + "  GRP_ANZAHL\n};\n\n")
    z.append("static const SoundGruppe SOUND_GRUPPEN[GRP_ANZAHL] = {\n")
    for g in gruppen.values():
        z.append(f"  {{{g.ordner:2d}, {g.dateien[0].nummer:3d}, {len(g.dateien):2d}, {g.laenge_max_ms:5d}, "
                 f"KANAL_{g.kanal}, SND_{c_name(g.dateien[0].name)}}},  // {g.id}\n")
    z.append("};\n")
    pfad.write_text("".join(z), encoding="utf-8")


def schreibe_ablauf_h(acfg: dict, gruppen: dict, info: dict, pfad: Path) -> None:
    dfp = acfg["dfplayer"]
    vorhalt = dfp["licht_vorhalt_ms"]
    zustaende = acfg["zustaende"]
    ereignisse = [f"{zs}_{x}" for zs in zustaende for x in ("an", "aus")]
    start_maske = sum(1 << i for i, zs in enumerate(zustaende) if acfg["zustand_start"].get(zs) == "an")
    z = [KOPF, "#pragma once\n#include <stdint.h>\n#include \"sound_map.h\"\n\n",
         f"// DFPlayer startet 100–300 ms nach dem Befehl; Lichtschritte sind bereits um\n"
         f"// LICHT_VORHALT_MS verschoben, damit Licht und hörbarer Klang zusammenpassen.\n",
         f"#define DFPLAYER_VERZOEGERUNG_MIN_MS {dfp['startverzoegerung_ms'][0]}\n",
         f"#define DFPLAYER_VERZOEGERUNG_MAX_MS {dfp['startverzoegerung_ms'][1]}\n",
         f"#define LICHT_VORHALT_MS {vorhalt}\n\n",
         "#define KANAL_NR_A 0\n#define KANAL_NR_B 1\n\n",
         "// Vorrang: höhere Zahl gewinnt. Ein Ablauf belegt seine Kanäle für dauer_ms;\n"
         "// ein höherer Vorrang gibt nur die eigenen Kanäle frei, der andere spielt weiter.\n",
         "enum Vorrang {\n" + "".join(f"  VORRANG_{c_name(k)} = {v},\n" for k, v in
                                     sorted(acfg["vorrang"].items(), key=lambda kv: kv[1])) + "};\n\n",
         "enum Zustand {\n" + "".join(f"  ZUSTAND_{c_name(zs)},\n" for zs in zustaende) + "  ZUSTAND_ANZAHL\n};\n",
         f"#define ZUSTAND_START_MASKE 0x{start_maske:02X}\n\n",
         "// Lichtereignis e: Zustand = e >> 1, an = ((e & 1) == 0)\n",
         "enum LichtEreignis {\n" + "".join(f"  EREIGNIS_{c_name(e)},\n" for e in ereignisse) + "  EREIGNIS_ANZAHL\n};\n\n",
         "enum SchrittArt { SCHRITT_SOUND, SCHRITT_LICHT };\n\n",
         "typedef struct {\n  uint16_t t_ms;         // ab Ablaufstart (Licht: inkl. LICHT_VORHALT_MS)\n"
         "  uint8_t art;           // SchrittArt\n  uint8_t kanal;         // KANAL_NR_A/B (nur Sound)\n"
         "  uint8_t wert;          // SoundGruppeId bzw. LichtEreignis\n  uint8_t lautstaerke;   // 0..30 (nur Sound)\n"
         "} AblaufSchritt;\n\n",
         "typedef struct {\n  uint8_t vorrang;\n  uint8_t kanal_maske;   // belegte Kanäle\n"
         "  uint16_t dauer_ms;      // Belegungsdauer inkl. DFPlayer-Verzögerung\n  uint8_t anzahl;\n"
         "  const AblaufSchritt *schritte;\n} Ablauf;\n\n"]
    namen = list(acfg["ablaeufe"])
    z.append("enum AblaufId {\n" + "".join(f"  ABLAUF_{c_name(n)},\n" for n in namen) + "  ABLAUF_ANZAHL\n};\n\n")
    for n, a in acfg["ablaeufe"].items():
        zeilen = []
        for s in a["schritte"]:
            if "gruppe" in s:
                vol = prozent_zu_dfplayer(s.get("lautstaerke_prozent", 100))
                zeilen.append((s["t"], f"{{{s['t']:5d}, SCHRITT_SOUND, KANAL_NR_{s['kanal']}, GRP_{c_name(s['gruppe'])}, {vol}}}"))
            else:
                t = s["t"] + vorhalt
                zeilen.append((t, f"{{{t:5d}, SCHRITT_LICHT, 0, EREIGNIS_{c_name(s['licht'])}, 0}}"))
            if zeilen[-1][0] > 65535:
                sys.exit(f"{n}: Startversatz über 65535 ms")
        zeilen.sort(key=lambda x: x[0])
        z.append(f"static const AblaufSchritt SCHRITTE_{c_name(n)}[] = {{\n")
        z += [f"  {txt},\n" for _, txt in zeilen]
        z.append("};\n")
    z.append("\nstatic const Ablauf ABLAEUFE[ABLAUF_ANZAHL] = {\n")
    for n, a in acfg["ablaeufe"].items():
        z.append(f"  {{VORRANG_{c_name(a['vorrang'])}, 0x{info[n]['maske']:02X}, {info[n]['dauer_ms']}, "
                 f"{len(a['schritte'])}, SCHRITTE_{c_name(n)}}},  // {n}\n")
    z.append("};\n\n")
    z.append("// Hintergrund-Szenen: spielen eine zufällige Variante auf einem freien, nicht\n"
             "// belegten Kanal der Maske, danach Pause; bedingung = Zustand, der an sein muss (-1 = immer).\n"
             "typedef struct {\n  uint8_t gruppe;\n  uint8_t kanal_maske;\n  uint16_t pause_min_ms;\n"
             "  uint16_t pause_max_ms;\n  uint8_t lautstaerke_min;  // 0..30\n  uint8_t lautstaerke_max;\n"
             "  int8_t bedingung;\n} Szene;\n\n")
    szenen = acfg["szenen"]
    z.append("enum SzeneId {\n" + "".join(f"  SZENE_{c_name(n)},\n" for n in szenen) + "  SZENE_ANZAHL\n};\n\n")
    z.append("static const Szene SZENEN[SZENE_ANZAHL] = {\n")
    for n, sz in szenen.items():
        maske = sum(MASKE[k] for k in sz["kanaele"])
        bed = sz.get("bedingung")
        bed_c = f"ZUSTAND_{c_name(bed.rsplit('_', 1)[0])}" if bed else "-1"
        lo, hi = sz["lautstaerke_prozent"]
        z.append(f"  {{GRP_{c_name(sz['gruppe'])}, 0x{maske:02X}, {sz['pause_ms'][0]}, {sz['pause_ms'][1]}, "
                 f"{prozent_zu_dfplayer(lo)}, {prozent_zu_dfplayer(hi)}, {bed_c}}},  // {n}\n")
    z.append("};\n")
    pfad.write_text("".join(z), encoding="utf-8")


# ================================================================ Hauptprogramm

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--firmware-ziel", type=Path, help="Header zusätzlich in diesen Ordner kopieren")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # Windows-Konsole (cp1252) verträgt keine Pfeile

    kcfg = yaml.safe_load((BASIS / "klaenge.yaml").read_text(encoding="utf-8"))
    acfg = yaml.safe_load((BASIS / "ablauf.yaml").read_text(encoding="utf-8"))
    AUSGABE.mkdir(exist_ok=True)

    print("Erzeuge Klänge …")
    gruppen = erzeuge_gruppen(kcfg)
    for g in gruppen.values():
        laengen = ", ".join(f"{d.laenge_ms / 1000:.1f}" for d in g.dateien)
        print(f"  {g.ordner:02d} {g.id:<22s} {g.kanal:<2s} {len(g.dateien):2d}×  [{laengen}] s")

    info = pruefe_ablaeufe(acfg, gruppen)

    schreibe_sd(gruppen, AUSGABE / "sd")
    schreibe_csv(gruppen, AUSGABE / "sound_map.csv")
    fw = AUSGABE / "firmware"
    fw.mkdir(exist_ok=True)
    schreibe_sound_map_h(gruppen, fw / "sound_map.h")
    schreibe_ablauf_h(acfg, gruppen, info, fw / "ablauf.h")
    if args.firmware_ziel:
        args.firmware_ziel.mkdir(parents=True, exist_ok=True)
        for h in ("sound_map.h", "ablauf.h"):
            shutil.copy2(fw / h, args.firmware_ziel / h)
        print(f"Header kopiert nach {args.firmware_ziel}")

    links, rechts, log = simuliere(acfg, gruppen, info)
    schreibe_stereo(AUSGABE / "vorschau.wav", links, rechts)
    (AUSGABE / "vorschau.txt").write_text("\n".join(log) + "\n", encoding="utf-8")

    n = sum(len(g.dateien) for g in gruppen.values())
    print(f"\nFertig: {n} Dateien in ausgabe/sd, sound_map.csv, firmware/*.h, vorschau.wav "
          f"({len(links) / RATE:.0f} s Stereo)")


if __name__ == "__main__":
    main()
