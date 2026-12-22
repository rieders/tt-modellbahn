"""Pfade zu KiCad 10 (kicad-cli und Bibliotheken).

kicad-cli ist auf dem Entwicklungsrechner nicht im PATH. Deshalb gilt: erst PATH,
dann die Umgebungsvariable KICAD_CLI, dann der Standard-Installationspfad.
"""
import os
import shutil

STANDARD = r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'


def kicad_cli():
    for kandidat in (shutil.which('kicad-cli'), os.environ.get('KICAD_CLI'), STANDARD):
        if kandidat and os.path.isfile(kandidat):
            return kandidat
    raise FileNotFoundError('kicad-cli (KiCad 10) nicht gefunden – PATH, KICAD_CLI oder ' + STANDARD)


def kicad_share():
    return os.path.normpath(os.path.join(os.path.dirname(kicad_cli()), '..', 'share', 'kicad'))
