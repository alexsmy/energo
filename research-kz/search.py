#!/usr/bin/env python3
"""Поиск для исследования KZ: DDG Lite, при блокировке — Bing. Компактный вывод."""
import base64
import html
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

OUT = os.path.join(os.path.dirname(__file__), 'ddg')
os.makedirs(OUT, exist_ok=True)
TMP = tempfile.gettempdir()


def get(url):
    path = os.path.join(TMP, 'kz-search-' + str(os.getpid()) + '.html')
    subprocess.run(['curl', '-sS', '-m', '25', '-A',
                    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36',
                    '-o', path, url], check=False, timeout=30)
    with open(path, encoding='utf-8', errors='ignore') as f:
        return f.read()


def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def parse_ddg(markup, limit=8):
    rows = re.findall(
        r"<a[^>]+href=['\"]([^'\"]+)['\"][^>]+class=['\"]result-link['\"][^>]*>(.*?)</a>"
        r"[\s\S]*?<td[^>]+class=['\"]result-snippet['\"][^>]*>(.*?)</td>", markup, re.S)
    out = []
    for href, title, snippet in rows[:limit]:
        m = re.search(r'uddg=([^&]+)', href)
        if m:
            href = urllib.parse.unquote(m.group(1))
        out.append((clean(title), href, clean(snippet)[:520]))
    return out


def bing_url(href):
    href = html.unescape(href)
    m = re.search(r'[?&]u=a1([^&]+)', href)
    if m:
        try:
            return base64.urlsafe_b64decode(m.group(1) + '===').decode('utf-8', 'ignore')
        except Exception:
            pass
    return href


def parse_bing(markup, limit=8):
    out = []
    for li in re.findall(r'<li class="b_algo"[\s\S]*?</li>', markup)[:limit]:
        m = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>([\s\S]*?)</a>', li)
        p = re.search(r'<p[^>]*>([\s\S]*?)</p>', li)
        if not m:
            continue
        out.append((clean(m.group(2)), bing_url(m.group(1)),
                    clean(p.group(1))[:520] if p else ''))
    return out


def main():
    query = ' '.join(sys.argv[1:])
    slug = re.sub(r'[^a-z0-9]+', '-', query.lower())[:80] or 'query'
    ddg = get('https://lite.duckduckgo.com/lite/?q=' + urllib.parse.quote_plus(query))
    with open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8') as f:
        f.write(ddg)
    rows = parse_ddg(ddg)
    engine = 'DDG Lite'
    if not rows:
        bing = get('https://www.bing.com/search?q=' + urllib.parse.quote_plus(query)
                   + '&setlang=ru')
        rows = parse_bing(bing)
        engine = 'Bing'
    print('QUERY:', query, '| engine:', engine, '| results:', len(rows))
    for title, href, snippet in rows:
        print('\n*', title, '\n ', href, '\n ', snippet)


if __name__ == '__main__':
    main()
