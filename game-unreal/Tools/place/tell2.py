import json, collections
d = json.load(open('/tmp/541/541u/place/Set.json')); A = d['actors']; M = d['mats']
g = collections.defaultdict(list)
for a in A:
    for p in a['parts']:
        g[tuple((m or '-').split('.')[-1] for m in p['mats'])].append((a, p))
def tx(m):
    q = next((v for k, v in M.items() if k and k.split('.')[-1] == m), None) or {}; t = q.get('tex') or {}; v = q.get('vec') or {}
    b = next((str(x).split('.')[-1] for k, x in t.items() if x and ('olour' in k or 'aseColorTex' in k) and 'White' not in str(x) and 'Default' not in str(x)), ''); c = next((x for k, x in v.items() if 'BaseColorFactor' in k or k == 'Tint'), '')
    return b, [round(z, 2) for z in c[:3]] if c else ''
for k, L in sorted(g.items(), key=lambda q: -len(q[1])):
    b = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for a, p in L:
        for j in range(3): b[2 * j] = min(b[2 * j], (p['o'][j] - p['x'][j]) / 100); b[2 * j + 1] = max(b[2 * j + 1], (p['o'][j] + p['x'][j]) / 100)
    big = max(max(p['x']) for _, p in L) / 50
    print(len(L), 'tri', sum(p['tri'] for _, p in L), ' '.join(k), tx(k[0]), 'x %.1f..%.1f z %.1f..%.1f y %.1f..%.1f' % tuple(b), 'biggest %.1f m' % big, L[0][0]['l'], L[0][1]['m'].split('.')[-1])
