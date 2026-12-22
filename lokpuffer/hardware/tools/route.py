"""Routet den Lokpuffer mit Freerouting (ohne Oberfläche) und legt die GND-Flächen an.

Aufruf (aus dem Projektordner, mit dem Python von KiCad 10):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\route.py [--versuche 6] [--nur-verbinden]
Die Platine wird dabei jedes Mal frisch aus platine.py erzeugt (Handarbeit am Layout geht verloren).

Ablauf:
  1. feste Vorrouten (Sammelschienen VCAP/GND) und Sperrflächen aus tools/vorrouten.py
  2. Export Specctra-DSN → Freerouting (Java, -Xmx6g) in zwei Stufen:
       a) nur Verbindungen herstellen (ohne Optimierung) → Zwischenstand freerouting/*_verbunden.ses
       b) Optimierung, max. 20 Durchgänge bzw. 15 min → *_optimiert.ses
     Scheitert b) (Speicher, Zeit), wird a) übernommen. --nur-verbinden überspringt b).
     → Import SES
  3. GND-Flächen auf F.Cu und B.Cu, füllen, speichern
Ein Versuch gilt nur, wenn DRC (mit Schaltplanabgleich) sauber ist und tools/trennpruefung.py
an allen Trennlinien keine offene Verbindung findet; sonst wird neu geroutet.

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
BOARD = os.path.join(PROJ, 'lokpuffer.kicad_pcb')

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
        z.SetMinThickness(mm(0.2))
        z.SetThermalReliefGap(mm(0.3))            # Handlötung: Wärmefallen, aber kräftige Stege
        z.SetThermalReliefSpokeWidth(mm(0.4))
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
OPT_ZEIT = 3 * 60            # max. Laufzeit der Optimierung in s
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


MIN_BAHN = 0.15               # Mindestbreite (Regeln in gen.py); Freerouting verengt an engen Stellen ("neck-down")


def bahnen_mindestbreite(board):
    n = 0
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetWidth() < mm(MIN_BAHN):
            t.SetWidth(mm(MIN_BAHN))
            n += 1
    return n


LEISTUNG = {'VS', 'VS_L', 'VCAP'}      # GND hat zusätzlich Flächen auf beiden Seiten
MIN_LEISTUNG = 0.3
MAX_DUENN = 12.0                       # mm; 0,15 mm × 12 mm ≈ 40 mΩ, bei 1 A Entladestrom unkritisch


def duenn(board):
    """Länge (mm) der Leiterbahnen von Leistungsnetzen unter MIN_LEISTUNG (Freerouting verengt sonst ganze Wege)."""
    return sum(t.GetLength() for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK'
               and t.GetNetname() in LEISTUNG and t.GetWidth() < mm(MIN_LEISTUNG) - 1) / 1e6


ABSTAND = 0.2                          # wie Netzklassen in gen.py
RAND_ABSTAND = 0.25


def verbreitern(board):
    """Dünne Stücke der Leistungsnetze auf MIN_LEISTUNG verbreitern, wo Abstand zu fremden Netzen und Rand reicht
    (Handlötung: schmale Bahnen am Pad lösen sich leichter). Rückgabe: (verbreitert, bleibt dünn)."""
    kante = board.GetBoardEdgesBoundingBox()
    innen = (kante.GetLeft() + mm(RAND_ABSTAND), kante.GetTop() + mm(RAND_ABSTAND),
             kante.GetRight() - mm(RAND_ABSTAND), kante.GetBottom() - mm(RAND_ABSTAND))
    fremd = [(p, p.GetNetCode()) for f in board.GetFootprints() for p in f.Pads()]
    fremd += [(t, t.GetNetCode()) for t in board.GetTracks()]
    ok, rest = 0, 0
    for t in list(board.GetTracks()):
        if t.GetClass() != 'PCB_TRACK' or t.GetNetname() not in LEISTUNG or t.GetWidth() >= mm(MIN_LEISTUNG) - 1:
            continue
        alt = t.GetWidth()
        lage = t.GetLayer()
        for breite in (MIN_LEISTUNG, 0.25, 0.2):          # so breit wie möglich
            if mm(breite) <= alt:
                break
            t.SetWidth(mm(breite))
            form = t.GetEffectiveShape(lage)
            bb = t.GetBoundingBox()
            frei = (bb.GetLeft() >= innen[0] and bb.GetTop() >= innen[1] and bb.GetRight() <= innen[2]
                    and bb.GetBottom() <= innen[3])
            for item, net in fremd if frei else []:
                if net == t.GetNetCode() or not item.IsOnLayer(lage):
                    continue
                if item.GetEffectiveShape(lage).Collide(form, mm(ABSTAND) - 1000):
                    frei = False
                    break
            if frei:
                break
            t.SetWidth(alt)
        if t.GetWidth() >= mm(MIN_LEISTUNG) - 1:
            ok += 1
        else:
            rest += 1
            print(f'    {t.GetNetname()} bleibt {pcbnew.ToMM(t.GetWidth()):.2f} mm ({t.GetLength() / 1e6:.1f} mm lang)')
    return ok, rest


def offen(board):
    board.BuildConnectivity()
    return board.GetConnectivity().GetUnconnectedCount(False)


def route_einmal(nur_verbinden):
    subprocess.run([sys.executable, '-I', os.path.join(HIER, 'platine.py'), '--neu'], check=True,
                   capture_output=True)
    board = pcbnew.LoadBoard(BOARD)
    vorrouten.spuren(board)
    vorrouten.sperren(board)
    zwischen = os.path.join(PROJ, 'freerouting')          # Zwischenstände (*.dsn/*.ses, nicht im Repo)
    os.makedirs(zwischen, exist_ok=True)
    dsn_a = os.path.join(zwischen, 'puffer.dsn')
    dsn_b = os.path.join(zwischen, 'puffer_verbunden.dsn')
    ses_a = os.path.join(zwischen, 'puffer_verbunden.ses')
    ses_b = os.path.join(zwischen, 'puffer_optimiert.ses')
    for d in (ses_a, ses_b):
        if os.path.exists(d):
            os.remove(d)
    if not specctra(pcbnew.ExportSpecctraDSN, board, dsn_a):
        raise SystemExit('DSN-Export fehlgeschlagen')
    if not freerouting(dsn_a, ses_a, zwischen, False, OPT_ZEIT):
        raise SystemExit('Freerouting Stufe 1 lieferte kein Ergebnis')
    if not specctra(pcbnew.ImportSpecctraSES, board, ses_a):
        raise SystemExit('SES-Import fehlgeschlagen')
    if not nur_verbinden and offen(board) == 0:
        if specctra(pcbnew.ExportSpecctraDSN, board, dsn_b) and freerouting(dsn_b, ses_b, zwischen, True, OPT_ZEIT):
            if not specctra(pcbnew.ImportSpecctraSES, board, ses_b):
                raise SystemExit('SES-Import (Stufe 2) fehlgeschlagen')
    vorrouten.temp_sperren_entfernen(board)
    return board


def drc_fehler():
    """Fehler und offene Verbindungen laut kicad-cli (inkl. Schaltplanabgleich)."""
    sys.path.insert(0, HIER)
    from kicad_pfad import kicad_cli
    rpt = os.path.join(PROJ, 'freerouting', 'drc.rpt')
    subprocess.run([kicad_cli(), 'pcb', 'drc', '--schematic-parity', '--severity-error', '-o', rpt, BOARD],
                   capture_output=True)
    txt = open(rpt, encoding='utf-8', errors='replace').read()
    return sum(int(n) for n in __import__('re').findall(r'\*\* Found (\d+) ', txt))


def main():
    """Routet bis zu VERSUCHE-mal neu (Freerouting ist nicht deterministisch), bis DRC und Verbindungen sauber sind."""
    sys.stdout.reconfigure(encoding='utf-8')
    nur_verbinden = '--nur-verbinden' in sys.argv
    versuche = int(sys.argv[sys.argv.index('--versuche') + 1]) if '--versuche' in sys.argv else 8
    for i in range(1, versuche + 1):
        board = route_einmal(nur_verbinden)
        rest = offen(board)
        n = bahnen_mindestbreite(board)
        vb, vr = verbreitern(board)
        print(f'  Leistungsnetze: {vb} Stücke auf {MIN_LEISTUNG} mm verbreitert, {vr} bleiben schmaler', flush=True)
        flaechen(board)
        board.Save(BOARD)
        f = drc_fehler() if rest == 0 else -1
        d = duenn(board)
        trenn = f == 0 and subprocess.run([sys.executable, '-I', os.path.join(HIER, 'trennpruefung.py')],
                                          capture_output=True).returncode == 0
        print(f'Versuch {i}: {rest} offene Verbindungen, {n} Stücke auf {MIN_BAHN} mm verbreitert, '
              f'DRC-Fehler {f if f >= 0 else "–"}, Trennlinien {"ok" if trenn else "nicht ok"}, '
              f'Leistung < {MIN_LEISTUNG} mm: {d:.1f} mm', flush=True)
        if rest == 0 and f == 0 and trenn and d <= MAX_DUENN:
            break
    n_t = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK')
    n_v = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')
    print(f'gespeichert: {n_t} Leiterbahnstücke, {n_v} Vias')


if __name__ == '__main__':
    main()
