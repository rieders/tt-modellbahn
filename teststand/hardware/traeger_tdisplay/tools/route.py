"""Routet die Trägerplatine mit Freerouting (ohne Oberfläche) und legt die GND-Flächen an.

Aufruf (aus dem Projektordner, mit dem Python von KiCad 10):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\route.py [--neu] [--nur-verbinden]

Ablauf:
  1. Thermovias 0,3/0,6 mm unter dem Exposed Pad des DRV8874 (fixiert, GND),
     feste Vorrouten und Sperrflächen aus tools/vorrouten.py
  2. Export Specctra-DSN → Freerouting (Java, -Xmx6g) in zwei Stufen:
       a) nur Verbindungen herstellen (ohne Optimierung) → Zwischenstand freerouting/*_verbunden.ses
       b) Optimierung, max. 20 Durchgänge bzw. 15 min → *_optimiert.ses
     Scheitert b) (Speicher, Zeit), wird a) übernommen. --nur-verbinden überspringt b).
     → Import SES
  3. GND-Flächen auf F.Cu und B.Cu (Antennen-Sperrfläche bleibt frei), füllen, speichern
Danach: DRC mit kicad-cli (tools/drc.py bzw. kicad-cli pcb drc).

Freerouting-JAR: Umgebungsvariable FREEROUTING_JAR, sonst das KiCad-Plugin
"app_freerouting_kicad-plugin" unter Dokumente\\KiCad\\10.0\\3rdparty.
Java ≥ 21: Umgebungsvariable JAVA, sonst Eclipse Adoptium, sonst PATH.
"""
import glob
import os
import shutil
import subprocess
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vorrouten  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
BOARD = os.path.join(PROJ, 'traeger_tdisplay.kicad_pcb')

VIA_D, VIA_B, VIA_RASTER = 0.6, 0.3, 1.2      # Thermovias DRV8874
FL_NAME = 'GND_Flaeche'


def zonen(board):
    """Alle Zonen der Platine (board.Zones() liefert in KiCad 10 beim Iterieren rohe Zeiger)."""
    return [board.GetArea(i) for i in range(board.GetAreaCount())]


def dokumente():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as k:
            return os.path.expandvars(winreg.QueryValueEx(k, 'Personal')[0])
    except OSError:
        return os.path.expanduser('~/Documents')


def freerouting_jar():
    if os.environ.get('FREEROUTING_JAR'):
        return os.environ['FREEROUTING_JAR']
    treffer = sorted(glob.glob(os.path.join(dokumente(), 'KiCad', '10.0', '3rdparty', 'plugins', '*',
                                            'jar', 'freerouting*.jar')))
    if not treffer:
        raise SystemExit('Freerouting-JAR nicht gefunden (FREEROUTING_JAR setzen)')
    return treffer[-1]


def java():
    if os.environ.get('JAVA'):
        return os.environ['JAVA']
    treffer = sorted(glob.glob(r'C:\Program Files\Eclipse Adoptium\jdk-*\bin\java.exe'))
    return treffer[-1] if treffer else shutil.which('java')


def mm(v):
    return pcbnew.FromMM(v)


def fp(board, ref):
    return next(f for f in board.GetFootprints() if f.GetReference() == ref)


def thermovias(board):
    gnd = board.FindNet('GND')
    ep = next(p for p in fp(board, 'U4').Pads() if p.GetNumber() == '17')
    bb = ep.GetBoundingBox()
    w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
    nx = int((w - VIA_D) // VIA_RASTER) + 1
    ny = int((h - VIA_D) // VIA_RASTER) + 1
    cx, cy = pcbnew.ToMM(ep.GetPosition().x), pcbnew.ToMM(ep.GetPosition().y)
    for i in range(nx):
        for j in range(ny):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(mm(cx + (i - (nx - 1) / 2) * VIA_RASTER),
                                          mm(cy + (j - (ny - 1) / 2) * VIA_RASTER)))
            v.SetWidth(mm(VIA_D))
            v.SetDrill(mm(VIA_B))
            v.SetNet(gnd)
            v.SetLocked(True)
            board.Add(v)
    print(f'Thermovias DRV8874: {nx} × {ny} = {nx * ny} (Ø {VIA_D}/{VIA_B} mm, Raster {VIA_RASTER} mm, '
          f'EP {w:.1f} × {h:.1f} mm)')


def flaechen(board):
    gnd = board.FindNet('GND')
    r = board.GetBoardEdgesBoundingBox()
    for lage, name in ((pcbnew.B_Cu, 'unten'), (pcbnew.F_Cu, 'oben')):
        z = pcbnew.ZONE(board)
        z.SetLayer(lage)
        z.SetNet(gnd)
        z.SetZoneName(f'{FL_NAME}_{name}')
        z.SetAssignedPriority(0)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetLocalClearance(mm(0.3))
        o = z.Outline()
        o.NewOutline()
        for x, y in ((r.GetLeft(), r.GetTop()), (r.GetRight(), r.GetTop()),
                     (r.GetRight(), r.GetBottom()), (r.GetLeft(), r.GetBottom())):
            o.Append(pcbnew.VECTOR2I(x, y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def specctra(fn, board, datei):
    try:
        return fn(board, datei)
    except TypeError:
        return fn(datei)


# ------------------------------------------------------------------ Freerouting
JAVA_XMX = '6g'               # feste Speichergrenze der JVM
OPT_PASSES = 20               # max. Optimierungsdurchgänge
OPT_ZEIT = 15 * 60            # max. Laufzeit der Optimierung in s
ROUTE_PASSES = 100            # max. Entflechtungsdurchgänge (Stufe 1)
THREADS = 8


def freerouting(dsn, ses, log_ordner, optimieren, zeit_s):
    """Ein Freerouting-Lauf ohne Oberfläche. Rückgabe: (ok, Kurzprotokoll)."""
    hh, rest = divmod(zeit_s, 3600)
    cmd = [java(), f'-Xmx{JAVA_XMX}', '-XX:+ExitOnOutOfMemoryError', '-jar', freerouting_jar(),
           '-de', dsn, '-do', ses, '-mp', str(ROUTE_PASSES), '-mt', str(THREADS),
           f'--router.optimizer.enabled={str(optimieren).lower()}',
           f'--router.optimizer.max_passes={OPT_PASSES}',
           f'--router.job_timeout={hh:02d}:{rest // 60:02d}:{rest % 60:02d}',
           '--gui.enabled=false', '--api_server.enabled=false', '--mcp_server.enabled=false',
           '--usage_and_diagnostic_data.disable_analytics=true',
           f'--logging.file.location={log_ordner}']
    stufe = 'Optimierung' if optimieren else 'nur Verbindungen'
    print(f'Freerouting ({stufe}): -Xmx{JAVA_XMX}, max. {zeit_s // 60} min'
          + (f', max. {OPT_PASSES} Optimierungsdurchgänge' if optimieren else ''), flush=True)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace',
                           timeout=zeit_s + 120)
        text, code = r.stdout + r.stderr, r.returncode
    except subprocess.TimeoutExpired as e:
        text, code = (e.stdout or '') + (e.stderr or '') if isinstance(e.stdout, str) else '', 'Zeitlimit'
    with open(os.path.join(log_ordner, f'freerouting_{"opt" if optimieren else "route"}.log'), 'w',
              encoding='utf-8') as f:
        f.write(text)
    for z in text.splitlines():
        if any(k in z.lower() for k in ('unrouted', 'completed', 'error', 'exception', 'outofmemory',
                                         'pass #', 'score', 'timeout', 'finished')):
            print('  ', z.strip()[:170])
    ok = os.path.isfile(ses) and os.path.getsize(ses) > 0
    if not ok:
        print(f'   → kein Ergebnis (Exit {code})')
    return ok


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    nur_verbinden = '--nur-verbinden' in sys.argv
    if '--neu' in sys.argv:
        # frisch aus platine.py erzeugen (Löschen von Leiterbahnen per Python macht in KiCad 10
        # die Zonen-Objekte unbrauchbar)
        subprocess.run([sys.executable, '-I', os.path.join(HIER, 'platine.py'), '--neu'], check=True,
                       capture_output=True)
    board = pcbnew.LoadBoard(BOARD)
    if len(board.GetTracks()):
        raise SystemExit('Platine hat schon Leiterbahnen – mit --neu neu erzeugen und routen')
    thermovias(board)
    vorrouten.spuren(board)
    vorrouten.sperren(board)
    zwischen = os.path.join(PROJ, 'freerouting')          # Zwischenstände (*.dsn/*.ses, nicht im Repo)
    os.makedirs(zwischen, exist_ok=True)
    dsn_a = os.path.join(zwischen, 'traeger.dsn')
    dsn_b = os.path.join(zwischen, 'traeger_verbunden.dsn')
    ses_a = os.path.join(zwischen, 'traeger_verbunden.ses')
    ses_b = os.path.join(zwischen, 'traeger_optimiert.ses')
    for d in (ses_a, ses_b):
        if os.path.exists(d):
            os.remove(d)
    if not specctra(pcbnew.ExportSpecctraDSN, board, dsn_a):
        raise SystemExit('DSN-Export fehlgeschlagen')
    # Stufe 1: nur Verbindungen herstellen → Zwischenstand
    if not freerouting(dsn_a, ses_a, zwischen, False, OPT_ZEIT):
        raise SystemExit('Freerouting Stufe 1 lieferte kein Ergebnis')
    print('Zwischenstand gesichert:', os.path.relpath(ses_a, PROJ))
    if not specctra(pcbnew.ImportSpecctraSES, board, ses_a):
        raise SystemExit('SES-Import fehlgeschlagen')
    # Stufe 2: Optimierung auf dem Zwischenstand (begrenzt); scheitert sie, bleibt der Zwischenstand
    if not nur_verbinden:
        if specctra(pcbnew.ExportSpecctraDSN, board, dsn_b) and freerouting(dsn_b, ses_b, zwischen, True, OPT_ZEIT):
            if specctra(pcbnew.ImportSpecctraSES, board, ses_b):
                print('übernommen:', os.path.relpath(ses_b, PROJ))
            else:
                raise SystemExit('SES-Import (Stufe 2) fehlgeschlagen')
        else:
            print('Optimierung ohne Ergebnis – Zwischenstand bleibt')
    vorrouten.temp_sperren_entfernen(board)
    flaechen(board)
    board.Save(BOARD)
    n_t = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK')
    n_v = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')
    print(f'gespeichert: {n_t} Leiterbahnstücke, {n_v} Vias')


if __name__ == '__main__':
    main()
