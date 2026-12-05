"""Prozedurale Klangerzeugung: Vögel, Feuer, Schmiede, Tür, Gong und Effekte.

Alle Funktionen liefern float32-Mono-Signale bei RATE Hz (Spitze ungefähr ±1).
Jede Variante bekommt einen eigenen Zufallsgenerator (seed), damit die Dateien
bei jedem Lauf gleich herauskommen.
"""

import numpy as np

RATE = 44100
TAU = 2 * np.pi


# ================================================================ Grundbausteine

def n_proben(dauer: float) -> int:
    return max(1, int(round(dauer * RATE)))


def zeit(dauer: float) -> np.ndarray:
    return np.arange(n_proben(dauer)) / RATE


def huelle(n: int, an: float = 0.005, ab: float = 0.01) -> np.ndarray:
    """Hüllkurve mit weichem Ein- und Ausblenden (sin²)."""
    e = np.ones(n, dtype=np.float32)
    a = min(n // 2, max(1, int(an * RATE)))
    b = min(n // 2, max(1, int(ab * RATE)))
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[n - b:] = np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return e


def ton(freq: np.ndarray, amp: np.ndarray, obertoene=((1, 1.0),)) -> np.ndarray:
    """Ton mit zeitlich veränderlicher Frequenz (Phase wird aufintegriert)."""
    phase = TAU * np.cumsum(freq) / RATE
    y = np.zeros_like(phase)
    for k, a in obertoene:
        y += a * np.sin(k * phase)
    return (y * amp).astype(np.float32)


def silbe(dauer, f0, f1, *, kurve=1.0, kontur=None, vib_hz=0.0, vib_tiefe=0.0,
          obertoene=((1, 1.0), (2, 0.08)), an=0.01, ab=0.02) -> np.ndarray:
    """Eine Vogelsilbe: Gleitton f0 → f1, optional mit Kontur und Vibrato."""
    n = n_proben(dauer)
    u = np.linspace(0, 1, n)
    f = f0 + (f1 - f0) * u ** kurve
    if kontur is not None:
        f = f * kontur(u)
    if vib_hz:
        f = f * (1 + vib_tiefe * np.sin(TAU * vib_hz * u * dauer))
    return ton(f, huelle(n, an, ab), obertoene)


def mische(teile) -> np.ndarray:
    """teile: Liste (start_s, signal, verstärkung) → ein Signal passender Länge."""
    ende = max(int(s * RATE) + len(x) for s, x, _ in teile)
    out = np.zeros(ende, dtype=np.float32)
    for s, x, g in teile:
        i = int(s * RATE)
        out[i:i + len(x)] += g * x
    return out


def filtere(x: np.ndarray, maske_fn) -> np.ndarray:
    """FFT-Filter mit Polsterung gegen Umlauf-Effekte."""
    pad = 4096
    n = len(x) + 2 * pad
    X = np.fft.rfft(np.pad(x, pad), n)
    f = np.fft.rfftfreq(n, 1 / RATE)
    return np.fft.irfft(X * maske_fn(f), n)[pad:pad + len(x)].astype(np.float32)


def bandpass(x, lo=None, hi=None, ordnung=2):
    def m(f):
        g = np.ones_like(f)
        if lo:
            g /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * ordnung))
        if hi:
            g /= np.sqrt(1 + (f / hi) ** (2 * ordnung))
        return g
    return filtere(x, m)


def resonanzen(x, spitzen):
    """spitzen: Liste (mittenfrequenz, güte, verstärkung)."""
    def m(f):
        g = np.zeros_like(f)
        for fc, q, v in spitzen:
            g += v / (1 + ((f - fc) / (fc / q)) ** 2)
        return g
    return filtere(x, m)


def hall(x, nachhall=0.6, nass=0.25, hell=5000.0, seed=0):
    """Raumhall per Faltung mit abklingendem Rauschen (nachhall = T60 in s)."""
    rng = np.random.default_rng(seed)
    n_ir = n_proben(nachhall * 1.2)
    t = np.arange(n_ir) / RATE
    ir = rng.normal(0, 1, n_ir) * np.exp(-6.9 * t / nachhall)
    ir[: int(0.01 * RATE)] = 0
    ir = bandpass(ir, 150, hell)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
    n = len(x) + n_ir
    nassig = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    y = np.zeros(n)
    y[: len(x)] += x
    return (y + nass * nassig).astype(np.float32)


def trimme(x, schwelle=0.01, rand=0.03):
    """Stille am Ende (und Anfang bis auf einen kleinen Rand) abschneiden."""
    laut = np.nonzero(np.abs(x) > schwelle * np.max(np.abs(x)))[0]
    if len(laut) == 0:
        return x
    a = max(0, laut[0] - int(rand * RATE))
    b = min(len(x), laut[-1] + int(rand * RATE))
    y = x[a:b].copy()
    y *= huelle(len(y), 0.002, 0.02)
    return y


def mindestlaenge(x, sekunden):
    n = n_proben(sekunden)
    return np.pad(x, (0, max(0, n - len(x))))


def normiere(x, spitze=0.89):
    m = np.max(np.abs(x))
    return (x / m * spitze).astype(np.float32) if m > 0 else x


def resample_laenge(x: np.ndarray, n_neu: int) -> np.ndarray:
    """Bandbegrenztes Umtasten auf n_neu Proben (FFT)."""
    X = np.fft.rfft(x)
    k_neu = n_neu // 2 + 1
    Y = np.zeros(k_neu, dtype=complex)
    k = min(len(X), k_neu)
    Y[:k] = X[:k]
    return (np.fft.irfft(Y, n_neu) * (n_neu / len(x))).astype(np.float32)


# ================================================================ Effekte

def lautsprecher(x):
    """Bahnhofslautsprecher: Bandpass, leichte Sättigung, Hallenhall."""
    y = bandpass(x, 350, 3400, ordnung=3)
    y = y / (np.max(np.abs(y)) + 1e-9)
    y = np.tanh(2.2 * y) / np.tanh(2.2)
    return hall(y, nachhall=1.4, nass=0.35, hell=3000, seed=11)


def werkstatt(x):
    """Kleiner Raum (Schmiede)."""
    return hall(x, nachhall=0.45, nass=0.18, hell=6000, seed=12)


# ================================================================ Gong

def _glocke(freq, dauer, abkling):
    t = zeit(dauer)
    s = (np.sin(TAU * freq * t) + 0.5 * np.sin(TAU * freq * 2.0 * t)
         + 0.25 * np.sin(TAU * freq * 3.01 * t))
    return (s * np.exp(-t / abkling) * np.minimum(t / 0.004, 1)).astype(np.float32)


def gong(rng, **_):
    """Dreiklang-Gong vor Durchsagen (E5 – C5 – G4)."""
    teile = [(i * 0.42, _glocke(f, 1.6, 0.5), 1.0) for i, f in enumerate([659.3, 523.3, 392.0])]
    return lautsprecher(normiere(mische(teile)))


# ================================================================ Schmiede

def _ambossschlag(rng, staerke=1.0, daempfung=1.0):
    t = zeit(0.6)
    grund = 1180 * rng.uniform(0.97, 1.03)
    klang = np.zeros_like(t)
    for verh, amp, ab in [(1.0, 1.0, 0.25), (2.27, 0.6, 0.15), (3.41, 0.45, 0.10), (4.62, 0.3, 0.07)]:
        klang += amp * np.sin(TAU * grund * verh * t) * np.exp(-t * daempfung / ab)
    klick = rng.normal(0, 1, len(t)) * np.exp(-t / 0.005)
    s = klang + 1.4 * klick
    return (staerke * s / np.max(np.abs(s))).astype(np.float32)


def hammer_serie(rng, **_):
    """Typischer Schmiederhythmus: schwerer Schlag, 1–2 leichte Prellschläge."""
    teile, t = [], 0.02
    for _ in range(rng.integers(3, 5)):
        teile.append((t, _ambossschlag(rng, 1.0), 1.0))
        t += rng.uniform(0.27, 0.32)
        for _ in range(rng.integers(1, 3)):
            teile.append((t, _ambossschlag(rng, 0.38, 1.4), 1.0))
            t += rng.uniform(0.18, 0.22)
        t += rng.uniform(0.12, 0.2)
    return werkstatt(mische(teile))


def hammer_einzel(rng, **_):
    return werkstatt(_ambossschlag(rng, 1.0))


def fehlschlag(rng, **_):
    """Hammer rutscht über die Ambosskante: dumpf, kurz, schabend, Schlag aufs Holz."""
    t = zeit(0.7)
    dumpf = _ambossschlag(rng, 0.7, daempfung=5.0)
    dumpf = np.pad(dumpf, (0, len(t) - len(dumpf)))
    schaben = bandpass(rng.normal(0, 1, len(t)), 1800, 5000) * np.exp(-np.maximum(t - 0.01, 0) / 0.09)
    schaben[: int(0.01 * RATE)] = 0
    holz = (np.sin(TAU * 115 * t) + 0.5 * np.sin(TAU * 240 * t)) * np.exp(-t / 0.05)
    holz = np.roll(holz, int(0.09 * RATE))
    holz[: int(0.09 * RATE)] = 0
    s = dumpf + 0.25 * schaben / (np.max(np.abs(schaben)) + 1e-9) + 0.8 * holz
    return werkstatt(s.astype(np.float32))


def _aufprall(rng, staerke):
    t = zeit(0.35)
    dumpf = np.sin(TAU * rng.uniform(85, 120) * t) * np.exp(-t / 0.06)
    klirr = sum(a * np.sin(TAU * f * rng.uniform(0.97, 1.03) * t) * np.exp(-t / d)
                for f, a, d in [(2300, 1.0, 0.12), (3700, 0.6, 0.08), (5200, 0.35, 0.05)])
    klick = rng.normal(0, 1, len(t)) * np.exp(-t / 0.003)
    return (staerke * (dumpf + 0.45 * klirr + 0.6 * klick)).astype(np.float32)


def hammer_faellt(rng, **_):
    """Hammer fällt auf den Boden, springt zweimal auf und rollt kurz."""
    zeiten = np.cumsum([0.0, rng.uniform(0.2, 0.26), rng.uniform(0.12, 0.16), rng.uniform(0.07, 0.1)])
    teile = [(z, _aufprall(rng, s), 1.0) for z, s in zip(zeiten, [1.0, 0.5, 0.28, 0.14])]
    rollen_d = rng.uniform(0.3, 0.45)
    rollen = bandpass(rng.normal(0, 1, n_proben(rollen_d)), 400, 2000)
    rollen *= np.linspace(1, 0, len(rollen)) ** 2 * (0.5 + 0.5 * np.abs(np.sin(TAU * 9 * zeit(rollen_d))))
    teile.append((zeiten[-1] + 0.05, 0.12 * rollen / np.max(np.abs(rollen)), 1.0))
    return werkstatt(mische(teile))


def tuer(rng, knarren=1.3, **_):
    """Tür knarrt auf/zu und fällt ins Schloss."""
    n = n_proben(knarren)
    t = np.arange(n) / RATE
    knoten = rng.uniform(150, 320, 6)
    f = np.interp(t, np.linspace(0, knarren, 6), knoten) * (1 + 0.08 * bandpass(rng.normal(0, 1, n), None, 30))
    phase = np.cumsum(f) / RATE
    impulse = np.zeros(n, dtype=np.float32)
    stellen = np.nonzero(np.diff(np.floor(phase)) > 0)[0]
    impulse[stellen] = 0.6 + 0.4 * rng.random(len(stellen))
    hk = np.interp(t, [0, 0.12, knarren * 0.5, knarren * 0.8, knarren], [0, 1, rng.uniform(0.5, 1), 0.8, 0])
    knarr = resonanzen(impulse * hk, [(700, 6, 1.0), (1400, 7, 0.7), (2300, 8, 0.4)])
    knarr /= np.max(np.abs(knarr)) + 1e-9

    ts = zeit(0.5)
    rums = (np.sin(TAU * 65 * ts) * np.exp(-ts / 0.12) + 0.6 * np.sin(TAU * 120 * ts) * np.exp(-ts / 0.08)
            + 0.8 * bandpass(rng.normal(0, 1, len(ts)), None, 1200) * np.exp(-ts / 0.03))
    for verz in (0.03, 0.06):
        i = int(verz * RATE)
        m = n_proben(0.02)
        rums[i:i + m] += 0.3 * bandpass(rng.normal(0, 1, m), 2500, 6000) * np.exp(-np.arange(m) / (0.004 * RATE))
    rums /= np.max(np.abs(rums))
    return werkstatt(mische([(0.02, 0.55 * knarr, 1.0), (knarren + 0.15, rums.astype(np.float32), 1.0)]))


# ================================================================ Feuer

def feuer(rng, dauer=4.0, **_):
    """Feuer der Esse: Grollen, Fauchen, Knistern und einzelne Knacker."""
    n = n_proben(dauer)
    t = np.arange(n) / RATE

    def flackern(hz):
        k = max(4, int(dauer * hz))
        return np.interp(t, np.linspace(0, dauer, k + 2), rng.uniform(0, 1, k + 2))

    grollen = bandpass(np.cumsum(rng.normal(0, 1, n)), 40, 350)
    grollen /= np.max(np.abs(grollen)) + 1e-9
    fauchen = bandpass(rng.normal(0, 1, n), 250, 1600)
    fauchen /= np.max(np.abs(fauchen)) + 1e-9
    y = 0.35 * grollen * (0.6 + 0.4 * flackern(3)) + 0.12 * fauchen * (0.3 + 0.7 * flackern(5)) ** 2

    def knister(i, amp, d, fc):
        m = n_proben(d) + 1
        tt = np.arange(m) / RATE
        burst = rng.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 4)) * np.sin(TAU * fc * tt)
        j = min(n, i + m)
        y[i:j] += amp * burst[: j - i]

    for _ in range(rng.poisson(rng.uniform(8, 16) * dauer)):
        knister(rng.integers(0, n), min(1.0, 0.12 * rng.pareto(2.5) + 0.04),
                rng.uniform(0.0008, 0.004), rng.uniform(1500, 6000))
    for _ in range(rng.poisson(0.8 * dauer)):  # Knister-Nester
        start = rng.integers(0, n)
        for _ in range(rng.integers(8, 25)):
            knister(min(n - 1, start + rng.integers(0, int(0.15 * RATE))), rng.uniform(0.03, 0.12),
                    rng.uniform(0.0005, 0.002), rng.uniform(2500, 7000))
    for _ in range(rng.poisson(0.6 * dauer)):  # Knacker
        i = rng.integers(0, n)
        tt = zeit(0.03)
        pop = rng.normal(0, 1, len(tt)) * np.exp(-tt / 0.006) + 0.7 * np.sin(TAU * rng.uniform(500, 900) * tt) * np.exp(-tt / 0.01)
        j = min(n, i + len(tt))
        y[i:j] += rng.uniform(0.4, 0.9) * pop[: j - i]
    y = (y * huelle(n, 0.25, 0.35)).astype(np.float32)
    return hall(y, nachhall=0.4, nass=0.12, hell=7000, seed=13)


# ================================================================ Vögel

def _kuckuck(rng):
    f1 = rng.uniform(560, 620)
    f2 = f1 / rng.uniform(1.19, 1.26)
    ot = ((1, 1.0), (2, 0.12), (3, 0.04))
    teile, t = [], 0.05
    for _ in range(rng.integers(2, 4)):
        teile.append((t, silbe(0.17, f1 * 1.02, f1 * 0.98, obertoene=ot, an=0.02, ab=0.05), 1.0))
        t += 0.30
        teile.append((t, silbe(0.30, f2 * 1.01, f2 * 0.96, obertoene=ot, an=0.03, ab=0.12), 0.9))
        t += 0.30 + rng.uniform(0.45, 0.6)
    return hall(mische(teile), nachhall=1.4, nass=0.4, hell=4000, seed=21)


def _kohlmeise(rng):
    hoch, tief = rng.uniform(5200, 6200), rng.uniform(3300, 4100)
    ot = ((1, 1.0), (2, 0.05))
    teile, t = [], 0.05
    for _ in range(rng.integers(6, 10)):
        teile.append((t, silbe(0.08, hoch * 1.03, hoch * 0.97, obertoene=ot, an=0.006, ab=0.015), 0.8))
        t += 0.115
        teile.append((t, silbe(0.11, tief, tief * 0.94, obertoene=ot, an=0.006, ab=0.02), 1.0))
        t += 0.18
    return mische(teile)


def _amsel(rng):
    teile, t = [], 0.05
    for _ in range(2):
        for _ in range(rng.integers(5, 9)):
            d = rng.uniform(0.08, 0.22)
            f0 = rng.uniform(1500, 2700)
            teile.append((t, silbe(d, f0, f0 * rng.uniform(0.8, 1.25), kurve=rng.uniform(0.5, 2),
                                   vib_hz=rng.uniform(25, 45), vib_tiefe=0.015,
                                   obertoene=((1, 1.0), (2, 0.15), (3, 0.04)), an=0.015, ab=0.03), 1.0))
            t += d + rng.uniform(0.02, 0.08)
        for _ in range(rng.integers(3, 7)):  # Zwitscher-Ende
            f = rng.uniform(4500, 6500)
            teile.append((t, silbe(0.035, f, f * 0.8, an=0.004, ab=0.01), 0.45))
            t += 0.05
        t += rng.uniform(0.6, 1.0)
    return mische(teile)


def _buchfink(rng):
    teile, t = [], 0.05
    for _ in range(rng.integers(1, 3)):
        n = int(rng.integers(10, 14))
        fa, fe = rng.uniform(4300, 4800), rng.uniform(2900, 3300)
        abst = np.linspace(0.12, 0.065, n)
        for i in range(n):
            f = fa + (fe - fa) * i / (n - 1)
            teile.append((t, silbe(0.05, f + 400, f - 300, an=0.004, ab=0.01), 0.8))
            t += abst[i]
        teile.append((t, silbe(0.09, 2800, 4800, kurve=0.7, an=0.006, ab=0.015), 1.0))
        t += 0.11
        teile.append((t, silbe(0.16, 5200, 2600, kurve=1.6, an=0.006, ab=0.03), 1.0))
        t += 0.16 + rng.uniform(1.0, 1.4)
    return mische(teile)


def _spatz(rng):
    teile, t = [], 0.05
    for _ in range(rng.integers(8, 14)):
        d = rng.uniform(0.08, 0.14)
        f = rng.uniform(3000, 3800)
        s = silbe(d, f * 0.85, f * 0.85, kontur=lambda u: 1 + 0.4 * np.sin(np.pi * u),
                  obertoene=((1, 1.0), (2, 0.45), (3, 0.2)), an=0.005, ab=0.02)
        rau = bandpass(rng.normal(0, 1, len(s)), 2500, 6000) * huelle(len(s), 0.005, 0.02)
        teile.append((t, s + 0.25 * rau / (np.max(np.abs(rau)) + 1e-9), rng.uniform(0.6, 1.0)))
        t += d + rng.uniform(0.1, 0.35)
    return mische(teile)


def _ringeltaube(rng):
    f = rng.uniform(330, 400)
    teile, t = [], 0.05
    for _ in range(2):
        for d, laut, pause in [(0.22, 0.8, 0.10), (0.5, 1.0, 0.12), (0.22, 0.75, 0.28), (0.2, 0.7, 0.10), (0.25, 0.75, 0.0)]:
            s = silbe(d, f * 0.95, f * 1.0, kontur=lambda u: 1 + 0.06 * np.sin(np.pi * u),
                      obertoene=((1, 1.0), (2, 0.3), (3, 0.1)), an=0.05, ab=0.08)
            atem = bandpass(rng.normal(0, 1, len(s)), None, 900) * huelle(len(s), 0.05, 0.08)
            teile.append((t, s + 0.08 * atem / (np.max(np.abs(atem)) + 1e-9), laut))
            t += d + pause
        t += 0.7
    return hall(mische(teile), nachhall=1.2, nass=0.35, hell=3000, seed=22)


def _buntspecht(rng):
    teile, t = [], 0.05
    for _ in range(2):
        anzahl = int(rng.integers(12, 18))
        for i in range(anzahl):
            tt = zeit(0.03)
            klopf = (bandpass(rng.normal(0, 1, len(tt)), 600, 2500) * np.exp(-tt / 0.004)
                     + 0.6 * np.sin(TAU * rng.uniform(380, 420) * tt) * np.exp(-tt / 0.012))
            teile.append((t, klopf.astype(np.float32), 1.0 - 0.5 * i / anzahl))
            t += 0.055 - 0.012 * i / anzahl
        t += rng.uniform(0.9, 1.3)
    return hall(mische(teile), nachhall=1.0, nass=0.3, hell=5000, seed=23)


def _rotkehlchen(rng):
    teile, t = [], 0.05
    for _ in range(rng.integers(10, 16)):
        if rng.random() < 0.25:  # Perlender Triller
            f = rng.uniform(4000, 6500)
            for k in range(5):
                teile.append((t, silbe(0.025, f * (1.1 if k % 2 else 1.0), f * 0.95, an=0.003, ab=0.008), 0.7))
                t += 0.035
        else:
            d = rng.uniform(0.04, 0.18)
            f0 = rng.uniform(3000, 7000)
            f1 = float(np.clip(f0 * rng.uniform(0.6, 1.5), 2500, 8000))
            teile.append((t, silbe(d, f0, f1, kurve=rng.uniform(0.5, 2), an=0.005, ab=0.02), rng.uniform(0.5, 1.0)))
            t += d
        t += rng.uniform(0.01, 0.12)
    return mische(teile)


VOGELARTEN = {
    "kuckuck": _kuckuck, "kohlmeise": _kohlmeise, "amsel": _amsel, "buchfink": _buchfink,
    "spatz": _spatz, "ringeltaube": _ringeltaube, "buntspecht": _buntspecht, "rotkehlchen": _rotkehlchen,
}


def vogel(rng, art, **_):
    s = VOGELARTEN[art](rng)
    s = hall(normiere(s), nachhall=0.9, nass=0.25, hell=8000, seed=20)
    return mindestlaenge(trimme(s), 2.0)


# ================================================================ Verzeichnis

ERZEUGER = {
    "gong": gong,
    "hammer_serie": hammer_serie,
    "hammer_einzel": hammer_einzel,
    "fehlschlag": fehlschlag,
    "hammer_faellt": hammer_faellt,
    "tuer": tuer,
    "feuer": feuer,
    "vogel": vogel,
}
