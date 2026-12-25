# the machine that holds the sky: python arm.py f0 f1 OUTDIR [scale%] [step]
# OPEN=1: the same machine at the very beginning, alive, then running down and going dark (film frames, transparent film)
import bpy,sys,os,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cams import *;from mathutils import Matrix,Euler
f0,f1,out=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]);sc=int(sys.argv[4]) if len(sys.argv)>4 else 100;step=int(sys.argv[5]) if len(sys.argv)>5 else 1
OPEN=bool(os.environ.get('OPEN'));bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene;w=bpy.data.worlds.new('w');C.world=w;rng=np.random.default_rng(5)
w.use_nodes=True
for q in w.node_tree.nodes:
    if q.type=='BACKGROUND': q.inputs[0].default_value=(.0012,.002,.0045,1)
def brass(name,col,rough,bump=.12):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=1
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=8;r=t.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=rough*.55;r.inputs['To Max'].default_value=rough*1.6;t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness'])
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
M=[brass('gold',(.95,.60,.22),.26),brass('dark',(.32,.17,.08),.38),brass('steel',(.42,.46,.52),.24),brass('copper',(.85,.36,.18),.28)]
def emit(col,k):
    m=bpy.data.materials.new('e');m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=k;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);return m,e
def obj(vs,fs,m,smooth=False):
    me=bpy.data.meshes.new('o');me.from_pydata(vs,[],fs);me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new('o',me);C.collection.objects.link(o);return o
def ring(R,wd,th,mat,prof=None,N=220):   # lathe a moulded profile
    p=prof or [(-1,-.6),(-.8,-1),(-.55,-1),(-.5,-.72),(.5,-.72),(.55,-1),(.8,-1),(1,-.6),(1,.6),(.8,1),(.55,1),(.5,.72),(-.5,.72),(-.55,1),(-.8,1),(-1,.6)]
    vs=[];n=len(p)
    for i in range(N):
        a=2*math.pi*i/N;vs+=[((R+x*wd)*math.cos(a),(R+x*wd)*math.sin(a),y*th) for x,y in p]
    return obj(vs,[(i*n+j,((i+1)%N)*n+j,((i+1)%N)*n+(j+1)%n,i*n+(j+1)%n) for i in range(N) for j in range(n)],mat)
def boxes(L,mat):   # many small boxes in one mesh: (centre angle, radius, len r, len a, height)
    vs=[];fs=[]
    for a,R,lr,la,h in L:
        k=len(vs);c,s=math.cos(a),math.sin(a)
        for z in(-h,h):
            for dr,da in((-lr,-la),(lr,-la),(lr,la),(-lr,la)): x,y=R+dr,da;vs.append((x*c-y*s,x*s+y*c,z))
        fs+=[(k,k+3,k+2,k+1),(k+4,k+5,k+6,k+7)]+[(k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for i in range(4)]
    return obj(vs,fs,mat)
def ball(p,r,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=48,ring_count=24);o=bpy.context.object;o.data.materials.append(mat);bpy.ops.object.shade_smooth();return o
RG=[];LAMP=[];AR=[]
spec=[(1.55,.10,.07,0,72,(80,35,0),1.0),(2.15,.13,.08,1,60,(-60,70,20),-.8),(2.85,.16,.10,2,120,(35,-80,50),.62),(3.7,.22,.12,0,96,(-100,20,-40),-.45),(4.8,.26,.15,3,144,(55,60,90),.33),(6.4,.42,.2,1,72,(-75,-35,10),-.2)]
for R,wd,th,mi,nt,tilt,sp in spec:
    lm,ls=emit((1,.74,.42),9);LAMP.append(ls)
    e=bpy.data.objects.new('r',None);C.collection.objects.link(e);kids=[ring(R,wd,th,M[mi])]
    kids.append(boxes([(2*math.pi*i/nt,R,wd*(.42 if i%6 else .5)*.9,.006+.004*(i%6==0),th*.86) for i in range(nt)],M[(mi+1)%2]))   # engraved scale
    kids.append(boxes([(2*math.pi*(i+.5)/12,R+wd*1.12,wd*.22,wd*.35,th*.7) for i in range(12)],M[mi]))   # teeth
    for i in range(4 if R<4 else 8):
        a=2*math.pi*i/(4 if R<4 else 8);kids.append(ball((R*math.cos(a),R*math.sin(a),th*1.05),wd*.30,lm if OPEN else M[0 if mi else 3]))
    if R in(2.15,3.7,4.8): kids.append(ball(((R-wd*1.9)*math.cos(.8),(R-wd*1.9)*math.sin(.8),0),wd*.95,M[(mi+2)%4]))   # planets
    for k in kids: k.parent=e
    RG.append((e,tilt,sp))
gear=boxes([(2*math.pi*i/90,8.3,.42,.17,.22) for i in range(90)],M[1]);g2=ring(7.7,.42,.18,M[1]);ge=bpy.data.objects.new('g',None);C.collection.objects.link(ge);gear.parent=g2.parent=ge;RG.append((ge,(12,0,0),.1))
sm,se=emit((1,.66,.28),30);st=ball((0,0,0),.16,sm);L=bpy.data.lights.new('l','POINT');L.color=(1,.62,.28);L.shadow_soft_size=.25;lo=bpy.data.objects.new('l',L);C.collection.objects.link(lo)
for p,col,e,sz in(((-9,7,-9),(.25,.5,1),900,5),((10,-3,-5),(.2,.42,.9),420,4),((3,9,9),(.35,.6,1),1100,5)):
    A=bpy.data.lights.new('a','AREA');A.color=col;A.energy=e;A.size=sz;AR.append((A,e));o=bpy.data.objects.new('a',A);C.collection.objects.link(o);v=np.array([p[0],p[1],-p[2]],float);o.location=v
    from mathutils import Vector;o.rotation_euler=Vector(-v).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('c');cd.angle_x=HF;cd.clip_start=.02;co=bpy.data.objects.new('c',cd);C.collection.objects.link(co);C.camera=co;co.rotation_mode='QUATERNION';cd.dof.use_dof=True;cd.dof.aperture_fstop=.55;lq=None
HIT=46.5
if OPEN:
    RG[4]=(RG[4][0],(24,-30,0),.30);RG[5]=(RG[5][0],(-14,22,0),-.16);RG[3]=(RG[3][0],(-62,28,0),-.42)
    st.hide_render=True;cd.dof.aperture_fstop=1.1
def open_cam(t):   # in through the great wheel, towards the one star
    x=t/4.;e=1-(1-min(1,x))**1.7;P=np.array([7.5*(1-e)**1.2+.15,-4.2*(1-e)+.10,-15.5+6.3*e]);A=np.array([1.2*(1-e),.5*(1-e),0]);f=A-P;f/=np.linalg.norm(f);r=np.cross([0,1,0],f);r/=np.linalg.norm(r);u=np.cross(f,r);a=np.radians(-16*(1-e));c,q=np.cos(a),np.sin(a);return P,np.array([r*c+u*q,u*c-r*q,f])
def spin(t):   # turns, falters, stops
    return float(np.interp(t,TT,PH))
TT=np.linspace(-1,6,1401);VV=(1-ss(1.9,3.45,TT))*(1+.35*np.sin(TT*24)*np.exp(-((TT-2.7)/.45)**2));PH=np.cumsum(VV)*(TT[1]-TT[0])
for f in range(f0-1,f1+2):
    t=f/FPS;P,R=open_cam(t) if OPEN else cam('arm',t);r,u,fw=R;q=Matrix(((r[0],u[0],-fw[0]),(r[1],u[1],-fw[1]),(-r[2],-u[2],fw[2]))).to_quaternion()
    if lq and lq.dot(q)<0: q.negate()
    lq=q;co.location=(P[0],P[1],-P[2]);co.rotation_quaternion=q;co.keyframe_insert('location',frame=f);co.keyframe_insert('rotation_quaternion',frame=f);cd.dof.focus_distance=float(np.linalg.norm(P));cd.dof.keyframe_insert('focus_distance',frame=f)
    if OPEN:
        p=spin(t)
        for i,(e,tl,sp) in enumerate(RG):
            a=[math.radians(v) for v in tl];e.rotation_euler=Euler((a[0]+sp*.75*p,a[1]+sp*.55*p,a[2]+sp*1.5*p));e.keyframe_insert('rotation_euler',frame=f)
        for i,q in enumerate(LAMP):   # its lamps die from the outside in
            d=2.25+.26*(5-i);v=1-ss(d,d+.22,t);q.inputs[1].default_value=9*float(v*(1+1.5*np.exp(-((t-d)/.05)**2)));q.inputs[1].keyframe_insert('default_value',frame=f)
        g=float(1-ss(2.3,3.75,t))
        for A,e0 in AR: A.energy=e0*1.5*g;A.keyframe_insert('energy',frame=f)
        L.energy=1500*g;L.keyframe_insert('energy',frame=f);continue
    x=min(1,max(0,(t-43.2)/(HIT-43.2)));k=x*x*x*(x*(6*x-15)+10);after=max(0,t-HIT)
    for e,tl,sp in RG:   # every ring turns its own way, then they lock into one plane facing us
        a=[math.radians(v)*(1-k) for v in tl];e.rotation_euler=Euler((a[0]+(1-k)*sp*1.3*(t-41),a[1]+(1-k)*sp*.9*(t-41),a[2]+sp*2.2*(t-41)*(1-.55*k)+sp*5*after*math.exp(-after*.6)*.4));e.keyframe_insert('rotation_euler',frame=f)
    I=1+.12*math.sin(t*11)+.07*math.sin(t*27);en=(260+900*k*k)*I if t<HIT else 5200*math.exp(-after*2.2)+1500;L.energy=en;L.keyframe_insert('energy',frame=f)
if os.environ.get('CHECK'):
    for f in range(f0,f1,3):
        C.frame_set(f);c=np.array(co.matrix_world.translation);o=[]
        for (e,_,_),(rr,*_) in zip(RG,spec+[(7.9,)]):
            p=np.array(e.matrix_world.to_3x3()).T@c;o.append(math.hypot(math.hypot(p[0],p[1])-rr,p[2]))
        if min(o)<.75: print('NEAR',f,round(f/FPS,2),int(np.argmin(o)),round(min(o),2))
    sys.exit()
if os.environ.get('DUMP'):   # the bare mesh and its motion, for the breakdown (src/bts3d.py)
    V=[];Ed=[];Ob=[];k=0
    for i,(e,_,_) in enumerate(RG):
        for o in e.children:
            n=len(o.data.vertices);b=np.array(o.matrix_basis);v=np.array([tuple(q.co) for q in o.data.vertices]);V.append(v@b[:3,:3].T+b[:3,3]);Ob.append(np.full(n,i));ed=np.array([tuple(q.vertices) for q in o.data.edges]);V_=n==3520   # rings: every 4th loop
            if V_: ed=ed[~((ed[:,0]//16==ed[:,1]//16)&(ed[:,0]//16%4>0))]
            Ed.append(ed+k);Fc=np.array([t for q in o.data.polygons for t in [(q.vertices[0],q.vertices[a],q.vertices[a+1]) for a in range(1,len(q.vertices)-1)]])+k;Ed.append(None);Ob.append(None);V.append(None);globals().setdefault('FC',[]).append(Fc);k+=n
    Mx=[]
    for f in range(f0,f1+1): C.frame_set(f);Mx.append([np.array(e.matrix_world) for e,_,_ in RG])
    j=lambda L:np.concatenate([q for q in L if q is not None]);np.savez_compressed(os.environ['DUMP'],v=j(V),e=j(Ed),o=j(Ob),t=np.concatenate(FC),m=np.array(Mx),f0=f0);sys.exit()
R=C.render;R.engine='CYCLES';cy=C.cycles;cy.samples=int(os.environ.get('SPP','12'));cy.use_denoising=True;cy.max_bounces=3;cy.glossy_bounces=2;cy.diffuse_bounces=1;cy.use_adaptive_sampling=False;cy.sample_clamp_indirect=6
R.resolution_x,R.resolution_y,R.resolution_percentage=W,H,sc;R.fps=FPS;R.use_motion_blur=True;R.motion_blur_shutter=.45;R.use_persistent_data=True;C.view_settings.view_transform='Standard';R.image_settings.file_format='PNG';R.film_transparent=OPEN;R.image_settings.color_mode='RGBA' if OPEN else 'RGB';R.image_settings.compression=15;R.threads_mode='FIXED';R.threads=int(os.environ.get('TH','4'))
os.makedirs(out,exist_ok=True)
for f in range(f0,f1+1,step):
    p=f'{out}/{f:05d}.png'
    if os.path.exists(p): continue
    C.frame_set(f);R.filepath=p;bpy.ops.render.render(write_still=True)
