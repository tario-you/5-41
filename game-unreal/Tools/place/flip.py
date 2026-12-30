# /// script
# dependencies = ["numpy","scipy"]
# ///
# flip.py IN.glb ... OUTDIR : the shapes as they are, every closed one with its skin to the outside (things.py wrote most of them inside out until 12-28, 8:35 AM). Nothing moves
import sys, os, json, struct; here = os.path.dirname(os.path.abspath(__file__)); L, D = sys.argv[1:-1], sys.argv[-1]; sys.argv = ['things.py', D, 'none']; exec(open(here + '/things.py').read().split("class Heap:")[0]); os.makedirs(D, exist_ok=True)
for f in L:
    b = bytearray(open(f, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(bytes(b[20:20 + n])); o = 28 + n; bv = j['bufferViews']; at = lambda k: (o + bv[k]['byteOffset'], bv[k]['byteLength']); g = lambda k, t: np.frombuffer(bytes(b[at(k)[0]:sum(at(k))]), t).copy(); p = g(0, '<f4').reshape(-1, 3); N = g(1, '<f4').reshape(-1, 3); ks = [a['indices'] for m in j['meshes'] for a in m['primitives']]; I = [g(j['accessors'][k]['bufferView'], '<u4').reshape(-1, 3) for k in ks]; i = np.concatenate(I); q = outward(p, i); t = (q != i).any(1); w = np.zeros(len(p), bool); w[i[t]] = True; N[w] *= -1
    b[at(1)[0]:sum(at(1))] = N.astype('<f4').tobytes(); c = 0
    for k, x in zip(ks, I): a = at(j['accessors'][k]['bufferView']); b[a[0]:sum(a)] = q[c:c + len(x)].astype('<u4').tobytes(); c += len(x)
    open(D + '/' + os.path.basename(f), 'wb').write(b); print(os.path.basename(f)[:-4], round(float(t.mean()) * 100), end='%  ')
print()
