"""THE EDGE, the shots. python edge.py OUT SHOT[,SHOT] SCALE% SAMPLES [part/parts | t=seconds,...]
The sun is at -y, the void starts at y<0, the crowd stands at y>0. One unit is a quarter of the puppet."""
import sys,os,math,random,time
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/../../law-25/src')
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from puppet import *;import bmesh
S=bpy.context.scene;LK=S.collection.objects.link;pi=math.pi;cl=lambda x,a=0.,b=1.:max(a,min(b,x));sm=lambda t,a,b:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a)));mixv=lambda a,b,u:Vector(a).lerp(Vector(b),u)
# ================= materials
def noise_mat(name,a,b,scale,rough,bump):
    m,t,p=nodes(name);N=t.nodes.new;L=t.links.new;g=N('ShaderNodeNewGeometry');n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=9;n.inputs['Distortion'].default_value=.25;r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.72;r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1);u=N('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.10;L(g.outputs['Position'],n.inputs['Vector']);L(n.outputs[0],r.inputs[0]);L(r.outputs[0],p.inputs['Base Color']);L(n.outputs[0],u.inputs['Height']);L(u.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=rough;return m
def petrify(m):
    """stone climbs to the object's own height 'stoneh' (world z); 'glow' lights the crack line; 'dust' settles on what faces up"""
    t=m.node_tree;p=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new
    def M(op,a,b=0.,c=False):
        n=N('ShaderNodeMath');n.operation=op;n.use_clamp=c
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    def A(k): n=N('ShaderNodeAttribute');n.attribute_type='OBJECT';n.attribute_name=k;return n.outputs['Fac']
    g=N('ShaderNodeNewGeometry');x=N('ShaderNodeSeparateXYZ');L(g.outputs['Position'],x.inputs[0]);nn=N('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],nn.inputs[0]);n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=5.;n1.inputs['Detail'].default_value=6;L(g.outputs['Position'],n1.inputs['Vector']);n2=N('ShaderNodeTexVoronoi');n2.feature='DISTANCE_TO_EDGE';n2.inputs['Scale'].default_value=7.;L(g.outputs['Position'],n2.inputs['Vector'])
    d=M('ADD',M('SUBTRACT',A('stoneh'),x.outputs[2]),M('MULTIPLY',M('SUBTRACT',n1.outputs[0],.5),.55));st=M('MULTIPLY',d,14.,True);sc=N('ShaderNodeValToRGB');sc.color_ramp.elements[0].position=.3;sc.color_ramp.elements[1].position=.72;sc.color_ramp.elements[0].color=(.045,.048,.058,1);sc.color_ramp.elements[1].color=(.20,.20,.205,1);L(n1.outputs[0],sc.inputs[0])
    bc=p.inputs['Base Color'];old=bc.links[0].from_socket if bc.links else None;q=N('ShaderNodeMix');q.data_type='RGBA'
    if old: L(old,q.inputs[6])
    else: q.inputs[6].default_value=bc.default_value
    L(st,q.inputs[0]);L(sc.outputs[0],q.inputs[7]);du=M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',nn.outputs[2],.10),3.4,True),M('MULTIPLY',A('dust'),M('ADD',n1.outputs[0],.3)),True);w=N('ShaderNodeMix');w.data_type='RGBA';L(du,w.inputs[0]);L(q.outputs[2],w.inputs[6]);w.inputs[7].default_value=(.42,.38,.34,1);L(w.outputs[2],bc)
    r=N('ShaderNodeMix');r.inputs[2].default_value=p.inputs['Roughness'].default_value;r.inputs[3].default_value=.9;L(M('MAXIMUM',st,du),r.inputs[0]);L(r.outputs[0],p.inputs['Roughness']);cw=p.inputs['Coat Weight'];c0=cw.default_value;L(M('MULTIPLY',M('SUBTRACT',1.,M('MAXIMUM',st,du)),c0),cw)
    edge=M('SUBTRACT',1.,M('MULTIPLY',M('ABSOLUTE',M('SUBTRACT',d,.03)),16.),True);ck=M('SUBTRACT',1.,M('MULTIPLY',n2.outputs[0],26.),True);gl=M('MULTIPLY',M('ADD',edge,M('MULTIPLY',ck,M('MULTIPLY',st,A('crack')))),A('glow'));p.inputs['Emission Color'].default_value=(1.,.34,.05,1);L(M('MULTIPLY',gl,2.3),p.inputs['Emission Strength']);return m
STONE=noise_mat('stone',(.075,.078,.09),(.33,.32,.32),1.35,.88,.85)
def emi(name,c,s): m,t,p=nodes(name);p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=s;return m
GOLD=emi('gold',(1.,.52,.14),9.);SUN=emi('sun',(1.,.72,.36),16.)
# ================= people
BIRCH=petrify(wood());WHITE=wood((.70,.52,.33),(.50,.33,.18),.5,1,'old');petrify(WHITE)
A0=dict(stoneh=-9.,dust=0.,glow=0.,crack=0.)
def attrs(P,**k):
    for o in P.o.values():
        for a,v in k.items(): o[a]=float(v)
        o.update_tag()
def person(vest,facep,w=None):
    P=Puppet(w=w or BIRCH,vest=vest);[bpy.data.objects.remove(o) for o in P.strings.values()];P.strings={};petrify(P.o['chest'].data.materials[0]);bpy.data.objects.remove(P.o['head']);o,f=newface();f(facep);petrify(o.data.materials[0]);P.o['head']=o;attrs(P,**A0);return P
class Clone(Puppet):
    def __init__(s,P): s.strings={};s.o={k:o.copy() for k,o in P.o.items()};[LK(o) for o in s.o.values()]
HERO=person((.34,.012,.018),1.);OLD=person((.10,.13,.20),1.,WHITE);BASES=[person(c,0.) for c in((.16,.20,.13),(.30,.20,.07),(.12,.13,.22))]
with bpy.data.libraries.load(os.path.dirname(os.path.abspath(__file__))+'/../scene.blend') as (a,b): b.objects=['fjord_cliff_rock','oil_lantern']
ROCK,LAN=b.objects;LAN.parent=None;ROCK.parent=None;LK(LAN);ROCKS=[]
def put(o,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)): o.matrix_world=Matrix.LocRotScale(Vector(loc),Euler(rot),Vector(sc) if hasattr(sc,'__len__') else Vector((sc,)*3));return o
def rock(x,y,top,s,a,sz=1.15): o=ROCK.copy();LK(o);put(o,(x,y,top-3.64*s*sz),(0,0,a),(s,s,s*sz));return o
# ================= ground, wall, towers
def block(name,sx,sy,sz,seed,m=STONE):
    r=random.Random(seed);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=4,use_grid_fill=True)
    for v in bm.verts:
        top=v.co.z>.49;v.co.x*=sx;v.co.y*=sy;v.co.z*=sz;j=.085;v.co+=Vector((r.uniform(-j,j),r.uniform(-j,j),r.uniform(-.018,.012) if top else r.uniform(-.2,.1)))
        if v.co.z<-sz*.2: v.co.x*=.88;v.co.y*=.90
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new(name,me);LK(o);return o
R=random.Random(28);row=0
for y in np.arange(1.25,26,2.5):
    x=-17+(row%2)*1.6
    while x<17: w=R.uniform(2.7,3.9);put(block('slab',w-.05,2.45,1.1,R.random()),(x+w/2,y+(R.uniform(-.25,.12) if row==0 else 0),-.55+R.uniform(-.03,.03)),(0,0,R.uniform(-.015,.015)));x+=w
    row+=1
for i,(x,y,top,s) in enumerate(((-9,3.4,-1.,4.),(-2.5,3.2,-1.1,4.4),(4.5,3.4,-.95,4.2),(11,3.6,-1.2,4.4),(-6,3.,-9.,4.6),(2,2.8,-10.,4.8),(9,3.,-9.5,4.6))): rock(x,y,top,s,i*1.7,1.3)
for i,(x,y,z,s,a) in enumerate(((-46,-53,30,14,.4),(44,-62,36,16,2.),(-58,-100,46,22,4.),(62,-112,50,24,1.),(-46,-120,24,16,3.),(48,-128,28,16,5.2))): rock(x,y,z,s*.75,a,2.5)
# faces in the floor: those who waited before them
FM=noise_mat('facestone',(.085,.088,.10),(.36,.35,.35),2.2,.9,.45);FACES=[]
for i,(x,y,s,a) in enumerate(((.35,2.45,3.1,.16),(-1.5,3.3,2.3,-.5),(2.25,3.1,2.5,.7),(1.9,1.2,2.2,-.35),(-.65,4.75,2.4,.1),(3.7,4.6,2.3,-.8),(1.2,5.6,2.6,.45),(-2.9,1.5,2.2,.9),(-3.4,5.2,2.5,-.2),(4.6,2.3,2.2,.3),(-.55,1.75,2.3,-.7),(1.35,3.75,2.4,-.15),(.35,3.75,2.2,.6),(-1.6,2.1,2.1,.35),(2.9,5.6,2.4,.2))):
    o,f=newface(f'floorface{i}');f(1.);o.data.materials.clear();o.data.materials.append(FM);put(o,(x,y,-.085*s),(-pi/2+.0,0,pi+a),(s,s*1.15,s));FACES.append(o)
# ================= bridge
ST=[]
for i in range(26):
    o=block(f'st{i}',4.4+R.uniform(-.25,.25),2.62,1.,300+i);me=bpy.data.meshes.new('seam');me.from_pydata([(-1.8,-1.05,-.62),(1.8,-1.05,-.62),(1.8,1.05,-.62),(-1.8,1.05,-.62)],[],[(3,2,1,0)]);me.materials.append(GOLD);q=bpy.data.objects.new('seam',me);LK(q);q.parent=o;ST.append((o,Vector((R.uniform(-.1,.1)+.9,-1.42-2.7*i,-.5)),Vector((R.uniform(-10,10),-1.4-2.7*i+R.uniform(-4,2),-22-R.uniform(0,8))),Vector([R.uniform(-2.4,2.4) for _ in range(3)]),R.uniform(-.03,.03)))
def bridge(land,t):
    """land(i): the second at which stone i arrives"""
    for i,(o,a,b,r0,rz) in enumerate(ST):
        L=land(i);d=.62 if i<4 else 1.0;u=cl((t-L+d)/d);e=1-(1-u)**2.2;p=b.lerp(a,e);q=t-L
        if q>0: p.z+=-.11*math.exp(-q*9)*math.cos(q*26)
        put(o,p,(r0.x*(1-e)**1.2,r0.y*(1-e)**1.2,r0.z*(1-e)**1.2+rz),1.);o.hide_render=t<L-d;o.children[0].hide_render=o.hide_render
# ================= props
def shape(name,V,F,m): o=mesh(name,V,F,[m],False);return o
def box(name,sx,sy,sz,m,bev=.03):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))) for v in bm.verts];bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES');me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(m);me.shade_smooth();me.set_sharp_from_angle(angle=.7);o=bpy.data.objects.new(name,me);LK(o);return o
def torus(name,r,q,m,n=48,k=12): V=[((r+q*math.cos(2*pi*j/k))*math.cos(2*pi*i/n),(r+q*math.cos(2*pi*j/k))*math.sin(2*pi*i/n),q*math.sin(2*pi*j/k)) for i in range(n) for j in range(k)];F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];return mesh(name,V,F,[m])
LEATH=petrify(noise_mat('leather',(.10,.035,.015),(.24,.09,.035),3.,.55,.2));BRASS,_,p_=nodes('brass');p_.inputs['Base Color'].default_value=(.85,.52,.18,1);p_.inputs['Metallic'].default_value=1;p_.inputs['Roughness'].default_value=.28;VEL=petrify(paint((.16,.01,.03),.8,'velvet'));GW=petrify(wood((.55,.24,.07),(.30,.10,.03),.35,.6,'guitar'));BLK=petrify(paint((.02,.018,.018),.5,'black'));PR=[]
def reg(o,**k): [o.__setitem__(a,float(v)) for a,v in {**A0,**k}.items()];PR.append(o);return o
def suitcase(loc,rz):
    B=Matrix.Translation(loc)@Euler((0,0,rz)).to_matrix().to_4x4()
    for o,m in((box('case',1.15,.36,.80,LEATH,.07),(0,0,-.52)),(box('band1',.09,.385,.82,BLK,.02),(-.33,0,-.52)),(box('band2',.09,.385,.82,BLK,.02),(.33,0,-.52)),(box('lock',.13,.05,.09,BRASS,.01),(0,-.19,-.40)),(torus('hnd',.13,.028,BLK),(0,0,-.08))): o.matrix_world=B@Matrix.Translation(m)@(Euler((pi/2,0,0)).to_matrix().to_4x4() if o.name.startswith('hnd') else Matrix());reg(o,dust=1.)
def ringbox(loc,rz):
    B=Matrix.Translation(loc)@Euler((0,0,rz)).to_matrix().to_4x4()
    for o,m,r in((box('rb',.30,.26,.13,VEL,.03),(0,0,0),(0,0,0)),(box('rl',.30,.26,.11,VEL,.03),(0,.17,.16),(-1.25,0,0)),(torus('ring',.075,.013,BRASS),(0,0,.12),(pi/2,0,0))): o.matrix_world=B@Matrix.Translation(m)@Euler(r).to_matrix().to_4x4();reg(o,dust=.8 if o.name!='ring' else 0)
    g=mesh('gem',[(0,0,.05),(.032,0,.02),(0,.032,.02),(-.032,0,.02),(0,-.032,.02),(0,0,-.02)],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],[emi('gem',(.8,.92,1.),2.5)],False);g.matrix_world=B@Matrix.Translation((0,0,.21));PR.append(g)
def guitar(M):
    n=72;P_=[]
    for i in range(n):
        a=2*pi*i/n;r=.40+.075*math.cos(2*a)-.0*math.cos(a)+(.06 if math.sin(a)<0 else 0)*abs(math.sin(a));P_.append((r*math.cos(a)*.98,r*math.sin(a)*1.32))
    # figure of eight
    P_=[(x*(1-.27*math.exp(-((y-.07)/.16)**2)),y) for x,y in P_];V=[(x,-.09,y) for x,y in P_]+[(x,.09,y) for x,y in P_];F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    for o,m,r in((shape('gb',V,F,GW),(0,0,0),(0,0,0)),(torus('gh',.125,.014,BLK),(0,-.095,.14),(pi/2,0,0)),(lathe('gd',[(0,.004),(.12,.003),(.12,0),(0,0)],[BLK]),(0,-.092,.14),(pi/2,0,0)),(box('gn',.105,.07,1.25,BLK,.012),(0,-.10,1.05),(0,0,0)),(box('gk',.17,.06,.30,GW,.02),(0,-.08,1.80),(.18,0,0)),(box('gr',.24,.03,.05,BLK,.008),(0,-.105,-.26),(0,0,0))): o.matrix_world=M@Matrix.Translation(m)@Euler(r).to_matrix().to_4x4();reg(o,dust=1.)
# ================= the crowd
def stand(P,x,y,yaw=0.,seed=0,**k): r=random.Random(seed);d=dict(root=(x,y,0),yaw=yaw,lean=(.05+r.uniform(-.03,.06),r.uniform(-.03,.03),0),head=(r.uniform(-.05,.22),r.uniform(-.08,.08),r.uniform(-.25,.25)),l_arm=(r.uniform(-.05,.2),.10,0),r_arm=(r.uniform(-.05,.2),.10,0),l_elb=r.uniform(.1,.35),r_elb=r.uniform(.1,.35),l_leg=(r.uniform(-.03,.10),.04,0),r_leg=(r.uniform(-.10,.03),.04,0));d.update(k);P.rest=d;P.pose(**d);return P
NAMED={}
NAMED['suit']=stand(Clone(BASES[0]),-2.7,8.6,.06,1,r_arm=(.02,.16,0),r_elb=.06,head=(.02,0,-.10));attrs(NAMED['suit'],stoneh=1.25,dust=1.);c=NAMED['suit'].P['r_hand'];suitcase((c.x,c.y,c.z-.02),.12)
NAMED['ring']=stand(Clone(BASES[2]),3.7,6.6,-.05,2,l_arm=(.62,-.14,0),r_arm=(.62,-.14,0),l_elb=1.35,r_elb=1.35,l_hand=.2,r_hand=.2,head=(.42,0,0));attrs(NAMED['ring'],stoneh=1.9,dust=1.);a_,b_=NAMED['ring'].P['l_hand'],NAMED['ring'].P['r_hand'];ringbox(((a_.x+b_.x)/2,(a_.y+b_.y)/2-.06,(a_.z+b_.z)/2+.08),-.05)
NAMED['gtr']=stand(Clone(BASES[1]),-3.3,4.0,.10,3,r_arm=(.42,.20,0),r_elb=1.30,l_arm=(.55,.34,0),l_elb=1.25,head=(.36,0,.20));attrs(NAMED['gtr'],stoneh=1.6,dust=1.);guitar(Matrix.Translation((-3.36,3.66,2.75))@Euler((.06,-.95,.10)).to_matrix().to_4x4())
FOOT=NAMED['foot']=stand(Clone(BASES[0]),5.2,.50,.0,4,l_leg=(.95,.02,0),l_knee=.72,l_foot=-.05,r_leg=(-.10,.02,0),r_knee=.04,lean=(.09,0,0),l_arm=(-.35,.10,0),r_arm=(.45,.10,0),head=(.16,0,0));attrs(FOOT,stoneh=2.2,dust=1.)
CR=[];tries=0
while len(CR)<36 and tries<4000:
    tries+=1;x,y=R.uniform(-13,13),abs(R.gauss(0,5.5))+.9
    if y>17 or abs(x-.9)<1.55+.03*y or any((x-a)**2+(y-b)**2<2.6 for a,b in [(q.rest['root'][0],q.rest['root'][1]) for q in CR]+[(q.rest['root'][0],q.rest['root'][1]) for q in NAMED.values()]+[(-1.15,.95)]) or (-4.6<x<-.2 and 1.<y<8.4) or (1.2<x<6.4 and y<6.6) : continue
    P=stand(Clone(BASES[len(CR)%3]),x,y,R.uniform(-.2,.2),100+len(CR));attrs(P,stoneh=R.uniform(.5,3.4),dust=1.);CR.append(P)
stand(OLD,-1.15,.95,-.02,7,head=(.05,0,-.06),lean=(.13,0,0),l_arm=(.12,.08,0),r_arm=(.16,.08,0),l_elb=.3,r_elb=.35);attrs(OLD,stoneh=3.34,dust=1.)
[o.__setattr__('hide_render',True) for P in BASES for o in P.o.values()]
# ================= the hero and her lantern
LL=bpy.data.lights.new('lantern','POINT');LL.color=(1,.56,.20);LL.energy=420;LL.shadow_soft_size=.16;LO=bpy.data.objects.new('lantern',LL);LK(LO)
def lantern(x,y,z,sw=0.): put(LAN,(x,y,z),(sw,0,0),1.35);put(LO,(x,y-.0,z-.52))
def hero(**k):
    HERO.pose(**k);h=HERO.P['r_hand'];lantern(h.x,h.y,h.z-.05,k.get('lsw',0.) if False else 0.)
def walk(y,x=.9,w=1.,amp=.46,arm=.75,**k):
    """y is where she is; the legs follow from the ground covered, so the feet do not slide"""
    q=-y/2.05;s1=math.sin(pi*q);c1=math.cos(pi*q);d=dict(root=(x,y,w*(-.055+.055*abs(c1))),lean=(.06*w,.0,0),twist=.10*s1*w,head=(-.04,0,-.06*s1*w),l_leg=(amp*s1*w,.02,0),r_leg=(-amp*s1*w,.02,0),l_knee=.06+(.62*max(0,c1)**1.5+.10*abs(s1))*w,r_knee=.06+(.62*max(0,-c1)**1.5+.10*abs(s1))*w,l_foot=.12*s1*w,r_foot=-.12*s1*w,l_arm=(-.42*s1*w,.10,0),r_arm=(arm,.16,0),l_elb=.30,r_elb=.55);d.update(k);hero(**d)
IDLE=dict(root=(.9,.95,0),lean=(.04,0,0),l_leg=(.03,.04,0),r_leg=(-.03,.04,0),l_arm=(.06,.10,0),l_elb=.2,r_arm=(.34,.20,0),r_elb=.40)
# ================= light and air
def light(n,c,e,loc,ang): d=bpy.data.lights.new(n,'SUN');d.color=c;d.energy=e;d.angle=ang;o=bpy.data.objects.new(n,d);LK(o);o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();return d
KEY=light('key',(1,.66,.36),4.2,(0,-60,15),.03);FILL=light('fill',(.26,.46,1.),2.4,(6,12,12),.6);put(lathe('sun',[(16.5*math.sin(pi*i/24),16.5*math.cos(pi*i/24)) for i in range(25)],[SUN]),(0,-210,34))
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;t_=W.node_tree;bg=t_.nodes['Background'];N_=t_.nodes.new;tc=N_('ShaderNodeTexCoord');sp=N_('ShaderNodeSeparateXYZ');r_=N_('ShaderNodeValToRGB');t_.links.new(tc.outputs['Generated'],sp.inputs[0]);t_.links.new(sp.outputs['Z'],r_.inputs[0]);t_.links.new(r_.outputs[0],bg.inputs[0]);e=r_.color_ramp.elements;e[0].position=0;e[0].color=(.42,.22,.12,1);e[1].position=.75;e[1].color=(.012,.03,.085,1);q=e.new(.16);q.color=(.30,.17,.15,1);q=e.new(.36);q.color=(.06,.085,.17,1);bg.inputs[1].default_value=.75
def fog(name,loc,sc,dens,c,sea):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=sc;m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;out=N('ShaderNodeOutputMaterial');v=N('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*c,1);v.inputs['Anisotropy'].default_value=.45;v.inputs['Density'].default_value=dens;L(v.outputs[0],out.inputs['Volume'])
    if sea:
        g=N('ShaderNodeNewGeometry');n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.07;n.inputs['Detail'].default_value=4;s=N('ShaderNodeSeparateXYZ');mr=N('ShaderNodeMapRange');r=N('ShaderNodeMapRange');a=N('ShaderNodeMath');a.operation='MULTIPLY';b=N('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=dens
        for i,x in((1,-5.),(2,-18.),(3,0),(4,1)): mr.inputs[i].default_value=x
        r.inputs[1].default_value=.38;r.inputs[2].default_value=.68;L(g.outputs['Position'],n.inputs['Vector']);L(g.outputs['Position'],s.inputs[0]);L(s.outputs['Z'],mr.inputs[0]);L(n.outputs['Fac'],r.inputs[0]);L(mr.outputs[0],a.inputs[0]);L(r.outputs[0],a.inputs[1]);L(a.outputs[0],b.inputs[0]);L(b.outputs[0],v.inputs['Density'])
    o.data.materials.append(m)
fog('haze',(0,-77,22),(200,230,132),.0045,(.62,.76,1.),False);fog('sea',(0,-120,-20),(196,236,36),.13,(.66,.80,1.),True)
# ================= chips of stone
CHIP=[block(f'chip{i}',R.uniform(.05,.16),R.uniform(.05,.14),R.uniform(.04,.10),700+i) for i in range(46)]
for o in CHIP:
    for v in o.data.vertices: v.co=Vector((cl(v.co.x,-.09,.09),cl(v.co.y,-.09,.09),cl(v.co.z,-.07,.07)))
    o.hide_render=True
CV=[(R.uniform(-.12,.12),R.uniform(.1,2.3),R.uniform(-.12,.12),R.uniform(-2.2,2.2),R.uniform(-2.6,.6),R.uniform(.2,2.6),R.uniform(-9,9)) for _ in CHIP]
def chips(c,t,h=1.,s=1.,w=2.):
    for o,(a,z,b,vx,vy,vz,sp_) in zip(CHIP,CV): o.hide_render=t<0 or t>1.6;put(o,(c[0]+a*w+vx*t,c[1]+b*w+vy*t,z*h+vz*t-4.6*t*t),(sp_*t,sp_*.7*t,sp_*.4*t),s)
CAMD=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',CAMD);LK(CAM);S.camera=CAM;CAMD.sensor_fit='VERTICAL';CAMD.sensor_height=36;CAMD.clip_end=600
def cam(p,a,lens,roll=0.,f=None,foc=None):
    p,a=Vector(p),Vector(a);CAM.location=p;CAM.rotation_euler=((a-p).to_track_quat('-Z','Y')@Euler((0,0,roll)).to_quaternion()).to_euler();CAMD.lens=lens;CAMD.dof.use_dof=f is not None
    if f: CAMD.dof.aperture_fstop=f;CAMD.dof.focus_distance=(Vector(foc)-p).length if foc else (a-p).length
FAR=lambda i:1e9;UP=lambda i:-1e9
# ================= the shots: name -> (seconds, function of the local second)
def s_foot(t): bridge(FAR,t);walk(20.);u=t/2.8;cam(mixv((10.4,-3.4,.35),(9.5,-3.1,.55),u),mixv((5.0,-.75,1.25),(5.0,-.80,1.15),u),50,.02,1.1,(5.2,-.6,1.2))
def s_wide(t): bridge(FAR,t);walk(15.2-1.45*t);cam(mixv((2.3,21.5,2.3),(1.9,18.6,2.9),sm(t,-1,5)),mixv((.3,-20,6.4),(.3,-20,6.0),t/4),27)
def s_suit(t): bridge(FAR,t);walk(11.3-1.45*t,-.7);u=t/2.6;cam(mixv((-1.0,3.7,2.5),(-1.6,3.9,2.4),u),(-2.75,8.6,2.35),46,0,1.6,(-2.7,8.3,2.4))
def s_ring(t): bridge(FAR,t);walk(8.9-1.45*t,1.9);u=t/2.4;cam(mixv((2.7,3.0,3.75),(3.05,3.25,3.65),u),mixv((3.65,6.0,3.0),(3.66,6.0,2.95),u),62,0,1.4,(3.7,5.85,2.95))
def s_gtr(t): bridge(FAR,t);walk(6.2-1.45*t,-.6);u=t/2.4;cam(mixv((-1.7,-1.6,3.1),(-2.2,-1.3,3.0),u),(-3.3,4.0,2.75),50,0,1.6,(-3.3,3.6,2.8))
def s_two(t):
    bridge(FAR,t);a=sm(t,.2,.9);k=dict(IDLE);k['head']=(-.05+.03*math.sin(t*1.3),0,.75*a-.10*sm(t,4.3,5.));k['twist']=.10*a;hero(**k);u=t/5.6;cam(mixv((2.7,-6.4,3.2),(2.0,-5.7,3.3),u),(-.10,.9,3.0),44,0,2.8,(0,.9,3.4))
def s_oldf(t): bridge(FAR,t);k=dict(IDLE);hero(**k);attrs(OLD,stoneh=3.46+.36*sm(t,.1,1.7),dust=1.,glow=.0);cam(mixv((-.55,-1.75,3.95),(-.75,-1.35,3.9),t/2),(-1.15,.75,3.80),72,0,1.4,(-1.15,.72,3.8))
def s_floor(t):
    bridge(FAR,t);a=sm(t,.0,1.5);k=dict(IDLE);k.update(root=(.9,1.05,-.0),head=(.55*a,0,0),lean=(.04+.30*a,0,0));hero(**k);LAN_=mixv((.35,1.4,2.6),(1.95,2.75,1.22),a);lantern(LAN_.x,LAN_.y,LAN_.z,.05*math.sin(t*5)*(1-a));LL.energy=330;FILL.energy=1.3;u=sm(t,.5,3.4);cam(mixv((.9,7.0,5.6),(.45,4.35,3.0),u),mixv((.6,2.9,0),(.36,2.42,.12),u),34)
def s_creep(t): bridge(FAR,t);k=dict(IDLE);k['head']=(.4,0,0);hero(**k);attrs(HERO,stoneh=-.05+1.75*sm(t,.2,3.6),glow=.0);cam(mixv((3.3,-2.6,.55),(2.8,-2.0,.95),t/3.4),mixv((.9,.9,.55),(.9,.9,1.25),sm(t,0,3.4)),42,0,1.8,(.9,.8,.8))
def s_look(t): bridge(FAR,t);a=sm(t,.5,1.5);k=dict(IDLE);k['head']=(.42-.56*a,0,.10*(1-a));k['lean']=(.10-.10*a,0,0);hero(**k);attrs(HERO,stoneh=2.5+.85*sm(t,0,1.6),glow=1.3*sm(t,1.7,2.5),crack=1.);cam(mixv((1.75,-2.6,3.25),(1.55,-2.1,3.35),t/2.6),(.9,.8,3.62),58,0,1.4,(.9,.65,3.75))
def s_step(t):
    bridge(FAR,t);a=sm(t,.18,.62);b=sm(t,.62,1.25);k=dict(IDLE);k.update(root=(.9,.95-.55*a-.55*b,-.05*b),lean=(.05+.07*b,0,0),head=(-.08,0,0),l_leg=(1.05*a-.42*b,.02,0),l_knee=.06+1.0*a-.90*b,l_foot=-.1*a,r_leg=(-.02-.32*b,.02,0),r_knee=.06+.18*b,l_arm=(-.30*a,.12,0));hero(**k);attrs(HERO,stoneh=3.3-3.6*sm(t,.02,.34),glow=2.2*(1-sm(t,.3,.9)),crack=1.);chips((.9,.8),t-.08,1.,.6,2.6);cam(mixv((4.0,-4.3,1.5),(3.7,-4.0,1.2),t/1.4),(.9,-.25,1.7),36,-.03)
LAND0=.22
def s_land(t):
    bridge(lambda i:LAND0 if i==0 else 1e9,t);b=sm(t,.95,2.2);k=dict(IDLE);k.update(root=(.9,-.15-1.15*b,-.05),lean=(.10-.04*b,0,0),head=(.30-.30*sm(t,.8,1.5),0,0),l_leg=(.62-.62*b,.02,0),l_knee=.12,l_foot=.10*(1-b),r_leg=(-.42+.42*b,.02,0),r_knee=.24+.65*math.sin(pi*b),l_arm=(-.3+.3*b,.12,0));hero(**k);attrs(HERO,**A0);chips((.9,-1.4),t-LAND0+.03 if t>=LAND0 else -1,.10,.30,9.);cam(mixv((4.5,-4.6,.75),(4.2,-4.2,1.15),t/2.2),mixv((.9,-1.2,.45),(.9,-1.2,1.3),sm(t,.6,2.2)),40,0,2.4,(.9,-1.2,.5))
def s_bridge(t):
    bridge(lambda i:-9 if i==0 else (.15+(i-1)*1.05 if i<3 else 2.0+(i-3)*.075),t);walk(-1.6-1.75*t);attrs(HERO,**A0);u=sm(t,.9,4.6);cam(mixv((3.6,4.4,3.3),(3.1,3.3,9.8),u),mixv((.6,-9,2.6),(.3,-40,5.5),u),30)
def s_thaw(t): bridge(UP,t);walk(-14-1.6*t);a=sm(t,.35,1.7);attrs(OLD,stoneh=3.82-1.6*a,dust=1-.8*a,glow=1.6*(1-sm(t,1.6,2.3)),crack=1.);d=dict(OLD.rest);d['head']=(.05-.16*sm(t,.9,1.8),0,-.06-.22*sm(t,1.1,2.));OLD.pose(**d);cam(mixv((-.35,-1.9,3.85),(-.6,-1.55,3.85),t/2.3),(-1.15,.75,3.78),66,0,1.4,(-1.15,.72,3.8))
def s_foot2(t):
    bridge(UP,t);walk(-20.);a=sm(t,.45,1.05);L_=[(5.2,-1.42),];o=ST[25][0];put(o,(5.2,-1.42,-.5-9*(1-sm(t,.35,.95))**2.2),(1.2*(1-sm(t,.35,.95)),0,.02),1.);o.children[0].hide_render=False;d=dict(FOOT.rest);d.update(root=(5.2,.50-.65*a,-.05*a),l_leg=(.95-.33*a,.02,0),l_knee=.72-.60*a,l_foot=-.05+.15*a,r_leg=(-.10-.30*a,.02,0),r_knee=.04+.2*a,head=(.16-.2*a,0,0));FOOT.pose(**d);attrs(FOOT,stoneh=2.2-2.6*sm(t,.10,.6),dust=1-.6*a,glow=1.8*(1-sm(t,.8,1.4)),crack=1.);chips((5.2,.4),t-.2,1.,.6,2.6);cam(mixv((10.4,-3.3,.75),(10.0,-3.3,1.0),t/2.),(4.9,-.75,1.45),42,.02,1.4,(5.2,-.7,1.2))
WK=[]
def s_final(t):
    global WK
    bridge(UP,t);walk(-17.5-1.45*t);attrs(HERO,**A0)
    if not WK: WK=[(OLD,1.75,-14.9,.25),(FOOT,-.15,-13.4,.7)]+[(P,.9+(-1)**i*(.45+.75*((i*7)%5)/4),-11.8+1.45*i+.5*((i*3)%4)/3,i*.37) for i,P in enumerate((NAMED['gtr'],NAMED['ring'],NAMED['suit'],*CR[:7]))];[o.__setattr__('hide_render',True) for o in PR]
    for P,x,y0,ph in WK:
        y=y0-1.45*t;q=-y/2.05+ph;s1=math.sin(pi*q);c1=math.cos(pi*q);P.pose(root=(x,y,-.05+.05*abs(c1)),lean=(.06,0,0),twist=.1*s1,head=(-.05,0,-.05*s1),l_leg=(.44*s1,.02,0),r_leg=(-.44*s1,.02,0),l_knee=.06+.6*max(0,c1)**1.5+.1*abs(s1),r_knee=.06+.6*max(0,-c1)**1.5+.1*abs(s1),l_arm=(-.42*s1,.10,0),r_arm=(.42*s1,.10,0),l_elb=.35,r_elb=.35);attrs(P,stoneh=-9,dust=.25,glow=0.)
    cam(mixv((3.6,-25.4,2.5),(4.6,-32.5,4.0),sm(t,-1.2,6)),mixv((.9,-16.5,3.0),(.8,-20,3.1),sm(t,-1,6)),36)
SHOTS=dict(foot=(2.8,s_foot),wide=(3.8,s_wide),suit=(2.6,s_suit),ring=(2.4,s_ring),gtr=(2.4,s_gtr),two=(5.6,s_two),oldf=(2.0,s_oldf),floor=(3.4,s_floor),creep=(3.4,s_creep),look=(2.6,s_look),step=(1.4,s_step),land=(2.2,s_land),bridge=(5.5,s_bridge),thaw=(2.3,s_thaw),foot2=(2.0,s_foot2),final=(5.5,s_final))
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(sys.argv[4]);c.use_denoising=True;c.max_bounces=4;c.volume_bounces=0;c.volume_biased=True;c.volume_step_rate=4;c.volume_max_steps=64;c.use_adaptive_sampling=True;c.adaptive_threshold=.08;r=S.render;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,int(sys.argv[3]);r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.compression=30;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';r.threads_mode='FIXED';r.threads=int(os.environ.get('TH',4))
OUT=sys.argv[1];X=sys.argv[5] if len(sys.argv)>5 else '0/1'
for n in (SHOTS if sys.argv[2]=='all' else sys.argv[2].split(',')):
    d,fn=SHOTS[n];os.makedirs(f'{OUT}/{n}',exist_ok=True)
    if X[:2]=='t=': F=[int(round(float(v)*24)) for v in X[2:].split(',')]
    else: a,b=map(int,X.split('/'));F=list(range(0,int(round(d*24)),2))[a::b]
    for f in F:
        p=f'{OUT}/{n}/{f:03d}.png'
        if os.path.exists(p): continue
        a=time.time();LL.energy=420;FILL.energy=2.4;attrs(HERO,**A0) if n in('foot','wide','suit','ring','gtr','two','oldf','floor') else None;attrs(OLD,stoneh=3.82,dust=1.,glow=.0) if n in('floor','creep','look','step','land') else None;fn(f/24);bpy.context.view_layer.update();r.filepath=p;bpy.ops.render.render(write_still=True);print('T',n,f,round(time.time()-a,1),flush=True)
