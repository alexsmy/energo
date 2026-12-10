#!/usr/bin/env python3
import csv, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT,'data','kz','entities.tsv'),encoding='utf-8'),delimiter='|'))
F = ['name','full','type','activity','region','address','phone','email','site','procUrl',
     'inn','ceo','contact','method','etp','capacity','status','conf','sources','notes',
     'chiefEngineer','chiefDesigner','procContact','procPhone','procEmail','tech']
byf = {}
for r in rows:
    for f in F:
        if r.get(f) == 'не подтверждены':
            byf.setdefault(f, []).append(r['id'])
for f, ids in sorted(byf.items(), key=lambda x: -len(x[1])):
    if f in ('kpp','ogrn'): continue
    print(f'\n### {f} ({len(ids)})')
    print(', '.join(ids))
