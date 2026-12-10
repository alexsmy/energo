#!/usr/bin/env python3
"""Универсальный апплаер AI-контактов: читает JSON-файл id->{field:value}."""
import csv, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
U = 'не подтверждены'
F = ['id','parent','kind','name','full','type','activity','region','address','phone',
     'email','site','procUrl','inn','kpp','ogrn','ceo','contact','method','etp',
     'capacity','status','conf','sources','notes','chiefEngineer','chiefDesigner',
     'procContact','procPhone','procEmail','tech']
SRC = 'https://www.google.com/search?udm=50'

def apply(data, label):
    rows = list(csv.DictReader(open(P, encoding='utf-8'), delimiter='|'))
    changed = 0
    for r in rows:
        d = data.get(r['id'])
        if not d: continue
        srcs = r['sources'].split(';') if r['sources'] else []
        org_changed = False
        for f, v in d.items():
            if r[f] in ('', U):
                r[f] = v
                changed += 1
                org_changed = True
        if org_changed and SRC not in srcs:
            srcs.append(SRC)
            r['sources'] = ';'.join(srcs)
    with open(P, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=F, delimiter='|')
        w.writeheader()
        for r in rows: w.writerow({k: r.get(k,'') for k in F})
    print(f'{label}: заполнено полей {changed}')

if __name__ == '__main__':
    path = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else path
    apply(json.load(open(path, encoding='utf-8')), label)
