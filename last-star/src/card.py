# end card: the star stays when the sky goes, comes down, and becomes the dot of the i. python card.py OUTDIR
import sys,os,cv2,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cams import *
out=sys.argv[1];step=int(sys.argv[2]) if len(sys.argv)>2 else 1;os.makedirs(out,exist_ok=True);A,B=1530,1719;DOT=np.array([1072.,456.]);w,h=W,H
YY,XX=np.mgrid[0:h,0:w].astype('f4');rng=np.random.default_rng(5);ND=420
def sky(t): t=min(t,52.4);q=world('sky',t);return np.array(project(*cam('sky',q),starpos('sky',q))[:2],float)-[960,540]
def path(t):
    p0=sky(t)*1.016+[960,540];e=ss(52.45,54.0,t);e=e*e*(3-2*e)*.35+e*.65;return p0*(1-e)+DOT*e+np.array([250*np.sin(np.pi*e)*(1-e*.35),0])
# sparks shed along the way
bt=rng.uniform(52.6,54.25,ND);bv=rng.normal(0,1,(ND,2))*[34,26]+[0,14];lf=rng.uniform(.5,1.9,ND);bs=rng.pareto(2.4,ND)*.5+.6;bp=np.array([path(t) for t in bt])
def flare(img,x,y,I,z,st_):
    dx,dy=(XX-x)/h,(YY-y)/h;r2=dx*dx+dy*dy;r=np.sqrt(r2)+1e-5
    core=np.exp(-r2/(.0085*z)**2)*7.;halo=.030*z*z/(r2+(.030*z)**2)*np.exp(-r/(.30*z+.03))*.42;wide=np.exp(-r/(.24*z+.01))*.085*min(1,z+.15);st=np.exp(-np.abs(dy)/(.0016+.0012*z))*np.exp(-np.abs(dx)/(.42*st_+.02))*.85*st_;sp=0
    for a in(.42,.42+np.pi/2,1.2,1.2+np.pi/2): u,v=dx*np.cos(a)+dy*np.sin(a),-dx*np.sin(a)+dy*np.cos(a);sp=sp+np.exp(-np.abs(v)/(.0011+.0006*z))*np.exp(-np.abs(u)/(.055*z))*.7
    for c,(a,b,d,e,f) in enumerate(((1,1,1,1,.8),(.86,.5,.44,.76,.72),(.55,.16,.12,.42,.88))): img[...,c]+=I*(core*a+halo*b+wide*d+sp*e+st*f)
for f in range(A,B+1,step):
    op=f'{out}/{f:05d}.jpg'
    if os.path.exists(op): continue
    t=f/FPS;img=np.zeros((h,w,3),'f4');I=ss(51.3,52.3,t)*(1+.08*np.sin(t*9.3)+.05*np.sin(t*23.1));go=1-ss(56.35,57.15,t);land=np.exp(-max(0,t-53.93)*3.2)*ss(53.80,53.95,t)
    age=t-bt;k=np.clip(age/lf,0,1);on=(age>0)&(k<1);P=bp+bv*age[:,None]*np.exp(-k)[:,None]+np.stack([0*age,18*np.maximum(age,0)**2],1)
    for i in np.where(on)[0]:
        s=bs[i]*1.5;x,y=P[i];x0,y0=int(x)-9,int(y)-9
        if 0<=x0<w-19 and 0<=y0<h-19: g=np.exp(-((XX[y0:y0+19,x0:x0+19]-x)**2+(YY[y0:y0+19,x0:x0+19]-y)**2)/(2*s*s))*(1-k[i])**1.4*go*(.7+.5*np.sin(t*20+i));img[y0:y0+19,x0:x0+19]+=g[...,None]*np.array([1.,.62,.26])*1.1
    n=6
    for j in range(n):   # motion blur of the falling star
        x,y=path(t+((j+.5)/n-.5)*.6/FPS);z=.70-.38*ss(52.6,54.0,t)+.38*land
        if I*go>.003: flare(img,x,y,I*go/n*(1+1.1*land),max(.05,z*(.35+.65*go)),(.75-.25*ss(52.6,54,t)+.9*land)*(.2+.8*go))
    lum=np.maximum(img-.55,0);bl=sum(wt*cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(lum,6),(w//q,h//q),interpolation=cv2.INTER_AREA),(0,0),2.4),(w,h),interpolation=cv2.INTER_CUBIC) for q,wt in((4,.4),(16,.3)))
    img=img+bl*.42;img=np.where(img>.62,.62+.38*(1-np.exp(-(img-.62)/.38*.8)),img);cv2.imwrite(op,np.clip(np.clip(img,0,1)**(1/2.2)*255+rng.uniform(-.5,.5,(h,w,1))*(img.sum(2,keepdims=True)>.002),0,255).astype('u1')[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
