# Fertigungsdaten Wagendecoder Rev 1

**Bestellt wird das Panel. Bei JLCPCB genau diese drei Dateien hochladen:**

| Feld bei JLCPCB | Datei |
|---|---|
| Gerber | `wagendecoder_panel_gerber.zip` |
| BOM | `wagendecoder_panel_bom_v2.csv` |
| CPL | `wagendecoder_panel_cpl_v4.csv` |

150 Teile = 6 Decoder × 25. Nullpunkt ist der Gerber-Ursprung, die untere linke Ecke des Panels liegt bei X100 / Y−172 mm.
Vergleichsbild für die Vorschau: [`panel_bestueckung_check.png`](../docs/panel_bestueckung_check.png).

| Andere Dateien | Zweck |
|---|---|
| `wagendecoder_gerber.zip`, `wagendecoder_bom_jlcpcb.csv`, `wagendecoder_cpl_jlcpcb.csv` | **nur Einzelplatine**, nicht mit dem Panel-Gerber mischen: Sonst ist nur ein Decoder bestückt, und seine Teile liegen verschoben auf der oberen Randleiste |
| `wagendecoder_panel_bom_jlcpcb.csv`, `wagendecoder_panel_cpl_jlcpcb.csv` | **veraltet**, ersetzt durch BOM `_v2` und CPL `_v4` |
| `wagendecoder_panel_cpl_v2.csv` | **veraltet**, U1 (HT7533) um 180° verdreht |
| `wagendecoder_panel_cpl_v3.csv` | **veraltet**, U1 (HT7533) 0,62 mm zu weit rechts (Richtung Lasche) |
| `*_tht_selbst.csv` | leer, es gibt keine THT-Teile |
