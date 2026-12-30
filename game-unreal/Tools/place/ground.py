# ground.py [tex] [mat] [mesh] [on] : the baked mud and the ground's pieces into the private copy, their surface, and the old ground out of the map
import unreal, sys, os, glob, json
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; W = '/tmp/541/541u/place/'; LK = '/Game/Look/Set/'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); do = sys.argv[1:] or ['tex', 'mat', 'mesh', 'on']; F1, F2, F3 = (getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % i) for i in (1, 2, 3))
def put(o, **kw):
    for n, v in kw.items():
        try: o.set_editor_property(n, v)
        except Exception as e: log('NO', type(o).__name__, n, str(e).splitlines()[0][:140])
def bring(files, dst, **kw):
    ts = []
    for f in files: t = unreal.AssetImportTask(); put(t, filename=f, destination_path=dst, destination_name=os.path.basename(f).rsplit('.', 1)[0], automated=True, save=False, replace_existing=True); ts.append(t)
    T.import_asset_tasks(ts); return [E.load_asset(dst + '/' + os.path.basename(f).rsplit('.', 1)[0]) for f in files]
class Net:
    def __init__(s, m): s.m = m; s.y = 0; MEL.delete_all_material_expressions(m)
    def a(s, cls, **kw): s.y += 130; e = MEL.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + cls), -500 - s.y % 1100, s.y); put(e, **kw); return e
    def l(s, f, t, i='', o=''): assert MEL.connect_material_expressions(f, o, t, i), (type(f).__name__, o, type(t).__name__, i, MEL.get_material_expression_input_names(t))
    def tex(s, n, kind, t, uv=None): e = s.a('TextureSampleParameter2D', parameter_name=n, sampler_type=kind, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); e.set_editor_property('texture', t); uv and s.l(uv, e, 'UVs'); return e
    def num(s, n, v): return s.a('ScalarParameter', parameter_name=n, default_value=v)
    def col(s, n, v): return s.a('VectorParameter', parameter_name=n, default_value=unreal.LinearColor(*v, 1))
    def end(s, e, prop, o=''): assert MEL.connect_material_property(e, o, prop), prop
    def hlsl(s, code, ins, kind=F3):
        e = s.a('Custom', code=code, output_type=kind); q = []
        for n in ins: c = unreal.CustomInput(); c.set_editor_property('input_name', n); q.append(c)
        put(e, inputs=q)
        for n, (x, o) in ins.items(): s.l(x, e, n, o)
        return e
def make(path, cls, fac): return E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], cls, fac)
if 'tex' in do:
    c, n, p = bring([W + f'mud/mud_{k}.png' for k in 'cnp'], LK[:-1]); put(c, srgb=True, compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT); put(n, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP, flip_green_channel=False); put(p, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_BC7); [E.save_asset(t.get_path_name(), False) for t in (c, n, p)]; log('mud in', c.blueprint_get_size_x())
if 'mat' in do:
    # one surface for all the ground: the baked mud by where it lies, a second look at it from further off so it never repeats, and water where the shape says there is water
    m = make(LK + 'M_SetGround', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); c, nn, p = (E.load_asset(LK + 'mud_' + k) for k in 'cnp'); w = n.a('WorldPosition'); v = n.a('VertexColor'); vn = n.a('VertexNormalWS'); uv = n.hlsl('return P.xy/800.;', {'P': (w, '')}, F2); far = n.hlsl('float2 q=(P.xy+P.z*float2(.71,.37))/800.; return float2(q.x*.829-q.y*.559,q.x*.559+q.y*.829)*.231+.37;', {'P': (w, '')}, F2)   # (leaning with the height: straight from above it ran down every slope in streaks)
    A, B, Q, Qf = n.tex('Mud', S.SAMPLERTYPE_COLOR, c, uv), n.tex('Slopes', S.SAMPLERTYPE_NORMAL, nn, uv), n.tex('Parts', S.SAMPLERTYPE_LINEAR_COLOR, p, uv), None
    # On a slope the picture laid on from above is pulled out into bark. So where it is steeper than about 40 degrees the same mud is looked up from the side it faces, along x or along y or, on a corner, both; none of that is read on flat ground.
    # And where a puddle of the picture lies on a slope, another piece of the same mud lies instead
    def whole(name, kind, t): e = n.a('TextureObjectParameter', parameter_name=name, sampler_type=kind); e.set_editor_property('texture', t); return e
    g = n.hlsl('return P/800.;', {'P': (w, '')}); dx, dy = n.a('DDX'), n.a('DDY'); [n.l(g, d, str(MEL.get_material_expression_input_names(d)[0])) for d in (dx, dy)]
    # Calm: one clear shape after another, not grain. The fine picture is there where he stands (under three metres) and gone at five; past that only its large, soft forms are left. (12-28, 4:05 PM: "nothing makes sense graphics wise": drawn 994 to 1326 wide, the old mud was hard specks from edge to edge)
    SIDE = """float cal=.55+.19*smoothstep(150.,450.,PD)+.20*smoothstep(1500.,5000.,PD); float caln=.52+.18*smoothstep(150.,450.,PD)+.22*smoothstep(1500.,5000.,PD); float3 c=C; float3 t=B; float k=View.MaterialTextureDerivativeMultiply; float fl=smoothstep(.975,.996,N.z); float s=smoothstep(.84,.67,N.z); float hg=saturate(Q.b*1.6)*(1.-fl)*(1.-V.r); float2x2 R=float2x2(.747,1.149,-1.149,.747); float a_=QA; float g_=Q.g; Ns=N; PROBE
[branch] if(cal<.995 && hg>.01 && s<.995){ float2 u=mul(R,P.xy)+.61, gx=mul(R,DX.xy)*k, gy=mul(R,DY.xy)*k; c=lerp(c,Texture2DSampleGrad(Tc,TcSampler,u,gx,gy).rgb,hg); float3 r=UnpackNormalMap(Texture2DSampleGrad(Tn,TnSampler,u,gx,gy)).xyz; t=lerp(t,float3(r.xy*.96,r.z),hg); }
[branch] if(cal<.995 && s>.002){ float2 q=N.xy*N.xy; q*=q; q/=max(q.x+q.y,1e-5); float3 cs=0.,ns=0.; float2 ps=0.; float hs=0.,all=0.;
 [unroll] for(int i=0;i<2;i++){ float f=saturate(((i==0?q.x:q.y)-.06)/.88); [branch] if(f>.001){ float2 u=(i==0?P.yz:P.xz)+float2(.19,.43)*(i+1), gx=(i==0?DX.yz:DX.xz)*k, gy=(i==0?DY.yz:DY.xz)*k; float4 z=Texture2DSampleGrad(Tp,TpSampler,u,gx,gy); float3 e=Texture2DSampleGrad(Tc,TcSampler,u,gx,gy).rgb; float3 r=UnpackNormalMap(Texture2DSampleGrad(Tn,TnSampler,u,gx,gy)).xyz; float h=saturate(z.b*1.6)*(1.-V.r);
  [branch] if(h>.01){ float2 u2=mul(R,u)+.27, hx=mul(R,gx), hy=mul(R,gy); e=lerp(e,Texture2DSampleGrad(Tc,TcSampler,u2,hx,hy).rgb,h); r=lerp(r,UnpackNormalMap(Texture2DSampleGrad(Tn,TnSampler,u2,hx,hy)).xyz,h); }
  cs+=f*e; ps+=f*z.ga; hs+=f*h; all+=f; ns+=f*(N*r.z+(i==0?float3(0.,1.,0.):float3(1.,0.,0.))*r.x*1.15+float3(0.,0.,1.)*r.y*1.15); } }
 cs/=all; ps/=all; hs/=all; c=lerp(c,cs,s); g_=lerp(g_,ps.x,s); a_=lerp(a_,ps.y,s); hg=lerp(hg,hs,s); Ns=normalize(ns); }
[branch] if(cal>.002){ float L=lerp(6.,8.5,saturate((PD-1200.)/5000.)); float3 cc=Texture2DSampleLevel(Tc,TcSampler,P.xy,L).rgb; float4 pp=Texture2DSampleLevel(Tp,TpSampler,P.xy,L); c=lerp(c,cc,cal); t=lerp(t,float3(0.,0.,1.),caln); Ns=normalize(lerp(Ns,N,caln)); g_=lerp(g_,.88,cal); a_=lerp(a_,pp.a,cal); hg*=1.-cal; }
T=t; Pa=float4(g_,a_,hg,s); return c;"""
    # 'probe': for measuring only. r.GeneralPurposeTweak 2 gives the way it was until 12-28, so both can take turns in one run
    SIDE = SIDE.replace('PROBE', '[branch] if(View.GeneralPurposeTweak>1.5){ float2 u=mul(R,P.xy)+.61, gx=mul(R,DX.xy)*k, gy=mul(R,DY.xy)*k; float3 r=UnpackNormalMap(Texture2DSampleGrad(Tn,TnSampler,u,gx,gy)).xyz; T=lerp(t,float3(r.xy*.96,r.z),hg); Pa=float4(g_,a_,hg,0.); return lerp(c,Texture2DSampleGrad(Tc,TcSampler,u,gx,gy).rgb,hg); }' if 'probe' in do else '')
    side = n.a('Custom', code=SIDE, output_type=F3); outs = []
    for nm, ty in (('T', F3), ('Pa', unreal.CustomMaterialOutputType.CMOT_FLOAT4), ('Ns', F3)): o_ = unreal.CustomOutput(); o_.set_editor_property('output_name', nm); o_.set_editor_property('output_type', ty); outs.append(o_)
    pd = n.a('PixelDepth'); ins = {'PD': (pd, ''), 'P': (g, ''), 'DX': (dx, ''), 'DY': (dy, ''), 'N': (vn, ''), 'V': (v, ''), 'C': (A, 'RGB'), 'B': (B, 'RGB'), 'Q': (Q, 'RGB'), 'QA': (Q, 'A'), 'Tc': (whole('MudWhole', S.SAMPLERTYPE_COLOR, c), ''), 'Tn': (whole('SlopesWhole', S.SAMPLERTYPE_NORMAL, nn), ''), 'Tp': (whole('PartsWhole', S.SAMPLERTYPE_LINEAR_COLOR, p), '')}; q_ = []
    for nm in ins: c_ = unreal.CustomInput(); c_.set_editor_property('input_name', nm); q_.append(c_)
    put(side, inputs=q_, additional_outputs=outs); [n.l(x, side, nm, o) for nm, (x, o) in ins.items()]
    Qf = n.hlsl('return Texture2DSampleLevel(Tp,TpSampler,F,4.5).rgb;', {'F': (far, ''), 'Tp': (whole('PartsWhole', S.SAMPLERTYPE_LINEAR_COLOR, p), '')})
    com = {'PD': (pd, ''), 'W': (w, ''), 'V': (v, ''), 'VA': (v, 'A'), 'N': (vn, ''), 'Q': (Q, 'RGB'), 'Pa': (side, 'Pa'), 'Qf': (Qf, '')}
    # way: where everybody has walked (the pale corner of the field's shape; between the tents a hint of it). back: the ground behind their wall, pale, so that the wall stands before it as a dark line. Water only where the shape has it: the little bright puddles of the picture lay about like litter
    PRE = 'float cal=smoothstep(170.,500.,PD); float water=saturate(V.r); float hang=Pa.z; float fld=W.y<0. && W.y>-9790.?1.:0.; float2 bg=W.xy/float2(34.,62.); float2 bi=floor(bg); float2 bh=frac(sin(float2(dot(bi,float2(12.99,78.23)),dot(bi,float2(39.35,11.14))))*4375.5); float2 bd=(frac(bg)-.5-(bh-.5)*.35)*float2(34.,62.); float ba=(bh.x-.5)*.7; bd=float2(bd.x*cos(ba)-bd.y*sin(ba),bd.x*sin(ba)+bd.y*cos(ba)); float boot=fld*step(.30,bh.y)*(1.-smoothstep(.72,1.08,length(bd/float2(5.5,14.5))))*(1.-smoothstep(600.,1300.,PD)); float way=fld>.5?smoothstep(.42,.60,VA+(Qf.r-.40)*.9+(.50-Pa.y)*.9+boot*.30)*smoothstep(.02,.20,VA)*lerp(.55,1.,smoothstep(.86,.97,N.z)):W.y>320.?VA*.35:0.; float back=smoothstep(-10000.,-10420.,W.y+(Qf.r-.45)*700.); float2 bw=max(abs(W.xy-float2(0.,-12250.))-float2(1300.,1050.),0.); float near=back*(1.-smoothstep(60.,950.,length(bw)+(Qf.g-.7)*300.)); float wet=saturate(Pa.y*.75+V.b*.65-.10+(Qf.r-.40)*2.0)*(1.-.75*hang)*(1.-lerp(.85,.45,fld)*way); wet=saturate(wet+near*.25); float burnt=saturate(V.g*1.15+(Qf.g-.75)*.5*V.g);'
    n.end(n.hlsl(PRE + 'float mac=lerp(.68,1.32,saturate((Qf.r-.40)*2.6+.5)); float3 c=C*Tint*mac; float g=dot(c,float3(.3,.59,.11)); c=lerp(c,g*float3(.97,1.0,1.04),.35); c=lerp(c,g*float3(.26,.27,.29),burnt*.85); c*=lerp(1.05,.58,wet)*Dark; float3 tr=Trod*lerp(1.,dot(C,float3(.3,.59,.11))/.0625,.35)*lerp(.92,1.08,saturate(Qf.r*2.-.3)); c=lerp(c,tr,way*.9*(1.-fld)); c*=lerp(1.,WayK,way*fld)*(1.-.28*boot*saturate(VA*3.)); float bd_=saturate(.30+(Qf.g-.70)*2.2+near*.35); c*=lerp(float3(1.,1.,1.),YardK*lerp(1.,.55,smoothstep(1300.,1900.,abs(W.x-300.)))*lerp(float3(1.,1.,1.),float3(1.24,.95,.82),bd_*.75),back); return lerp(c,Deep,water);', dict(com, C=(side, 'return'), Tint=(n.col('Tint', (.94, .98, 1.05)), ''), Dark=(n.num('Dark', .40), ''), Trod=(n.col('Trod', (.235, .215, .185)), ''), WayK=(n.num('WayK', 1.62), ''), YardK=(n.num('YardK', 3.1), ''), Deep=(n.col('Deep', (.024, .026, .028)), ''))), P.MP_BASE_COLOR)
    n.end(n.hlsl(PRE + 'float r=lerp(.88,lerp(.60,.70,cal),wet); r=lerp(r,.92,burnt*(1.-wet)*.7); r=lerp(r,.90,way); r+=(1.-Pa.x)*.12; return lerp(saturate(r),.22,water);', dict(com), F1), P.MP_ROUGHNESS); n.end(n.hlsl(PRE + 'return lerp(lerp(.20,.26,wet)*Pa.x*(1.-.55*cal),.008,water);', dict(com), F1), P.MP_SPECULAR); n.end(n.hlsl(PRE + 'return lerp(Pa.x,1.,water);', dict(com), F1), P.MP_AMBIENT_OCCLUSION)
    rip = n.hlsl(PRE + 'return normalize(float3(M.xy*lerp(1.15,1.,wet),M.z));', dict(com, M=(side, 'T'))); put(m, tangent_space_normal=False)
    wn = n.a('Transform', transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); n.l(rip, wn)   # water faces straight up whatever the shape under it does: half of it was tilted, and mirrored that
    rip = n.hlsl(PRE + 'float2 a=P.xy*.021; float s=T; float2 r=float2(sin(a.x*3.1+a.y*1.7+s*1.3)+sin(a.x*7.3-a.y*4.1-s*2.1)*.5,cos(a.y*2.9-a.x*1.3+s*1.1)+cos(a.y*6.7+a.x*5.3+s*1.9)*.5)*.0011; return normalize(lerp(lerp(K,Ns,Pa.w),float3(r,1.),smoothstep(.35,.8,water)));', dict(com, K=(wn, ''), Ns=(side, 'Ns'), P=(w, ''), T=(n.a('Time'), ''))); n.end(rip, P.MP_NORMAL)
    MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE)
    try: MEL.recompile_material(m)
    except Exception as e: log('recompile', str(e)[:200])
    E.save_asset(m.get_path_name(), False); log('surface', m.get_name(), MEL.get_num_material_expressions(m))
if 'mesh' in do:
    pat = next((a[5:] for a in do if a.startswith('only=')), '*'); fs = sorted(glob.glob(W + next((a[5:] for a in do if a.startswith('from=')), 'mesh') + f'/{pat}.glb')); m = E.load_asset(LK + 'M_SetGround')
    for f in fs:
        k = os.path.basename(f)[:-4]
        if 'new' in do and E.list_assets(LK + 'Ground/' + k, True): continue
        t = unreal.AssetImportTask(); put(t, filename=f, destination_path=LK + 'Ground/' + k, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); got = [q for q in E.list_assets(LK + 'Ground/' + k, True) if isinstance(E.load_asset(q), unreal.StaticMesh)]
        for q in got:
            s = E.load_asset(q); N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.02); s.set_editor_property('nanite_settings', N); s.set_material(0, m); E.save_asset(q, False); log(k, q, s.get_num_triangles(0), 'box', [round(v) for v in (s.get_bounding_box().min.x, s.get_bounding_box().min.y, s.get_bounding_box().min.z, s.get_bounding_box().max.x, s.get_bounding_box().max.y, s.get_bounding_box().max.z)])
if 'on' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); gone = 0
    for a in actors.get_all_level_actors():
        n = [str(m.get_name()) for c in a.get_components_by_class(unreal.StaticMeshComponent) for m in c.get_materials() if m]
        if a.actor_has_tag('ground') or (a.get_actor_label().startswith('std') and any(x in ('set_0', 'set_1', 'set_2') for x in n)): actors.destroy_actor(a); gone += 1
    k = 0
    for q in sorted(E.list_assets(LK + 'Ground', True)):
        s = E.load_asset(q)
        if not isinstance(s, unreal.StaticMesh): continue
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector()); a.set_actor_label('ground_' + s.get_name()); a.tags = [unreal.Name('541'), unreal.Name('ground')]; c = a.static_mesh_component; c.set_static_mesh(s); put(c, mobility=unreal.ComponentMobility.STATIC); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); k += 1
        if 'far' in s.get_name(): put(c, cast_shadow=False)
    levels.save_current_level(); log('old ground out', gone, 'new pieces', k)
