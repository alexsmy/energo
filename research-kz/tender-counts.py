#!/usr/bin/env python3
"""Симуляция фильтра закупок KZ при разной archiveDepthDays."""
import json, sys, io, os, datetime, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'data', 'kz', 'tenders.json'), encoding='utf-8'))
recs = d['records']
now = datetime.date.today()

def eff(r):
    s = (str(r.get('status','')) + ' ' + str(r.get('stage',''))).lower()
    if re.search(r'заверш|отмен|несостоявш|прекращ|архив|работ.*комисс|closed|cancel', s):
        return 'archive'
    dl = str(r.get('deadline') or '')[:10]
    if not dl: return 'active'
    return 'active' if dl >= now.isoformat() else 'archive'

print('Всего записей:', len(recs))
print('phase (из данных): active=', sum(1 for r in recs if r.get('phase') != 'archive'),
      'archive=', sum(1 for r in recs if r.get('phase') == 'archive'))
print('effectivePhase: active=', sum(1 for r in recs if eff(r) == 'active'),
      'archive=', sum(1 for r in recs if eff(r) == 'archive'))
print()
for days in (30, 45, 60, 90):
    cutoff = (now - datetime.timedelta(days=days)).isoformat()
    shown = [r for r in recs if not (str(r.get('published') or r.get('deadline') or '')[:10] and
                                      str(r.get('published') or r.get('deadline') or '')[:10] < cutoff)]
    a = sum(1 for r in shown if eff(r) == 'active')
    ar = len(shown) - a
    print(f'archiveDepthDays={days}: показывается {len(shown)}, active={a}, archive={ar}')
print()
from collections import Counter
print('По источникам:', Counter(r.get('source') for r in recs))
print('Дата published min:', min(str(r.get('published') or '')[:10] for r in recs if r.get('published')))
