#!/usr/bin/env python3
"""Точечная проверка фактов через Wikipedia API (только исследование KZ)."""
import html
import json
import subprocess
import sys
import tempfile
import urllib.parse

TITLES = sys.argv[1:]


def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    path = tempfile.mktemp(prefix='kz-wiki-', dir=tempfile.gettempdir())
    subprocess.run(['curl', '-sS', '-m', '25', '-o', path, url], check=False, timeout=30)
    with open(path, encoding='utf-8', errors='ignore') as f:
        return json.load(f)


def main():
    data = api({
        'action': 'query', 'format': 'json', 'redirects': 1,
        'prop': 'extracts|coordinates|pageprops', 'exintro': 1,
        'explaintext': 1, 'colimit': 'max', 'titles': '|'.join(TITLES),
    })
    for page in data['query']['pages'].values():
        print('\n===', page.get('title'), '===')
        coords = page.get('coordinates')
        if coords:
            c = coords[0]
            print('COORD:', c['lat'], c['lon'])
        text = html.unescape(page.get('extract', '')).strip()
        print(text[:1600].replace('\n', ' '))


if __name__ == '__main__':
    main()
