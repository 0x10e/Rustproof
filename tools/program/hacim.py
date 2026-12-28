"""Programların haftalık kas başına set tablosu: python tools/program/hacim.py [yer] [düzey] (yardımcı kas yarım sayılır)"""
import json, pathlib, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf8')
K = pathlib.Path(__file__).resolve().parents[2]
P = json.loads((K / 'app/src/main/assets/programlar.json').read_text(encoding='utf8')); L = {m['a']: m for m in json.loads((K / 'app/src/main/assets/hareketler.json').read_text(encoding='utf8'))}
yer = sys.argv[1] if len(sys.argv) > 1 else 'salon'; duzey = int(sys.argv[2]) if len(sys.argv) > 2 else 1
for t in P['tur']:
    if yer not in t['yer']: continue
    for n, g in t['gun'].items():
        c = Counter(); print(f"\n## {t['ad']}, {n} gün")
        for d in g:
            var = []
            for x in d['y']:
                x = x.split(':'); x[1] = int(x[1])
                y, v, r = x[:3]; Y = P['yuva'][y]; l = (Y.get(yer + '_yeni') if duzey == 0 else None); l = Y[yer] if l is None else l
                if len(x) > 3 and yer == 'salon': l = [x[3]]
                a = next((l[(v + i) % len(l)] for i in range(len(l)) if l[(v + i) % len(l)] not in [q for q, _ in var]), None)
                if a and len(var) < [6, 7, 8][duzey]: var.append((a, P['sema']['kas'][r]['set'][duzey] + (r == 'm' and duzey == 1 and int(n) <= P['ek'])))
            for a, s in var:
                c[L[a]['k']] += s
                for q in L[a]['y']: c[q] += s / 2
            print(f"- {d['ad']}: " + ', '.join(f'{a} {s}' for a, s in var))
        print('  haftalık set:', ', '.join(f'{k} {v:g}' for k, v in c.most_common()))
