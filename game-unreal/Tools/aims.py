# aims.py [body ...] : MM_Aim, the stance the crowd aims in, with the left hand on the wood.
# grips.py laid that hand under a rifle that sits half a centimetre over the line between his hands. In the aim FFHerd lifts the rifle to 2.2 (up at his cheek), and both hands stayed where they were: from a metre away he held a fist under a rifle that floated on it (main's play of 12-28, 7:07 PM, pictures 31 to 33). The single figures get their hand from FFFigure::Stretch and were right all along; this puts the crowd's in the same place.
# Not into MF_Rifle_Idle_ADS itself: the game reads off that one where the rifle is, from hand to hand, and a higher hand would lift the barrel by five degrees. So a copy, and the rifle stays exactly where it was. After moves.py, grips.py and stand.py. Again and again gives the same.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grips.py')).read().split('\nfor n in names:')[0])   # its names, its sums, its rifle
HIGH, SPOT, FN, NN, CURL = 2.2, (15., -.6, 3.9), (.62, .77, .10), (0, .12, 1), .8   # as FFHerd (Sights) and FFFigure (At_, F_, N_) have them
for n in names:
    d = f'{P}/{n}/Moves'; sk = next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None)
    if not sk or not E.does_asset_exist(f'{d}/{ADS}'): log('aims', n, 'has no body or never learned to aim'); continue
    m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = {''.join(c for c in str(b) if c.isalnum()).lower().replace('bip01', '', 1): str(b) for b in m.get_all_bone_names()}; ref = lambda b: tr(m.get_bone_transform(B[b], True)); up = lambda b: str(m.get_parent_name(B[b]))
    (RU, _), (RF, QF0), (RH, QH0) = ref('lupperarm'), ref('lforearm'), ref('lhand'); K = [ref(f'lfinger{i}')[0] for i in (1, 2, 3, 4)]; mid = mulf(add(add(K[0], K[1]), add(K[2], K[3])), .25); palm = size(sub(mid, RH)); F0 = nrm(sub(mid, RH)); N0 = nrm(cross(F0, sub(K[3], K[0]))); A0 = cross(F0, N0); la, lb = size(sub(RF, RU)), size(sub(RH, RF)); shut = {}
    for f in range(5):
        for j, t in enumerate(('', '1', '2')):
            b = f'lfinger{f}{t}'; pq = tr(m.get_bone_transform(up(b), True))[1]; lp, lq = tr(m.get_bone_transform(B[b], False)); q = ax(CURL * BEND[j], A0) if f else ax(CURL * .55, A0) if j else ax(CURL * .75, mulf(F0, -1)); shut[b] = (lp, qn(qm(qm(qm(qi(pq), q), pq), lq)))
    src = E.load_asset(f'{d}/{ADS}'); kp, kq = held(eight(src), B, HIGH)
    if E.does_asset_exist(f'{d}/MM_Aim'): E.delete_asset(f'{d}/MM_Aim')
    q = E.duplicate_asset(f'{d}/{ADS}', f'{d}/MM_Aim'); N = unreal.AnimationLibrary.get_num_keys(src); L = src.get_play_length(); T = {b: [] for b in ('lupperarm', 'lforearm', 'lhand')}; short = gave = bent = rose = 0
    for i in range(N):
        p = X.get_anim_pose_at_time(src, min(L * i / max(1, N - 1), L - 1e-4), O); hp, hq = tr(X.get_bone_pose(p, B['rhand'], WO)); gp, gq = add(hp, qr(hq, kp)), qn(qm(hq, kq)); C, cq = tr(X.get_bone_pose(p, up('lupperarm'), WO)); (S, uq), (F, fq), (H, wq) = (tr(X.get_bone_pose(p, B[b], WO)) for b in ('lupperarm', 'lforearm', 'lhand'))
        D = turn(frame(F0, N0), frame(qr(gq, FN), qr(gq, NN))); W = sub(add(gp, qr(gq, SPOT)), qr(D, add(mulf(F0, palm * .72), mulf(N0, 2.2)))); rose = max(rose, size(sub(W, H))); v = sub(W, S); give = min(max(size(v) - (la + lb) * .84, 0), 7.); S2 = add(S, mulf(nrm(v), give)); gave = max(gave, give)
        v = sub(W, S2); l = size(v); most = (la + lb) * .985; short = max(short, l - most); l = min(max(l, abs(la - lb) + .5), most); v = nrm(v); W = add(S2, mulf(v, l)); pole = add(sub(F, mulf(add(S, H), .5)), (0, 0, -4)); pole = nrm(sub(pole, mulf(v, dot(pole, v)))); co = min(max((la * la + l * l - lb * lb) / (2 * la * l), -1), 1); el = add(add(S2, mulf(v, la * co)), mulf(pole, la * math.sqrt(1 - co * co)))
        a1 = arc(nrm(sub(F, S)), nrm(sub(el, S2))); nu = qn(qm(a1, uq)); dn = nrm(sub(W, el)); nf = qn(qm(arc(nrm(qr(a1, sub(H, F))), dn), qm(a1, fq))); nh = qn(qm(D, QH0)); easy = qm(qm(nf, qi(QF0)), QH0); e = qm(nh, qi(easy)); e = e if e[3] >= 0 else tuple(-c for c in e); tw = 2 * math.atan2(dot(e[:3], dn), e[3]); tw = (tw + math.pi) % (2 * math.pi) - math.pi; bent = max(bent, abs(tw)); nf = qn(qm(ax(tw * .6, dn), nf))
        T['lupperarm'].append((qr(qi(cq), sub(S2, C)), qm(qi(cq), nu))); T['lforearm'].append((qr(qi(nu), sub(el, S2)), qm(qi(nu), nf))); T['lhand'].append((qr(qi(nf), sub(W, el)), qm(qi(nf), nh)))
    c = q.controller; c.open_bracket('aim', False); one = [unreal.Vector(1, 1, 1)] * N; ok = True
    for b, ks in list(T.items()) + [(b, [k] * N) for b, k in shut.items()]:
        out = []; last = None
        for a, r in ks: r = tuple(-v for v in r) if last and sum(u * v for u, v in zip(r, last)) < 0 else r; last = r; out.append((unreal.Vector(*a), unreal.Quat(*r)))
        c.add_bone_curve(B[b], False); ok = c.set_bone_track_keys(B[b], [a for a, _ in out], [r for _, r in out], one, False) and ok
    c.close_bracket(False); E.save_asset(f'{d}/MM_Aim', False)
    p = X.get_anim_pose_at_time(q, L * .4, O); hp, hq = tr(X.get_bone_pose(p, B['rhand'], WO)); gp, gq = add(hp, qr(hq, kp)), qn(qm(hq, kq)); k = qr(qi(gq), sub(tr(X.get_bone_pose(p, B['lfinger1'], WO))[0], gp)); p0 = X.get_anim_pose_at_time(src, L * .4, O); k0 = qr(qi(gq), sub(tr(X.get_bone_pose(p0, B['lfinger1'], WO))[0], gp))
    log('aims', n, f'{N} keys', '' if ok else 'NOT ALL SET', 'first knuckle on the rifle was', tuple(round(c, 1) for c in k0), 'is', tuple(round(c, 1) for c in k), f'| the hand went {rose:.1f} cm, the shoulder gave {gave:.1f}, the arm short by {max(0, short):.1f}, the wrist turned {math.degrees(bent):.0f}')
log('the aims are done')
