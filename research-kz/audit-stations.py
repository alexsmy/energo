#!/usr/bin/env python3
"""Аудит карточек станций: какие поля пусты/не подтверждены."""
import csv, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(ROOT, 'data', 'kz', 'plants.tsv')
PD = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
rows = list(csv.DictReader(open(PL, encoding='utf-8'), delimiter='|'))
pd = json.load(open(PD, encoding='utf-8'))
F = ['name','type','region','capacity','conf','sources','tech']
print('Станций:', len(rows))
counts = {}
for r in rows:
    detail = pd.get(r['id'], {})
    miss = [f for f in F if not r.get(f) or r.get(f) == 'не подтверждены']
    dm = [f for f in ('turbines','units','equipment','repairs','wiki','year')
          if not detail.get(f)]
    if miss or dm:
        print(f"{r['id']:18s} {r['name'][:32]:34s} | TSV: {','.join(miss)} | detail: {','.join(dm)}")
        for f in miss: counts[f] = counts.get(f, 0) + 1
        for f in dm: counts[f] = counts.get(f, 0) + 1
print('\nИТОГО по полям:', counts)
print('Без turbines:', sum(1 for r in rows if not pd.get(r['id'],{}).get('turbines')))
