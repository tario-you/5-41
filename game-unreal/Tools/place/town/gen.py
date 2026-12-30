# gen.py : where every piece of the town stands, out of /tmp/541/541u/pack/town.json into Source/FiveFortyOne/FFTownAt.inl (x along the river, y from his bank to hers, z up, metres; turned in degrees)
import json,math,sys
J=json.load(open('/tmp/541/541u/pack/town.json')); o=['// written by Tools/place/town/gen.py out of the model: do not change by hand. x along the river, y from his bank to hers, z up, in metres; turned to the left, in degrees']
o.append('struct FTownPiece { const TCHAR* N; double X, Y, Z, Turn; }; static const FTownPiece TownPieces[] = {')
for n,m in J['put'].items():
    if n.startswith(('man_','hand_','street_lamp')): continue
    o.append('\t{TEXT("%s"), %.4f, %.4f, %.4f, %.3f},'%(n,m[0][3],m[1][3],m[2][3],math.degrees(math.atan2(m[1][0],m[0][0]))))
o.append('};'); o.append('struct FTownMan { int32 Board; TCHAR C; double X, Y, Z, Turn, Size; }; static const FTownMan TownMen[] = { // board: 0 his, 1 hers, 2 the cellar\'s')
for b,c,p,a,s in J['men']: o.append("\t{%d, TEXT('%s'), %.4f, %.4f, %.4f, %.2f, %.3f},"%(dict(his=0,her=1,cellar=2)[b],c,*p,math.degrees(a),s))
o.append('};'); open(sys.argv[1],'w').write('\n'.join(o)+'\n'); print(len(J['put']),'pieces',len(J['men']),'men')
