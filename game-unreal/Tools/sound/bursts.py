"""bursts.py TAPE... : is their machine gun heard for as long as it fires (a gap in it tells him to run), is every near shell heard, and who speaks."""
import re, sys
for tape in sys.argv[1:]:
    E = [l.rstrip('\n').split('\t') for l in open(tape)]; E = [(float(p[0]), p[1], p[2], float(p[3])) for p in E]
    def b(c):
        o = []
        for t in c:
            if not o or t - o[-1][1] > .5: o.append([t, t])
            o[-1][1] = t
        return ' '.join(f'{x:.1f}-{y:.1f}' for x, y in o)
    print(tape.split('/')[-2], '\n   gun fires ', b([t for t, k, n, v in E if k == '?sfx' and n == 'gun']), '\n   is heard  ', b([t for t, k, n, v in E if k == 'sfx' and n.startswith('shot_far') and abs(v - .21) < .002])); s = [t for t, k, n, v in E if k == 'sfx' and re.match(r'boom\d', n)]; a = [t for t, k, n, v in E if k == '?sfx' and n == 'boom']
    print('   near shells', len(a), 'heard', len(s), '; seen and not heard at', [round(t, 1) for t in a if not any(abs(t - q) < .4 for q in s)], '; bolt', sorted({v for t, k, n, v in E if k == 'sfx' and n.startswith('bolt')}), '; lines spoken', sum(k == 'sfx' and n.startswith('V_') for t, k, n, v in E))
