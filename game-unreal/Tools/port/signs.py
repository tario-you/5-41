# signs.py IN.ttf OUT.ttf : adds to the small face behind the two real ones the signs neither of them has: the censor's black bar, arrows, a tick, a cross
import struct, sys
d = open(sys.argv[1], 'rb').read(); n = struct.unpack('>H', d[4:6])[0]; T = {}
for i in range(n): t, c, o, l = struct.unpack('>4sIII', d[12 + i * 16:28 + i * 16]); T[t.decode()] = d[o:o + l]
off = struct.unpack(f'>{len(T["loca"]) // 2}H', T['loca']); G = [T['glyf'][off[i] * 2:off[i + 1] * 2] for i in range(3)]; H = [struct.unpack('>Hh', T['hmtx'][i * 4:i * 4 + 4]) for i in range(3)]; C = {0x20: 1, 0xa0: 1, 0x20a5: 2}
def glyph(cs):   # straight edges only; outer edges run clockwise
    P = [p for c in cs for p in c]; xs, ys = [p[0] for p in P], [p[1] for p in P]; b = struct.pack('>hhhhh', len(cs), min(xs), min(ys), max(xs), max(ys)); e = -1
    for c in cs: e += len(c); b += struct.pack('>H', e)
    b += struct.pack('>H', 0) + bytes([1] * len(P)); q = [0, 0]
    for a in (0, 1):
        v = 0
        for p in P: b += struct.pack('>h', p[a] - v); v = p[a]
    return b + b'\0' * (-len(b) % 4), min(xs)
def add(code, adv, cs): b, l = glyph(cs); C[code] = len(G); G.append(b); H.append((adv, l))
box = lambda x0, y0, x1, y1: [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
add(0x2588, 154, [box(-1, -34, 155, 176)]); add(0x25a0, 154, [box(14, 10, 140, 136)])
R = [(12, 72), (12, 92), (150, 92), (104, 138), (118, 152), (188, 82), (118, 12), (104, 26), (150, 72)]; add(0x2192, 200, [R]); add(0x2190, 200, [[(200 - x, y) for x, y in R][::-1]])
U = [(72, 4), (92, 4), (92, 142), (138, 96), (152, 110), (82, 180), (12, 110), (26, 96), (72, 142)][::-1]; add(0x2191, 164, [U]); add(0x2193, 164, [[(x, 184 - y) for x, y in U][::-1]])
add(0x2713, 180, [[(14, 78), (30, 94), (68, 54), (150, 154), (168, 140), (70, 20)]]); add(0x2717, 170, [[(16, 28), (70, 84), (16, 140), (32, 156), (85, 100), (138, 156), (154, 140), (100, 84), (154, 28), (138, 12), (85, 68), (32, 12)]])
g = b''.join(G); o = [0]
for b in G: o.append(o[-1] + len(b))
T['glyf'] = g; T['loca'] = struct.pack(f'>{len(o)}H', *[v // 2 for v in o]); T['hmtx'] = b''.join(struct.pack('>Hh', *h) for h in H); N = len(G)
T['maxp'] = T['maxp'][:4] + struct.pack('>HHH', N, max(16, struct.unpack('>H', T['maxp'][6:8])[0]), max(4, struct.unpack('>H', T['maxp'][8:10])[0])) + T['maxp'][10:]; T['hhea'] = T['hhea'][:34] + struct.pack('>H', N)
K = sorted(C); segs = [(k, k, (C[k] - k) & 65535) for k in K] + [(0xffff, 0xffff, 1)]; sc = len(segs); e = 1; s_ = 0
while e * 2 <= sc: e *= 2; s_ += 1
sub = struct.pack('>HHHHHHH', 4, 16 + 8 * sc, 0, sc * 2, e * 2, s_, sc * 2 - e * 2) + struct.pack(f'>{sc}H', *[s[1] for s in segs]) + b'\0\0' + struct.pack(f'>{sc}H', *[s[0] for s in segs]) + struct.pack(f'>{sc}H', *[s[2] for s in segs]) + b'\0\0' * sc; T['cmap'] = struct.pack('>HHHHI', 0, 1, 3, 1, 12) + sub
for k in ('GDEF', 'GPOS', 'GSUB', 'vhea', 'vmtx', 'fpgm', 'prep', 'cvt ', 'gasp'): T.pop(k, None)   # none of it is needed, and some of it counts the letters
T['head'] = T['head'][:8] + b'\0\0\0\0' + T['head'][12:]; tags = sorted(T); q = 1; lg = 0
while q * 2 <= len(tags): q *= 2; lg += 1
sm = lambda b: sum(struct.unpack(f'>{(len(b) + 3) // 4}I', b + b'\0' * (-len(b) % 4))) & 0xffffffff
out = struct.pack('>IHHHH', 0x10000, len(tags), q * 16, lg, len(tags) * 16 - q * 16); at = 12 + 16 * len(tags); body = b''; ho = 0
for t in tags:
    b = T[t]; out += struct.pack('>4sIII', t.encode(), sm(b), at + len(body), len(b)); ho = at + len(body) if t == 'head' else ho; body += b + b'\0' * (-len(b) % 4)
f = bytearray(out + body); f[ho + 8:ho + 12] = struct.pack('>I', (0xB1B0AFBA - sm(bytes(f))) & 0xffffffff); open(sys.argv[2], 'wb').write(f); print(len(f), 'bytes', N, 'signs', [hex(k) for k in K])
