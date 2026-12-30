# pane.py : the glass over a room, dirty, wired, and with whatever is coming down on it (12-28: it was a white card with a man's boots and hands stuck through it)
# ue.sh NAME pane.py          a new surface: it needs the graphics chip (no LIGHT)
import unreal, os, glob
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exec(compile(open(ROOT + 'Tools/stuff.py').read().split('F1 = unreal.')[0].replace('only = ', 'only_ = '), 'stuff', 'exec')); F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3; LK = '/Game/Look/'
m = make(LK + 'M_Pane', unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); n = Net(m); him = n.col('Man', (0, -900, 1))
e = n.hlsl('''struct Q { float h(float2 p){ p=frac(p*float2(123.34,456.21)); p+=dot(p,p+45.32); return frac(p.x*p.y); }
 float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y); }
 float fr(float2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=mul(float2x2(.8,.6,-.6,.8),p)*2.03+7.1; a*=.5; } return s; }
 float cap(float2 p,float2 a,float2 b,float r){ float2 q=p-a,d=b-a; return length(q-d*saturate(dot(q,d)/dot(d,d)))-r; } } q;
float2 p=Pos.xy-Mid.xy; float2 g=p/Step+.5*frac(Odd*.5)*2.; float2 id=floor(g), f=frac(g); float a=q.h(id+3.1), pxl=max(length(ddx(p)),length(ddy(p)));
float3 c=Sky.rgb*Bright*(.70+.55*q.fr(p*.0042+2.))*lerp(1.,lerp(.78,1.08,a),Soot); c*=lerp(float3(1,1,1),float3(.86,1.02,.92),step(.74,q.h(id+9.7))*Soot);
/* soot sits along the edges of each pane, thickest at the lower one, and has run down with the rain */
float ed=min(min(f.x,1.-f.x),min(f.y,1.-f.y))*Step, s=smoothstep(13.,0.,ed+6.*(q.n(p*.23)-.5))*.60; s+=smoothstep(.30,1.,f.y)*.42*smoothstep(.35,.9,q.n(float2(p.x*.16,p.y*.010+id.x*5.))); s+=.34*smoothstep(.42,.78,q.fr(p*.021+11.))+.10*q.n(p*.9);
/* leaves, and what pigeons leave */
float2 cg=p/46., ci=floor(cg); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ float2 k=ci+float2(x,y); float t=q.h(k+31.); if(t>.70){ float2 o=(cg-k-float2(q.h(k+1.),q.h(k+2.)))*46.; float an=t*61.; o=float2(o.x*cos(an)-o.y*sin(an),o.x*sin(an)+o.y*cos(an)); float big=lerp(1.2,3.6,q.h(k+5.)); s=max(s,(1.-smoothstep(.8,1.15,length(o/float2(big*1.7,big*.75))))*.88); } }
/* the wire cast into it */
float2 w=abs(frac(p/2.6)-.5); float wire=smoothstep(.5-.09-.35*saturate(pxl/2.6),.5,max(w.x,w.y))*.30*(1.-smoothstep(.5,1.6,pxl))*Wire;
/* him: his feet at Man.xy, his head towards +Y, soft while he is far up */
float2 z=Pos.xy-Man.xy; float d=min(q.cap(z,float2(9.,4.),float2(11.,86.),8.5),q.cap(z,float2(-9.,4.),float2(-11.,86.),8.5)); d=min(d,q.cap(z,float2(0.,94.),float2(0.,136.),18.5)); d=min(d,length((z-float2(0.,164.))/float2(.86,1.))-12.5); d=min(d,q.cap(z,float2(20.,140.),float2(37.,168.),6.5)); d=min(d,q.cap(z,float2(37.,168.),float2(33.,196.),5.5)); d=min(d,q.cap(z,float2(-20.,140.),float2(-38.,116.),6.5)); d=min(d,q.cap(z,float2(-38.,116.),float2(-26.,92.),5.5));
float dk=(1.-smoothstep(-Man.z,Man.z,d))*Dark; return c*(1.-saturate(s*Soot)*.90)*(1.-wire)*(1.-dk);''',
 {'Pos': (n.a('WorldPosition'), ''), 'Mid': (n.col('Mid', (0, 60, 0)), ''), 'Step': (n.num('Step', 80.0), ''), 'Odd': (n.num('Odd', 0.0), ''), 'Sky': (n.col('Sky', (.74, .83, .92)), ''), 'Bright': (n.num('Bright', 1.0), ''), 'Soot': (n.num('Soot', 1.0), ''), 'Wire': (n.num('Wire', 1.0), ''), 'Man': (him, ''), 'Dark': (him, 'A')}, F3)
n.end(e, P.MP_EMISSIVE_COLOR); done(m, 'NANITE', 'INSTANCED_STATIC_MESHES'); log('the pane is in')
