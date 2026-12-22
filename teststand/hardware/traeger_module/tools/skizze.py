"""Platzierungsskizze Trägerplatine Rev M (Konzept, Phase 1).

Erzeugt docs/platzierung_rev_m.png. Koordinaten wie bei Rev A und im Gehäuse:
mm ab linker hinterer Platinenecke, x nach rechts, y nach vorn (Draufsicht).
Die Tabelle TEILE ist die Grundlage für die Tabelle PLATZ in Phase 2.

Aufruf (System-Python mit matplotlib):  python -I tools/skizze.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

BREITE, TIEFE = 94.0, 72.0
ZIEL = Path(__file__).resolve().parent.parent / "docs" / "platzierung_rev_m.png"

FARBE = {
    "modul": "#cfe3ff",
    "leistung": "#ffd9b3",
    "stecker": "#d9f2d0",
    "klein": "#eeeeee",
    "sperr": "#ffcccc",
}

# Name, x, y, Breite, Tiefe, Art, Beschriftung
TEILE = [
    ("J1", 7.0, -1.0, 9.0, 14.4, "stecker", "J1 DC 5,5/2,1\n(Öffnung hinten)"),
    ("F1", 18.0, 1.5, 9.0, 4.5, "leistung", "F1 PTC 1,6 A"),
    ("Q1", 18.0, 7.5, 10.0, 5.0, "leistung", "Q1 IRF4905\nstehend"),
    ("D1R1", 18.0, 14.0, 10.0, 4.0, "klein", "D1 Z15, R1"),
    ("A2", 31.0, 1.0, 25.4, 20.32, "modul", "A2 INA219 (Adafruit 904)\n25,4 × 20,3\nLeiste 1×6 vorn"),
    ("A3", 59.0, 1.5, 15.24, 17.78, "modul", "A3 Pololu\nDRV8876\n15,2 × 17,8\n2 × 1×7"),
    ("J2", 77.0, -1.0, 10.2, 9.0, "stecker", "J2 Gleis\nRM 5,08"),
    ("TPB", 77.0, 22.0, 10.0, 4.0, "klein", "Lötösen\nBanane A/B"),
    ("U1", 7.0, 22.5, 43.2, 21.1, "modul", "U1 LM2596-Modul 43,2 × 21,1, Höhe 14\nIN links · OUT rechts · + oben"),
    ("KLEIN", 52.0, 24.0, 12.0, 17.0, "klein", "D2 1N5819\nC4 100 µ\nR3–R6\nC 100 n"),
    ("TD", 0.5, 45.5, 61.05, 25.51, "modul", "T-Display S3 (61,05 × 25,51), Buchsenleisten 8,5 mm\nUSB-C links an der Kante · Display oben"),
    ("J3", 84.0, 34.0, 10.0, 25.0, "stecker", "J3\nXH-10\n90°\nFlash-\nHalter."),
    ("J4", 68.0, 26.0, 8.0, 6.0, "stecker", "J4 UPDI\nPH-3 90°"),
    ("J5", 66.5, 48.0, 13.5, 3.5, "stecker", "J5 KY-040 1×5"),
    ("J6", 68.0, 36.0, 8.0, 5.0, "stecker", "J6 Qwiic\n(optional)"),
    ("TP", 66.5, 56.0, 16.0, 7.0, "klein", "TP V_IN 5V 3V3\nGND CS VM"),
    ("LED", 66.5, 65.5, 9.0, 4.5, "klein", "LED Power"),
]
ELKO = ("C1", 83.0, 15.5, 5.0, "C1 470 µ\n25 V")  # Mitte x, y, Radius
LOECHER = [("H1", 3.5, 3.5), ("H2", 90.5, 3.5), ("H3", 3.5, 40.0), ("H4", 90.5, 68.5)]
ANTENNE = (52.0, 44.0, 13.5, 28.0)  # kupferfrei (beide Lagen)


def main():
    fig, ax = plt.subplots(figsize=(11, 8.6))
    ax.add_patch(Rectangle((0, 0), BREITE, TIEFE, fc="#2e7d32", alpha=0.12, ec="#2e7d32", lw=2))
    x, y, w, h = ANTENNE
    ax.add_patch(Rectangle((x, y), w, h, fc=FARBE["sperr"], ec="red", ls="--", lw=1.2, alpha=0.6))
    ax.text(x + w / 2, y + 2.5, "Antenne\nkein Kupfer", ha="center", va="top", fontsize=7, color="red")
    for name, x, y, w, h, art, text in TEILE:
        ax.add_patch(Rectangle((x, y), w, h, fc=FARBE[art], ec="black", lw=0.8, alpha=0.85 if name != "TD" else 0.55))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=6.5)
    n, cx, cy, r, text = ELKO
    ax.add_patch(Circle((cx, cy), r, fc=FARBE["leistung"], ec="black", lw=0.8))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=6)
    for n, hx, hy in LOECHER:
        ax.add_patch(Circle((hx, hy), 1.6, fc="white", ec="black", lw=1))
        ax.add_patch(Circle((hx, hy), 3.0, fc="none", ec="grey", lw=0.6, ls=":"))
        ax.text(hx, hy + 4.4, n, ha="center", fontsize=6.5)
    # USB-C-Überstand des T-Display
    ax.add_patch(Rectangle((-3.0, 58.25 - 4.5), 3.5, 9.0, fc="#999999", ec="black", lw=0.6))
    ax.text(-3.4, 58.25, "USB-C", rotation=90, ha="right", va="center", fontsize=7)
    # Leistungspfad
    pfad = [(11.5, 6.5), (22.5, 4), (23, 10), (35, 10), (52, 10), (60, 10), (66, 10), (78, 10), (82, 4)]
    ax.plot(*zip(*pfad), color="#e65100", lw=2.2, alpha=0.7)
    ax.annotate("Leistungspfad ≥ 1,5 mm: DC → PTC → Q1 → INA219 VIN+/− → Pololu VIN, OUT1/2 → J2",
                (40, -4.5), fontsize=7, color="#e65100", ha="center", annotation_clip=False)
    ax.text(BREITE / 2, TIEFE + 4.2, "vorn (niedrige Kante des Pults)", ha="center", fontsize=8)
    ax.text(BREITE / 2, -7.8, "hinten (hohe Kante, Rückwand)", ha="center", fontsize=8)
    ax.set_xlim(-8, BREITE + 4)
    ax.set_ylim(TIEFE + 7, -10)
    ax.set_aspect("equal")
    ax.set_xlabel("x [mm]")
    ax.set_ylabel("y [mm] (nach vorn)")
    ax.set_title(f"Trägerplatine Rev M (Module) – Platzierung Konzept, {BREITE:.0f} × {TIEFE:.0f} mm, Draufsicht")
    ax.grid(True, lw=0.3, alpha=0.4)
    fig.tight_layout()
    fig.savefig(ZIEL, dpi=150)
    print(ZIEL)


if __name__ == "__main__":
    main()
