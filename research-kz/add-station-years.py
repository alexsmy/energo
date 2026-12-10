#!/usr/bin/env python3
"""Добавление года ввода из energybase-details.json и wiki-turbines.json в plants-detail."""
import json, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'C:\Users\alexs\Downloads\energo'
HERE = os.path.join(ROOT, 'research-kz')
P = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
d = json.load(open(P, encoding='utf-8'))
eb = json.load(open(os.path.join(HERE, 'energybase-details.json'), encoding='utf-8'))
wt = json.load(open(os.path.join(HERE, 'wiki-turbines.json'), encoding='utf-8'))
name_to_id = {}
pl = list(__import__('csv').DictReader(open(os.path.join(ROOT,'data','kz','plants.tsv'), encoding='utf-8'), delimiter='|'))
for r in pl:
    name_to_id[r['name']] = r['id']

def norm(s):
    s = s.lower().replace('ё','е').replace('имени','им.')
    return re.sub(r'[^а-я0-9]+','',s)

# год из energybase-clean: ключ — название станции
cnt = 0
for name, vals in eb.items():
    pid = name_to_id.get(name)
    if not pid:
        for n, i in name_to_id.items():
            if norm(n) == norm(name) or (len(norm(n))>6 and norm(n) in norm(name)):
                pid = i; break
    if not pid: continue
    rec = d.setdefault(pid, {})
    y = vals.get('year','') or vals.get('Год ввода в эксплуатацию','') or ''
    m = re.search(r'(\d{4})', y)
    if m and not rec.get('year'):
        rec['year'] = m.group(1); cnt += 1
    if not rec.get('wiki'):
        u = wt.get(name, {}).get('query','')
        if u: rec['wiki'] = 'https://ru.wikipedia.org/wiki/' + u.replace(' ', '_')
json.dump(d, open(P,'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Годов добавлено:', cnt, '| detail:', len(d))
