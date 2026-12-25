"""The 3D under the film: the bare mesh and the unlit render of a shot. python bts3d.py SHOT f0 f1 OUT  (film frames; ARMF, ARMM for the machine)"""
import sys,os,runpy,cv2,numpy as np,moderngl
HERE=os.path.dirname(os.path.abspath(__file__));n,f0,f1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sys.argv=['gl.py',n,'1','0',out,'150'];G=runpy.run_path(HERE+'/gl.py');c,w,h,fb,prog,U,S=[G[k] for k in('c','w','h','fb','prog','U','S')];F=G['F'];o2=(w//2,h//2)
for k in('wire','raw'): os.makedirs(f'{out}/{k}',exist_ok=True)
LP=c.program(vertex_shader='''#version 330
in vec3 p;in vec2 uv;uniform mat4 M;uniform vec3 off;uniform float rot;out vec2 t;out float z;
void main(){t=uv;float a=cos(rot),s=sin(rot);vec3 q=vec3(p.x*a-p.y*s,p.x*s+p.y*a,p.z)+off;gl_Position=M*vec4(q,1);z=gl_Position.w;}''',fragment_shader='''#version 330
in vec2 t;in float z;out vec4 o;uniform sampler2D im;uniform vec3 cn,cf;uniform vec2 zr;uniform float mask;
void main(){vec4 a=vec4(1);if(mask>.5){a=texture(im,clamp(t,0.,1.));if(a.a<.35)discard;}float k=clamp((1./z-1./zr.y)/(1./zr.x-1./zr.y),0.,1.);float l=dot(a.rgb,vec3(.3,.5,.2));o=vec4(mix(cf,cn,k)*(mask>.5?.35+1.5*l:1.),1);}''')
def lines(X,uv,e): return c.vertex_array(LP,[(c.buffer(np.hstack([X,uv]).astype('f4').tobytes()),'3f 2f','p','uv')],c.buffer(e.astype('i4').tobytes()))
def grid(X,uv,hh,wd,st):
    i=np.arange(hh*wd).reshape(hh,wd);return lines(X,uv,np.r_[np.stack([i[::st,:-1],i[::st,1:]],-1).reshape(-1,2),np.stack([i[:-1,::st],i[1:,::st]],-1).reshape(-1,2)])
CY,BL=np.array([.45,1.,.98]),np.array([.07,.20,.42]);RD=np.array([1.,.36,.26]);WR=[]
if n!='arm':
    s=S[n];K=sum(1 for q in G['OBJ'] if q[6]in('','whale'))
    for k in range(K-1,-1,-1):   # same surface as gl.relief
        z=cv2.resize(np.load(f'{F}/{n}_z{k}.npy'),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);hh,wd=z.shape;ex=20;u=(np.arange(wd)+.5)/wd;v=(np.arange(hh)+.5)/hh;e=np.linspace(.6,.02,ex);u=np.r_[-e,u,1+e[::-1]];v=np.r_[-e,v,1+e[::-1]];Z=np.pad(z,ex,mode='edge');Uu,V=np.meshgrid(u,v);zz=G['zof'](np.clip(Z,0,1),s['near'],s['far'])
        WR.append((grid(np.stack([(Uu-.5)*2*G['TX']*zz,(.5-V)*2*G['TY']*zz,zz],-1).reshape(-1,3),np.stack([Uu,1-V],-1).reshape(-1,2),*Uu.shape,2),CY,BL))
    if 'girl' in s:
        P0,H=G['foot'](s);gt=[q for q in G['OBJ'] if q[6]=='girl'][0][1];W_=H*gt.width/gt.height;a,b=np.meshgrid(np.linspace(0,1,21),np.linspace(0,1,33));g=grid(np.stack([(a-.5)*W_,b*H,0*a],-1).reshape(-1,3)+P0,np.stack([a,b],-1).reshape(-1,2),33,21,1)
        for q in G['OBJ']:
            if q[6]=='girl': WR.append((g,RD,RD*.8))
        OB=[q for q in G['OBJ'] if q[6]!='refl']
    else: OB=G['OBJ']
else: MM=np.load(os.environ['ARMM'])
def read(): return np.frombuffer(fb.read(components=3,dtype='f2'),'f2').reshape(h,w,3)[::-1].astype('f4')
def glow(a): return a+.55*cv2.GaussianBlur(a,(0,0),3)+.35*cv2.GaussianBlur(a,(0,0),14)
c.line_width=2.;prev=None
for f in range(f0,f1+1):
    if os.path.exists(f'{out}/raw/{f:05d}.jpg'): continue
    T=G['world'](n,f/30);P,R=G['view'](T);m=G['mvp'](P,R,(0,0));SP=G['star_at'](T);fb.use();c.viewport=(0,0,w,h);c.enable(moderngl.DEPTH_TEST)
    def place(kind,ts):
        return (tuple((-.75+ts*.19,.10+.05*np.sin(ts*.9),0)) if kind=='whale' else (0,0,0)),(.018*np.sin(ts*.9+.8) if kind=='whale' else 0.)
    if n!='arm':
        raw=None
        for ps in(0,1):   # 0: textures only. 1: hidden-line mesh
            fb.clear(0,0,0,1);c.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA;prog['M'].write(m);LP['M'].write(m)
            for k,q in enumerate(OB):
                v,im,fw,opq,g,fd,kind=q;of,ro=place(kind,T-S[n]['t'][0]);im.use(0);fw.use(1);U('star',tuple(SP));U('T',T);U('im',0);U('fl',1);U('reach',1.);U('lit',0.);U('opaque',float(opq));U('gain',1. if ps==0 else 0.);U('fade',0.);U('ripple',0.);U('top',0.);U('matte',0.);U('off',of);U('rot',ro)
                c.polygon_offset=(1.5,1.5);v.render();c.polygon_offset=(0,0)
                if ps: L,cn,cf=WR[k];LP['off'].value=of;LP['rot'].value=ro;LP['cn'].value=tuple(cn);LP['cf'].value=tuple(cf);LP['zr'].value=(S[n]['near']*.55,S[n]['far']*.9);LP['mask'].value=1.;L.render(moderngl.LINES)
            a=read()
            if ps==0: raw=np.clip(a*1.15,0,1)**(1/2.2)
            else: wire=a
    else:
        i=round(T*30);D=MM;mt=D['m'][min(i-int(D['f0']),len(D['m'])-1)][D['o']];X=np.einsum('nij,nj->ni',mt[:,:3,:3],D['v'])+mt[:,:3,3];X[:,2]*=-1;uv=np.zeros((len(X),2));fb.clear(0,0,0,1);LP['M'].write(m);LP['off'].value=(0,0,0);LP['rot'].value=0.;LP['mask'].value=0.;LP['zr'].value=(1.2,22.);LP['cn'].value=LP['cf'].value=(0,0,0)
        c.polygon_offset=(1.5,1.5);lines(X,uv,D['t']).render(moderngl.TRIANGLES);c.polygon_offset=(0,0);LP['cn'].value=(1.,.80,.42);LP['cf'].value=(.16,.22,.42);lines(X,uv,D['e']).render(moderngl.LINES);wire=read();raw=cv2.imread(f"{os.environ['ARMF']}/{i:05d}.png")[...,::-1].astype('f4')/255;raw=cv2.resize(raw,(w,h),interpolation=cv2.INTER_CUBIC)
    x,y,z=G['project'](P,R,SP);x*=w/1920;y*=h/1080
    if n=='sky' or n!='eye':   # the star is only a point and a light here
        L=np.zeros((h,w),'f4')
        if z>.1:
            r=float(np.clip(150/z,26,70))*w/1920;q=lambda a:(int(round(a[0]*16)),int(round(a[1]*16)))
            for rr in(r,r*.35): cv2.circle(L,q((x,y)),int(rr*16),1.,2,cv2.LINE_AA,4)
            for a in range(12): d=np.array([np.cos(a*np.pi/6),np.sin(a*np.pi/6)]);cv2.line(L,q((x,y)+d*r*1.2),q((x,y)+d*r*1.55),1.,2,cv2.LINE_AA,4)
        wire=wire+L[...,None]*np.array([1.,.78,.30],'f4')
    wire=np.clip(glow(wire*1.25),0,1)**(1/1.6)+np.array([.030,.038,.055])*1.
    for k,a in(('wire',wire),('raw',raw)): cv2.imwrite(f'{out}/{k}/{f:05d}.jpg',np.clip(cv2.resize(a,o2,interpolation=cv2.INTER_AREA)*255,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95])
