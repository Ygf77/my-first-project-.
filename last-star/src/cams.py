# one description of every shot, shared by Blender (pictures) and light.py (stars, dust, flares)
import numpy as np
from scipy.interpolate import CubicSpline
FPS=30;W,H=1920,1080;HF=np.radians(50);TX=np.tan(HF/2);TY=TX*9/16
def zof(d,near,far): return 1/(1/far+d*(1/near-1/far))
# start,end: seconds in the film (they overlap: cross-fades). near/far: depth range. star: (u,v,disparity) of her star in the still.
# key: t(0..1), camera x,y,z(forward), aim-at-star weight, roll in degrees
S=dict(
 salt   =dict(t=(5.6,11.0), girl=(.500,.560,None,.125,'girl',.55), near=3.0,far=26,star=(.501,.452,.16),key=[(0,0,1.0,1.2,.5,0,0),(.4,-.55,.55,4.2,.4,-.6,0),(.8,-.1,.1,7.0,.8,0,0),(1,0,0,8.6,1,0,0)]),
 hands  =dict(t=(10.6,14.0),near=3.0,far=9, star=(.4985,.334,.06),key=[(0,.1,.35,2.6,1,3,0),(.45,-.42,-.1,.9,.55,0,0),(.8,.12,.1,.9,.6,-1.5,0),(1,.18,.18,1.6,1,-2,0)]),
 face   =dict(t=(13.5,18.4),near=3.0,far=9, star=(.496,.955,.99),key=[(0,-.42,.12,.75,.12,-2.5,0),(.5,.0,.05,.42,.06,0,0),(.85,.34,.05,.55,.06,1,0),(1,.40,.1,.95,.10,1.5,0)]),
 forest =dict(t=(17.9,23.0), girl=(.500,.690,None,.185,'girl',.40),near=3.0,far=24,star=(.5,.5,.2),key=[(0,-.55,.45,.2,.1,2,0),(.45,.35,.12,1.6,.2,-.8,0),(.85,.05,.05,3.4,.6,0,0),(1,0,.0,4.4,1,0,0)]),
 giants =dict(t=(22.5,27.6), girl=(.468,.885,None,.125,'girl',.45),near=4.6,far=34,star=(.46,.7,.3),key=[(0,.24,-.12,1.9,.70,1.6,.1),(.4,.10,-.16,1.7,.45,.5,.1),(.8,-.10,-.06,1.3,.42,-.8,.1),(1,-.12,-.02,1.15,.42,-1.2,.1)]),
 whale  =dict(t=(27.0,33.6),near=3.2,far=24,star=(.547,.711,.40),key=[(0,.55,-.12,.45,.0,2.2,.3),(.35,.25,-.10,.55,.0,.8,-.2),(.75,-.30,-.05,.9,.10,-1,-.8),(1,-.22,-.14,1.45,.42,-1.5,-.4)]),
 stair  =dict(t=(33.0,38.1), girl=(.500,.735,None,.17,'girl',0),near=2.4,far=26,star=(.4865,.758,.50),key=[(0,-.10,-.5,1.1,.62,-2.5,0),(.4,-.16,-.32,.75,.18,1,3),(.8,.05,-.1,.45,.02,0,5),(1,.03,.0,.75,.0,0,8)]),
 release=dict(t=(37.6,41.6),near=3.0,far=22,star=(.506,.162,.86),key=[(0,.55,-.45,.75,.1,-3,1),(.45,.12,-.2,.3,.05,0,1),(.72,-.05,-.1,.2,.05,1,4),(1,-.05,.1,.5,.0,1.5,13)]),
 eye    =dict(t=(47.6,51.6),near=3.0,far=4.2,star=(0.554,0.464,.2),key=[(0,.12,0,1.9,1,-4,0),(.5,.02,0,.95,.8,-1,0),(1,0,0,2.75,1,2,0)]),
 sky    =dict(t=(51.0,60.0), girl=(.510,.548,None,.135,'girl_up',.55),near=3.0,far=26,star=(.512,.50,.36),key=[(0,0,.0,3.6,.38,0,0),(.3,0,.0,2.0,.16,0,0),(.7,0,.12,.85,.03,0,0),(1,0,.2,.5,.0,0,0)]))
def foot(s):   # where she stands, and one unit of her height
    u,v,d,h,_,_=s['girl'];z=zof(d,s['near'],s['far']);return np.array([(u-.5)*2*TX*z,(.5-v)*2*TY*z,z]),h*2*TY*z
S['arm']=dict(t=(41.0,48.2),near=1,far=50,star=(.5,.5,.5))
ARM=np.array([(0,1.5,-3.2,-13.5,1.0,-14),(.22,-3.6,-1.2,-9.2,1,-6),(.5,-2.2,1.5,-5.2,1,5),(.74,.55,.35,-3.35,1,0),(.80,.35,.2,-3.6,1,0),(1,0,.1,-9.5,1,3)],float)
def star3(s,uv=None):
    if s is S['arm']: return np.zeros(3)
    if s is S['sky'] and uv is None: uv=(.520,.163,.03)   # it is back where it belongs
    if 'girl' in s and uv is None: p,h=foot(s);return p+np.array([(-.215 if s['girl'][4]=='girl' else .1)*h,(.845 if s['girl'][4]=='girl' else 1.13)*h,-.03])   # over her raised hand
    u,v,d=uv or s['star'];z=zof(d,s['near'],s['far']);return np.array([(u-.5)*2*TX*z,(.5-v)*2*TY*z,z])
def cam(name,sec):
    "camera position (x right, y up, z forward) and 3x3 rows right/up/forward, at film time sec"
    s=S[name];a,b=s['t'];x=(sec-a)/(b-a)
    if name=='arm':
        p=np.array([CubicSpline(ARM[:,0],ARM[:,i],bc_type='natural')(x) for i in range(1,6)]);P=p[:3];f=-P/np.linalg.norm(P);r=np.cross([0,1,0],f);r/=np.linalg.norm(r);u=np.cross(f,r);c,q=np.cos(np.radians(p[4])),np.sin(np.radians(p[4]));return P,np.array([r*c+u*q,u*c-r*q,f])
    k=np.array(s['key'],float)
    p=np.array([CubicSpline(k[:,0],k[:,i],bc_type='natural')(x) for i in range(1,7)]);P=p[:3]
    far=np.array([0,0,s['far']*.6]);A=star3(s);aim=(A-P)/np.linalg.norm(A-P)*p[3]+(far-P*[1,1,0])/np.linalg.norm(far-P*[1,1,0])*(1-p[3])
    f=aim/np.linalg.norm(aim);a=np.radians(p[5]);h=np.hypot(f[0],f[2]);e=np.arctan2(f[1],h)+a;f=np.array([f[0]/h*np.cos(e),np.sin(e),f[2]/h*np.cos(e)]);r=np.cross([0,1,0],f);r/=np.linalg.norm(r);u=np.cross(f,r);c,q=np.cos(np.radians(p[4])),np.sin(np.radians(p[4]))
    return P,np.array([r*c+u*q,u*c-r*q,f])
# the edit: film frames each shot covers, and how fast its world runs (cameras, stars, water are all timed in world seconds S[n]['t'])
VOID=(0,6.0);EDIT=dict(void=(0,141),salt=(129,254),hands=(241,323),face=(307,412),forest=(398,502),giants=(488,603))
for _n in('whale','stair','release','arm','eye','sky'): EDIT[_n]=tuple(round(x*FPS)-225 for x in S[_n]['t'])
def world(n,sec):   # film time -> the shot's own time
    a,b=EDIT[n];t=VOID if n=='void' else S[n]['t'];return t[0]+(sec-a/FPS)*(t[1]-t[0])*FPS/(b-a)
import os
FT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'footage')
def ground(n,u,v):   # disparity of the surface she stands on
    k=0
    while os.path.exists(f'{FT}/{n}_z{k+1}.npy') and n!='stair': k+=1
    z=np.load(f'{FT}/{n}_z{k}.npy');v=np.clip(np.asarray(v)*270,0,269).astype(int);return np.clip(z[v,int(u*480)],0,1)
for _n,_s in S.items():
    if 'girl' in _s and os.path.exists(FT+f'/{_n}_z0.npy'): g=_s['girl'];_s['girl']=g[:2]+(float(ground(_n,g[0],g[1]))+(.02 if _n=='stair' else .004),)+g[3:]
def project(P,R,X):
    q=(X-P)@R.T;z=q[...,2];zz=np.where(z>1e-3,z,1e-3);return (.5+q[...,0]/zz/2/TX)*W,(.5-q[...,1]/zz/2/TY)*H,z

def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def starpos(n,t):
    s=S[n];a,b=s['t'];x=(t-a)/(b-a);p=star3(s).astype(float)
    if n=='release':   # she lets go and it climbs until it fills the view
        P,R=cam(n,b);q=P+R[2]*9.;e=ss(.18,1.,x)**1.6;p=p*(1-e)+q*e+np.array([.35*np.sin(np.pi*e),0,0])
    elif n in('hands',): p=p+np.array([0,.03*np.sin(t*2.4),0])
    return p
