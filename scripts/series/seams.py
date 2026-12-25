#!/usr/bin/env python3
"""How neighbouring sheets of a series meet on the ground, for any series with a lattice.

  python3 scripts/series/seams.py <annotations-dir> <lattice.json> [--json out.json]

<annotations-dir>: one `<map-uuid>.json` Allmaps annotation per sheet (control points + mask).
lattice.json: {"<map-uuid>": {"name": "viet-tri", "col": 0, "row": 0}, ...}; col grows east, row south.
Each sheet's mask corners go to the ground through that sheet's own order-1 fit (as Allmaps does).
Gap > 0: bare ground between the two printed edges; < 0: the sheets overlap. Metres, at both ends
of each seam, plus the slide along it. It measures how sheets meet, not where they are: two
sheets can meet well and both be wrong. Generalised from work/tonkin-1950/seams.py.
"""
import json, math, re, sys
import numpy as np

R = 6378137
def merc(lon, lat): return np.array([R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))])

def corners(pts):
    return dict(TL=min(pts, key=lambda p: p[0] + p[1]), BR=max(pts, key=lambda p: p[0] + p[1]),
                TR=max(pts, key=lambda p: p[0] - p[1]), BL=min(pts, key=lambda p: p[0] - p[1]))

def sheet_ground(ann, k):
    a = ann['items'][0] if ann.get('type') == 'AnnotationPage' else ann
    f = a['body']['features']
    px = np.array([x['properties']['resourceCoords'] for x in f], float)
    mc = np.array([merc(*x['geometry']['coordinates']) for x in f])
    A = np.c_[px, np.ones(len(px))]
    M, *_ = np.linalg.lstsq(A, mc, rcond=None)
    mask = [[float(v) for v in p.split(',')] for p in re.search(r'points="([^"]+)"', a['target']['selector']['value']).group(1).split()]
    g = {c: np.r_[p, 1] @ M / k for c, p in corners(mask).items()}
    g['res'] = float(np.hypot(*(A @ M - mc).T).max() / k)
    return g

def seams(adir, lattice):
    docs = {m: json.load(open(f'{adir}/{m}.json')) for m in lattice}
    # One scale for the whole series: dividing absolute mercator coordinates by a per-sheet
    # factor would shift neighbours apart by kilometres.
    lats = [x['geometry']['coordinates'][1] for d in docs.values()
            for x in (d['items'][0] if d.get('type') == 'AnnotationPage' else d)['body']['features']]
    k = 1 / math.cos(math.radians(np.mean(lats)))  # mercator -> metres
    G = {m: sheet_ground(d, k) for m, d in docs.items()}
    at = {(v['col'], v['row']): m for m, v in lattice.items()}
    out = []
    def one(a, ea, b, eb, normal, kind):
        d = [G[b][eb[i]] - G[a][ea[i]] for i in range(2)]
        s = [float(np.dot(x, normal)) for x in d]
        t = [float(np.dot(x, [normal[1], -normal[0]])) for x in d]
        out.append(dict(a=lattice[a]['name'], b=lattice[b]['name'], kind=kind, gap=s, slide=t))
    for (c, r), m in at.items():
        if (c + 1, r) in at: one(m, ('TR', 'BR'), at[(c + 1, r)], ('TL', 'BL'), [1, 0], '|')
        if (c, r + 1) in at: one(m, ('BL', 'BR'), at[(c, r + 1)], ('TL', 'TR'), [0, -1], '/')
    return {lattice[m]['name']: G[m]['res'] for m in G}, out

if __name__ == '__main__':
    adir, lat = sys.argv[1], json.load(open(sys.argv[2]))
    res, out = seams(adir, lat)
    print('control-point fit, worst residual (m):', {k: round(v) for k, v in res.items()})
    for o in out:
        print(f"{o['a']+' '+o['kind']+' '+o['b']:28s} gap at ends {o['gap'][0]:+6.0f} {o['gap'][1]:+6.0f} m   slide along the seam {o['slide'][0]:+5.0f} {o['slide'][1]:+5.0f} m")
    if '--json' in sys.argv:
        json.dump(dict(residual=res, seams=out), open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
