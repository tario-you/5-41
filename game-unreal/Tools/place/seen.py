# seen.py FIELD.npz OUT.bin : the field as it is seen, for whoever walks, falls or lies on it (game: FFLand::Seen, Content/Data/ground.bin)
# field.py starts from FFLand's own sums, but tears lips, ribs and thrown earth into every shell hole (pit): up to 80 cm beside the sums, and 14 of 100 places within 8 m of the way stood more than 10 cm higher than the game knew. Boots, bodies and rifles went under there (12-28, 8:40 PM). Run it whenever a new field goes into the project, with the field.npz that field.py wrote beside it.
# In: X, Z (metres), H (what is seen; over water that is the water), V (how much water). Out: x0 z0 dx dz (4 floats), nx nz (2 ints), then nx*nz shorts, row by row: millimetres, the last bit set where water stands over it. Under water: the lower of what is seen and what the game had
import sys, os, struct, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
sys.argv, args = [sys.argv[0]], sys.argv[1:]; HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(args[0]); X, Z, H, V = d['X'], d['Z'], d['H'].astype(float), d['V'].astype(float); DX = DZ = .14; WIDE = 44.8
x = np.arange(-WIDE, WIDE + DX / 2, DX); z = np.arange(Z[0], Z[-1] + DZ / 2, DZ)
at = lambda A: map_coordinates(A, np.meshgrid(np.interp(z, Z, np.arange(len(Z))), np.interp(x, X, np.arange(len(X))), indexing='ij'), order=1, mode='nearest'); h, v = at(H), at(V)
import subprocess, tempfile   # the game's own sums at the same places, out of FFLand.h itself
gen = args[2]; t = tempfile.mkdtemp(dir='/private/tmp'); f = open(t + '/in', 'wb'); f.write(struct.pack('<2i', len(x), len(z)) + x.astype('<f8').tobytes() + z.astype('<f8').tobytes()); f.close(); subprocess.run([gen, t + '/in', t + '/out'], check=True); own = np.fromfile(t + '/out', '<f4').reshape(len(z), 2, len(x))[:, 0]
wet = v > .5; h = np.where(wet, np.minimum(h, own), h); s = gaussian_filter(h, .6)   # a boot is no needle: 8 cm round about
mm = np.clip(np.round(s * 1000), -32760, 32760).astype(np.int32); mm = (mm & ~1) | wet; open(args[1], 'wb').write(struct.pack('<4f2i', x[0], z[0], DX, DZ, len(x), len(z)) + mm.astype('<i2').tobytes())
e = (s - own)[:, np.abs(x) < 8] * 100; print(f'{len(x)} by {len(z)}, {os.path.getsize(args[1]) // 1024} KB, water over {100 * wet.mean():.1f} of 100; beside the old sums within 8 m of the way: over 10 cm in {100 * (np.abs(e) > 10).mean():.0f} of 100, most {e.min():.0f} to {e.max():.0f} cm')
