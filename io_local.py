"""Entrées CSV, rapport des tests et rendu autonome sans serveur."""
import csv
import json
import sys
import unittest
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUT = ROOT / 'exports'
UI = ROOT / 'interface'
for folder in (DATA, OUT):
    folder.mkdir(exist_ok=True)


def write(name, rows, folder=DATA, fields=None):
    rows = list(rows)
    with (folder / f'{name}.csv').open('w', encoding='utf-8-sig', newline='') as fp:
        w = csv.DictWriter(fp, delimiter=';', fieldnames=fields or list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read(name, folder=DATA):
    with (folder / f'{name}.csv').open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp, delimiter=';'))


def dump(name, obj):
    (OUT / f'{name}.json').write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def render(data, theme):
    page = (UI / 'index.html').read_text(encoding='utf-8')
    for name in ('style.css', 'outils.js', 'tableau.js'):
        page = page.replace(f'__{name}__', (UI / name).read_text(encoding='utf-8').strip())
    for key, value in theme.items():
        page = page.replace(f'__{key}__', value)
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    (ROOT / 'index.html').write_text(page.replace('__JSON__', payload.replace('<', r'\u003c')), encoding='utf-8')


def verify():
    stream = StringIO()
    suite = unittest.defaultTestLoader.discover(str(ROOT), pattern='test_*.py')
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    report = stream.getvalue()
    print(report)
    if not result.wasSuccessful() or not result.testsRun:
        sys.exit(1)
    (ROOT / 'docs' / 'tests.txt').write_text(report.split('-----')[0] + f'\n{result.testsRun} tests réussis.\n', encoding='utf-8')
