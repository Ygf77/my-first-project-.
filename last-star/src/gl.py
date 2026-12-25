# the worlds: textured relief + cards, real camera, 8 sub-frames of motion blur, her star as a light source.
# python gl.py NAME f0 f1 OUTDIR [scale%] [step]
import sys,os,cv2,numpy as np,moderngl;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cams import *
n,f0,f1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];sc=float(sys.argv[5])/100 if len(sys.argv)>5 else 1;step=int(sys.argv[6]) if len(sys.argv)>6 else 1
F=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'footage');w,h=int(W*sc)//2*2,int(H*sc)//2*2;NS=int(os.environ.get('NS','6'));MATTE=float(os.environ.get('MATTE','0'));   # MATTE=z: only what stands nearer than z, white on black, so the words can stand behind it
ARMF=os.environ.get('ARMF','')
c=moderngl.create_standalone_context(backend='egl');c.enable(moderngl.BLEND);c.gc_mode='auto'
# look per shot: exposure, light strength & reach of the star, glow size, streak, reflection, dust, dust colour
LOOK=dict(void=(1,0,1,1.0,.8,0,0),salt=(1.6,2.6,1.5,.40,.8,1,500),hands=(1.05,.25,1.2,.7,.75,0,900),face=(1.05,.10,1.4,.0,.55,0,600),forest=(1.75,2.6,1.6,.46,.7,1,1500),giants=(1.7,2.4,1.5,.46,.7,.8,900),whale=(1.45,1.6,1.3,.36,.6,0,900),stair=(1.15,1.2,1.0,.42,.65,0,900),release=(1.15,.8,1.6,1.0,.9,0,700),eye=(1.05,.2,.5,.40,.7,0,300),sky=(1.10,0,1,.75,.75,.9,500),arm=(1.1,0,1,1.0,.95,0,900))
EXP,LIT,REACH,GLOW,STREAK,REFL,DUST=LOOK[n]
VS='''#version 330
in vec3 p;in vec2 uv;uniform mat4 M;uniform vec3 off;uniform float rot;out vec2 t;out vec3 wp;
void main(){t=uv;float c=cos(rot),s=sin(rot);vec3 q=vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z)+off;wp=q;gl_Position=M*vec4(q,1);}'''
FS='''#version 330
in vec2 t;in vec3 wp;out vec4 o;uniform sampler2D im,fl;uniform float T,gain,fade,opaque,lit,reach,ripple,top;uniform vec3 star;uniform float matte;
float h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec2 n2(vec3 p){return vec2(n(p),n(p+vec3(37.,11.,5.)))-.5;}
void main(){vec3 g=texture(fl,t).rgb;vec2 u=t;if(g.r>.004) u+=n2(vec3(t*vec2(5.,3.2),T*.22))*g.r*.034;if(g.g>.004) u+=n2(vec3(t*vec2(9.,6.),T*.8))*g.g*.012;
 if(ripple>0.) u.x+=(n(vec3(t.x*3.,t.y*46.,T*2.2))-.5)*.16*ripple*(.25+t.y);
 vec4 a=texture(im,clamp(u,.0005,.9995));vec3 col=pow(a.rgb,vec3(2.2));float al=opaque>.5?1.:a.a;
 if(fade>0.) al*=pow(1.-t.y,1.3)*fade*(.75+.5*n(vec3(t.x*4.,t.y*60.,T*2.)));
 col*=1.-top*smoothstep(.48,.80,t.y);float d=length(wp-star);float L=lit/(1.+d*d/(reach*reach)*3.);col=col*gain*(vec3(1)+vec3(3.2,1.75,.62)*L)+vec3(.012,.006,.002)*L*(.4+.6*smoothstep(.0,.2,dot(col,vec3(.3,.5,.2))));
 if(al<.012) discard;if(matte>0.){float vz=1./gl_FragCoord.w;col=vec3(matte>900.?vz:step(vz,matte));}o=vec4(col,al);}'''
PV='''#version 330
in vec3 p;in vec4 a;uniform mat4 M;uniform float ph;out vec4 k;void main(){vec4 q=M*vec4(p,1);gl_Position=q;float z=max(q.w,.05);float s=a.w*ph/z;k=vec4(a.rgb,1);if(s<1.6){k.rgb*=s*s/2.56;s=1.6;}float coc=min(1.,abs(1./z-.33)*0.);gl_PointSize=min(s,60.);if(q.w<.12)k.rgb*=0.;}'''
PF='''#version 330
in vec4 k;out vec4 o;void main(){vec2 d=gl_PointCoord*2.-1.;float r=dot(d,d);if(r>1.)discard;o=vec4(k.rgb*exp(-r*2.6),0.);}'''
prog=c.program(vertex_shader=VS,fragment_shader=FS);pp=c.program(vertex_shader=PV,fragment_shader=PF);c.enable(moderngl.PROGRAM_POINT_SIZE)
def U(k,v):
    if k in prog: prog[k].value=v
def tex(p,ch):
    i=cv2.imread(f'{F}/{p}.png',-1)
    if ch==4 and i.shape[2]==3: i=np.dstack([i,np.full(i.shape[:2],255,'u1')])
    i=cv2.cvtColor(i[...,:ch],cv2.COLOR_BGRA2RGBA if ch==4 else cv2.COLOR_BGR2RGB)[::-1];t=c.texture((i.shape[1],i.shape[0]),ch,np.ascontiguousarray(i).tobytes(),alignment=1);t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=4;t.repeat_x=t.repeat_y=False;return t
def vao(X,uv,q):
    b=c.buffer(np.hstack([X,uv]).astype('f4').tobytes());return c.vertex_array(prog,[(b,'3f 2f','p','uv')],c.buffer(q.astype('i4').tobytes()))
def relief(z):
    z=cv2.resize(z,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);s=S[n];hh,wd=z.shape;ex=20;u=(np.arange(wd)+.5)/wd;v=(np.arange(hh)+.5)/hh;e=np.linspace(.6,.02,ex);u=np.r_[-e,u,1+e[::-1]];v=np.r_[-e,v,1+e[::-1]];Z=np.pad(z,ex,mode='edge');Uu,V=np.meshgrid(u,v)
    zz=zof(np.clip(Z,0,1),s['near'],s['far']);X=np.stack([(Uu-.5)*2*TX*zz,(.5-V)*2*TY*zz,zz],-1).reshape(-1,3);i=np.arange(Uu.size).reshape(Uu.shape);A,B_,C_,D=i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]
    return vao(X,np.stack([Uu,1-V],-1).reshape(-1,2),np.stack([A,B_,C_,A,C_,D],-1).reshape(-1))
OBJ=[]   # (vao, picture, flow, opaque, gain, fade, kind)
if n not in('void','arm'):
    s=S[n];K=0
    while os.path.exists(f'{F}/{n}_L{K}.png'): K+=1
    fl=tex(n+'_flow',3)
    for k in range(K-1,-1,-1): OBJ.append((relief(np.load(f'{F}/{n}_z{k}.npy')),tex(f'{n}_L{k}',4),fl,k==K-1,1,0,'whale' if n=='whale' and k==0 else ''))
    if 'girl' in s:
        P0,hh=foot(s);gt=tex(s['girl'][4],4);gf=tex(s['girl'][4]+'_flow',3);as_=gt.width/gt.height;ww=hh*as_;q=np.array([0,1,3,0,3,2])
        if s['girl'][5]:
            OBJ.append((vao(np.array([(-ww/2,0,0),(ww/2,0,0),(-ww/2,-hh,0),(ww/2,-hh,0)])+P0,np.array([(0,0),(1,0),(0,1),(1,1)]),q),gt,gf,False,1.6 if n=='sky' else 1.7,s['girl'][5],'refl'))   # mirrored in the water
        OBJ.append((vao(np.array([(-ww/2,0,0),(ww/2,0,0),(-ww/2,hh,0),(ww/2,hh,0)])+P0,np.array([(0,0),(1,0),(0,1),(1,1)]),q),gt,gf,False,2.6,0,'girl'))
fb=c.framebuffer([c.texture((w,h),4,dtype='f2')],c.depth_renderbuffer((w,h)))
NEAR_,FAR_=.05,300.
def mvp(P,R,j):
    V=np.eye(4);V[:3,:3]=R;V[:3,3]=-R@P;V[2]*=1   # forward = +z
    Pm=np.array([[1/TX,0,j[0]*2/w,0],[0,1/TY,j[1]*2/h,0],[0,0,(FAR_+NEAR_)/(FAR_-NEAR_),-2*FAR_*NEAR_/(FAR_-NEAR_)],[0,0,1,0]]);return (Pm@V).T.astype('f4').tobytes()
rng=np.random.default_rng(7)
def points(X,col,size):
    b=c.buffer(np.hstack([X,col,size[:,None]]).astype('f4').tobytes());v=c.vertex_array(pp,[(b,'3f 4f','p','a')]);v.render(moderngl.POINTS)
# --- opening: a sky you fly through, until it goes out
if n=='void':
    M_=30000;vp=np.stack([rng.uniform(-42,42,M_),rng.uniform(-26,26,M_),rng.uniform(2,95,M_)],1);keep=np.hypot(vp[:,0],vp[:,1])>.9+.02*vp[:,2];vp=vp[keep];M_=len(vp);band=np.exp(-((vp[:,1]-.35*vp[:,0]*.6)/7)**2);mag=rng.pareto(2.1,M_)*.35+.22;mag=np.minimum(mag,3.4)*(.5+band*1.5)
    tc=rng.uniform(0,1,M_);vc=np.stack([1-.45*tc,.80-.05*tc+0*tc,.55+.75*tc],1);tw=rng.uniform(0,6.28,M_);ts=rng.uniform(2,7,M_);out_t=2.95+1.75*(1-np.clip(np.hypot(vp[:,0]/vp[:,2],vp[:,1]/vp[:,2])/.75,0,1))+rng.uniform(-.16,.16,M_)
    yy,xx=np.mgrid[0:h//4,0:w//4].astype('f4')
    def fbm(seed):
        o=np.zeros((h//4,w//4),'f4');r=np.random.default_rng(seed)
        for k in range(1,6): o+=cv2.resize(r.random((2**k+2,int(2**k*1.8)+2)).astype('f4'),(w//4,h//4),interpolation=cv2.INTER_CUBIC)/2**k
        return o
    n1,n2_=fbm(3),fbm(4);bd=np.exp(-((yy/(h/4)-.5+.32*(xx/(w/4)-.5)+(n1-.95)*.25)/.17)**2);NEB=np.dstack([bd*(n1**3)*.17+.006*n2_**2,bd*(n1**3)*.085+.006*n2_**2,bd*(n2_**2.2)*.17+.022*n2_**2])
def void_cam(t):
    k=ss(4.75,6.0,t);P=np.array([.5*np.sin(t*.35),.2*np.cos(t*.3)-.2-2.4*k*0,t*1.55]);a=np.radians(7*np.sin(t*.28)-2);r=np.array([np.cos(a),np.sin(a),0]);u=np.array([-np.sin(a),np.cos(a),0]);return P,np.array([r,u,[0,0,1.]])
def void_star(t):
    P,R=void_cam(t);e=ss(4.7,5.9,t);return P+R[2]*(26-15*ss(3.6,5.0,t)-3*e)+R[1]*(.9-1.0*e*1.0+0)*1.0
def view(t):
    if n=='void': return void_cam(t)
    return cam(n,t)
def star_at(t): return void_star(t) if n=='void' else starpos(n,t)
DN=int(DUST);dp=rng.uniform(-1,1,(DN,3));dv=rng.normal(0,1,(DN,3));ds=rng.pareto(2.5,DN)*.006+.0035
def blurs(x):   # bloom pyramid
    o=np.zeros_like(x);s=x
    for k,wt in((2,.34),(4,.26),(8,.22),(16,.18),(32,.14)):
        s=cv2.resize(x if k==2 else s,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(s,(0,0),2.4);o+=wt*cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
    return o
YY,XX=np.mgrid[0:h,0:w].astype('f4')
def flare(img,x,y,I,size,streak):
    if I<=.002 or not(-w*.6<x<w*1.6 and -h*.8<y<h*1.8): return
    dx,dy=(XX-x)/h,(YY-y)/h;r2=dx*dx+dy*dy;r=np.sqrt(r2)+1e-5;z=size
    core=np.exp(-r2/(.0085*z)**2)*7.;halo=.030*z*z/(r2+(.030*z)**2)*np.exp(-r/(.30*z+.03))*.42;wide=np.exp(-r/(.24*z+.01))*.085*min(1,z+.15)
    st=np.exp(-np.abs(dy)/(.0016+.0012*z))*np.exp(-np.abs(dx)/(.42*streak+.02))*.85*streak;st2=np.exp(-np.abs(dy)/.010)*np.exp(-np.abs(dx)/(.25*streak+.02))*.10*streak
    sp=0
    for a in(.42,.42+np.pi/2,1.2,1.2+np.pi/2): u,v=dx*np.cos(a)+dy*np.sin(a),-dx*np.sin(a)+dy*np.cos(a);sp=sp+np.exp(-np.abs(v)/(.0011+.0006*z))*np.exp(-np.abs(u)/(.055*z))*.7
    ring=np.exp(-((r-.33*z**.5)/.012)**2)*.012
    img[...,0]+=I*(core+halo*1.0+wide+sp+st*.80+st2*.7+ring*1.2);img[...,1]+=I*(core*.86+halo*.50+wide*.44+sp*.76+st*.72+st2*.55+ring*.7);img[...,2]+=I*(core*.55+halo*.16+wide*.12+sp*.42+st*.88+st2*.8+ring*1.2)
os.makedirs(out,exist_ok=True)
MREF=os.environ.get('MREF','');PREF=view(world(n,int(MREF)/FPS))[0] if MREF else 0   # MATTE is the distance at frame MREF; the words stand still while the camera moves
for f in range(f0,f1+1,step):
    op=f'{out}/{f:05d}.jpg'
    if os.path.exists(op): continue
    T=world(n,f/FPS);RATE=(world(n,1.)-world(n,0.));fb.use();c.viewport=(0,0,w,h);acc=np.zeros((h,w,3),'f4')
    for k in range(NS):
        tt=T+((k+.5)/NS-.5)*.55*RATE/FPS;P,R=view(tt);j=(rng.uniform(-.5,.5),rng.uniform(-.5,.5));m=mvp(P,R,j);SP=star_at(tt);fl_=1+.10*np.sin(tt*9.3)+.06*np.sin(tt*23.1)
        fb.clear(0,0,0,1);c.enable(moderngl.DEPTH_TEST);c.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA
        if OBJ:
            prog['M'].write(m);U('star',tuple(SP));U('T',tt);U('im',0);U('fl',1);U('lit',LIT*fl_);U('reach',REACH)
            for v,im,fw,opq,g,fd,kind in OBJ:
                im.use(0);fw.use(1);U('opaque',float(opq));U('gain',g);U('fade',fd);U('ripple',1. if kind=='refl' else 0.);ts_=tt-S[n]['t'][0]
                U('off',(-.75+ts_*.19,.10+.05*np.sin(ts_*.9),0) if kind=='whale' else (0,0,0));U('rot',.018*np.sin(ts_*.9+.8) if kind=='whale' else 0.);(c.disable(moderngl.DEPTH_TEST) if kind=='refl' else c.enable(moderngl.DEPTH_TEST));U('lit',LIT*fl_*(.42 if kind in('girl','refl') else 1));U('top',0.);U('matte',MATTE if MATTE>900 or not MREF else MATTE-float((P-PREF)@R[2]));v.render() if not(MATTE and kind=='refl') else None
        if MATTE: a=np.frombuffer(fb.read(components=3,dtype='f2'),'f2').reshape(h,w,3)[::-1];acc+=np.nan_to_num(a)/NS;continue
        c.blend_func=moderngl.ONE,moderngl.ONE;fb.depth_mask=False;pp['M'].write(m);pp['ph'].value=h/(2*TY)
        if n=='void':
            g=1-ss(-.13,.13,tt-out_t);fl2=1+1.6*np.exp(-((tt-out_t+.10)/.06)**2);b=mag*(.8+.35*np.sin(tw+ts*tt))*g*fl2;points(vp,vc*b[:,None]*1.5,.030+.028*mag)
        if DN:   # dust, carried by slow air; wraps around the camera
            base=P*1. ;box=np.array([4.2,2.6,4.2]);X=(dp*box+np.stack([.10*tt*np.ones(DN),.05*tt+.05*np.sin(tt*.7+dv[:,1]*3),0*ds],1)+.06*np.sin(tt*.6+dv*3)-base+box)%(2*box)-box+base+R[2]*2.5;dd=np.linalg.norm(X-SP,axis=1);zc=(X-P)@R[2]
            near=1/(1+(dd/.9)**2);tw_=.6+.4*np.sin(tt*3*np.abs(dv[:,0])+dv[:,2]*9);amb=.05 if n not in('forest',) else .09
            col=(np.array([1.,.55,.18])*near[:,None]*2.2+np.array([.35,.65,.8])*amb)*tw_[:,None]*np.clip(zc-.25,0,1)[:,None];col*=np.clip(.006/np.maximum(ds/np.maximum(zc,.2),1e-4),0,1)[:,None];points(X,col,ds*(1+1.2*np.clip(1.4-zc,0,2)))
        fb.depth_mask=True;a=np.frombuffer(fb.read(components=3,dtype='f2'),'f2').reshape(h,w,3)[::-1];acc+=np.clip(np.nan_to_num(a,nan=0.,posinf=40.,neginf=0.),0,40)/NS
    if MATTE: (np.save(op[:-4]+'.npy',acc[...,0]) if MATTE>900 else cv2.imwrite(op,np.clip(acc[...,0]*255,0,255).astype('u1')));continue
    P,R=view(T);SP=star_at(T);x,y,z=project(P,R,SP);x*=w/W;y*=h/H;I=1+.08*np.sin(T*9.3)+.05*np.sin(T*23.1);gl=GLOW
    if n=='arm':
        g=cv2.imread(f'{ARMF}/{round(T*FPS):05d}.png');g=cv2.resize(g,(w,h),interpolation=cv2.INTER_LANCZOS4)[...,::-1].astype('f4')/255;lin=np.clip(g,0,1)**2.2;xi,yi=int(np.clip(x,8,w-9)),int(np.clip(y,8,h-9));occ=np.clip((lin[yi-6:yi+7,xi-6:xi+7].mean()-.15)/.6,0,1)
        mask=np.clip(1-lin.sum(2)*26,0,1)[...,None];sr=np.random.default_rng(3);D=sr.normal(size=(5000,3));D/=np.linalg.norm(D,axis=1)[:,None];sx,sy,sz=project(np.zeros(3),R,D*50);o=(sz>1)&(sx>0)&(sx<W-2)&(sy>0)&(sy<H-2);L=np.zeros((h,w),'f4');lit=.15+1.6*ss(46.45,47.0,T);np.add.at(L,((sy[o]*h/H).astype(int),(sx[o]*w/W).astype(int)),(sr.pareto(2,5000)[o]*.8+.2)*lit);L=cv2.GaussianBlur(L,(0,0),.9)*3.5
        acc=lin*1.25+acc+mask*L[...,None]*np.array([.8,.9,1.1],'f4');hit=np.exp(-max(0,T-46.5)*2.4)*(T>=46.5);I*=.25+.75*occ+2.6*hit;gl=.75+.5*hit
    acc*=EXP
    if n not in('void','arm'):
        s=S[n];a,b=s['t'];e=np.exp(-((T-a)/.20)**2)+np.exp(-((T-b)/.24)**2);gl*=1+.9*e*(n not in('face','eye','hands','sky'));I*=1+(1.6*e if n not in('face','eye') else .5*e)
        if n=='sky': I*=.9
        if n=='face': gl=.55;I*=.28
        if n=='eye': I*=.55
        zz=(3.2 if n not in('salt',) else 7.)/max(.6,z);gl*=np.clip(zz,.45,2.2)**.55
        if REFL and z>0:   # its light on the water
            if 'girl' in s and n!='sky': pf,hf=foot(s);mir=SP.copy();mir[1]=2*pf[1]-SP[1]
            else: mir=SP*[1,-1,1]+[0,2*zof(.03,s['near'],s['far'])*(.5-.60)*2*TY,0]
            mx,my,_=project(P,R,mir);mx*=w/W;my*=h/H;fy=project(P,R,foot(s)[0])[1]*h/H;q=(YY-fy)/max(20*sc,my-fy);lq=np.log(np.clip(q,0,9)+.12);W1=np.sin(lq*47+T*5.3)+np.sin(lq*83-T*6.7+1.3)+np.sin(lq*131+T*9.1);W2=np.sin(lq*61-T*4.1+(XX-mx)/h*60)+np.sin(lq*109+T*7.7-(XX-mx)/h*90);wob=W1*.0028*np.clip(q,0,3);dxm=(XX-mx)/h-wob
            col=np.exp(-(dxm/(.006+.010*np.clip(q,0,3)))**2)*np.clip(q*3,0,1)*np.exp(-((q-1)/.75)**2)*np.clip(.45+.30*W1*.7+.22*W2,0.03,1.4);sh=np.exp(-np.abs(dxm)/.16)*np.exp(-np.clip(q,0,9)/1.1)*(q>0)*np.clip(q*4,0,1)*.022*(1+.4*W2)
            for ch,v in enumerate((1,.62,.24)): acc[...,ch]+=(col*.75+sh)*v*REFL*I*(.4 if n=='sky' else 1)
    if n=='void':
        nb=cv2.resize(NEB.astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC);R0=np.hypot((XX-w/2)/h,(YY-h/2)/h)/.75;g=1-ss(-.35,.35,T-(2.95+1.75*(1-np.clip(R0,0,1))));acc+=nb*g[...,None]*ss(0,.6,T);I*=.05+.35*ss(3.4,4.9,T)+1.3*ss(5.1,5.9,T);gl=.30+.80*ss(4.6,5.9,T)
        e=ss(5.0,5.7,T)*(1-ss(5.85,6.05,T)*.3)
        if e>0: tl=np.clip((y-YY)/(h*.75*e),0,1);tr=(YY<y)*(1-tl)**2.2*np.exp(-np.abs(XX-x-(y-YY)*.06)/(h*(.0012+.004*(1-tl))));acc+=tr[...,None]*np.array([1.,.72,.42],'f4')*1.4*e
    if z>0: flare(acc,x,y,I,max(gl,.05),STREAK)
    if n=='sky':   # shooting stars answer
        for t0,x0,y0,dx,dy in((53.1,.20,.10,.24,.13),(54.6,.86,.07,-.25,.16),(55.05,.62,.03,.17,.10),(56.7,.35,.05,-.18,.13),(57.4,.70,.14,.20,.09),(58.2,.12,.16,.22,.10)):
            k=(T-t0)/.75
            if 0<k<1.35:
                hx,hy=(x0+dx*k)*w,(y0+dy*k)*h;L=np.hypot(dx*w,dy*h);ux,uy=dx*w/L,dy*h/L;al=(hx-XX)*ux+(hy-YY)*uy;pr=np.abs((XX-hx)*uy-(YY-hy)*ux);tr=(al>0)*np.exp(-al/(L*.30))*np.exp(-(pr/(1.5*sc+.4))**2)*np.sin(np.pi*min(1,k/1.35))*1.8;acc+=tr[...,None]*np.array([.85,.93,1.],'f4')
    assert np.isfinite(acc).all(),(n,f)
    lum=np.maximum(acc-.55,0);acc=acc+blurs(np.minimum(lum,6))*.42;acc=np.where(acc>.62,.62+.38*(1-np.exp(-(acc-.62)/.38*.8)),acc)   # soft shoulder
    o=np.clip(acc,0,1)**(1/2.2)*255+rng.uniform(-.5,.5,(h,w,1));cv2.imwrite(op,np.clip(o,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
