import json, collections, sys
d = json.load(open('/tmp/541/541u/place/Set.json')); A = d['actors']
g = collections.defaultdict(lambda: [0, 0, 0, set(), [1e9, -1e9, 1e9, -1e9, 1e9, -1e9], 0])
for a in A:
    s = a['l'].split('_')[0]; e = g[(s, tuple(a['t']))]; e[0] += 1
    for p in a['parts']:
        e[1] += 1; e[2] += (p.get('tri') or 0) * p.get('n', 1); e[5] += bool(p.get('nan')); [e[3].add((m or '-').split('.')[-1]) for m in p.get('mats', [])]
        for i, j in enumerate((0, 1, 2)): e[4][2 * i] = min(e[4][2 * i], p['o'][j] - p['x'][j]); e[4][2 * i + 1] = max(e[4][2 * i + 1], p['o'][j] + p['x'][j])
for k, e in sorted(g.items(), key=lambda q: -q[1][2]): print(k, 'n', e[0], 'parts', e[1], 'tri', e[2], 'nanite', e[5], 'box m', [round(v / 100, 1) for v in e[4]] if e[1] else '', sorted(e[3])[:14])
for a in A:
    if '541' in a['t'] or a['c'] not in ('StaticMeshActor', 'Actor'): print(a['l'], a['c'], a['t'], a['p'], a['q'], {k: a[k] for k in ('light', 'fog', 'pp', 'sky') if k in a})
