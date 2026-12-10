#!/usr/bin/env python3
"""Приведение plants-detail.json к правильному формату: id -> {turbines: ...}."""
import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
d = json.load(open(P, encoding='utf-8'))
out = {}
for k, v in d.items():
    if isinstance(v, str):
        out[k] = {'turbines': v}
    else:
        out[k] = v
json.dump(out, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Приведено записей:', len(out))
