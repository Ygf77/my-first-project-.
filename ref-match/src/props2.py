import numpy as np,cv2
r=np.random.default_rng(11);O='t2/'
def noise(h,w,s,sx=None): n=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),sigmaX=sx or s,sigmaY=s);return n/n.std()
def sv(n,rgb,a=None):
    rgb=np.clip(rgb,0,255).astype('u1')[...,::-1];cv2.imwrite(O+n+'.png',rgb if a is None else np.dstack([rgb,(np.clip(a,0,1)*255).astype('u1')]))
H,W=1500,2200;y,x=np.mgrid[:H,:W].astype('f4')
# night sky, stars
k=(y/H)[...,None];sky=np.array([9,13,38])*(1-k)+np.array([44,54,104])*k;sky+=noise(H,W,120)[...,None]*np.array([4,4,8])
st=np.zeros((H,W),'f4')
for i in range(420): px,py=r.integers(8,W-8),r.integers(8,int(H*.8));cv2.circle(st,(int(px),int(py)),int(r.choice([1,1,1,2])),float(r.uniform(.3,1)),-1)
st=cv2.GaussianBlur(st,(0,0),.9)+cv2.GaussianBlur(st,(0,0),5)*1.5;sky+=st[...,None]*np.array([215,225,255]);sv('sky',sky)
def clouds(n,seed,lo,wide):
    f=noise(H,W,70,70*wide)*.62+noise(H,W,26,26*wide)*.34+noise(H,W,9,9*wide)*.17+noise(H,W,3,4)*.05;a=np.clip((f-lo)/.75,0,1);a=a*a*(3-2*a)
    up=np.roll(f,-14,0);lt=np.clip((f-up)*2.2+.35,0,1);col=np.array([34,42,84])*(1-lt[...,None])+np.array([176,184,214])*lt[...,None]
    e=np.clip(np.minimum.reduce([x,y,W-x,H-y])/160,0,1);sv(n,col,a*e)
clouds('cloud1',1,.35,2.6);clouds('cloud2',2,.75,2.2)
# dust planes, premade bokeh
for n,c,s in(('dust1',150,(1.5,3)),('dust2',46,(5,15))):
    a=np.zeros((1200,1600),'f4')
    for i in range(c):
        t=np.zeros_like(a) if s[1]>4 else a;R=float(r.uniform(*s));v=float(r.uniform(.15,.9)*(1 if s[1]<4 else .3));cv2.circle(t,(int(r.integers(20,1580)),int(r.integers(20,1180))),max(1,int(R)),v,-1,cv2.LINE_AA)
        if t is not a:a=np.maximum(a,t)
    a=cv2.GaussianBlur(a,(0,0),1.1);sv(n,np.full(a.shape+(3,),(255,236,205),'f4'),a)
# soft radial glow
q=np.hypot(*(np.mgrid[:800,:800]-400.))/400;sv('glow',np.full((800,800,3),255.),np.clip(1-q,0,1)**2.2)
# smoke backdrop
s=noise(1200,1600,150)*.6+noise(1200,1600,60)*.3;yy,xx=np.mgrid[:1200,:1600];sv('smoke',np.array([66,56,52])+s[...,None]*np.array([13,11,11])+(noise(1200,1600,.7)*.8)[...,None])
# crescent
im=np.zeros((500,500),'f4');cv2.circle(im,(250,250),200,1,-1,cv2.LINE_AA);m2=np.zeros_like(im);cv2.circle(m2,(340,205),185,1,-1,cv2.LINE_AA);a=cv2.GaussianBlur(im*(1-m2),(0,0),1.5);sv('crescent',np.array([250,232,196])+noise(500,500,14)[...,None]*8,a)
# old window: teal wood frame, night glass, one leaf open
def wood(h,w,v): 
    n=noise(h,w,40 if v else 1.2,1.2 if v else 40)*9+noise(h,w,6)*4;ch=np.clip((noise(h,w,9)-1.3)*3,0,1)[...,None];b=np.array([74,132,128])+n[...,None];return b*(1-ch)+np.array([92,74,58])*ch
h,w=1300,900;c=np.zeros((h,w,3),'f4');al=np.zeros((h,w),'f4')
yy=np.mgrid[:h,:w][0]/h;c[:]=(np.array([13,34,50])*(1-yy[...,None])+np.array([50,104,112])*yy[...,None]);al[40:1260,40:860]=1
for i in range(60): cv2.circle(c,(int(r.integers(90,810)),int(r.integers(90,900))),1,(200,225,230),-1,cv2.LINE_AA)
def bar(x0,y0,x1,y1):
    v=(y1-y0)>(x1-x0);b=wood(y1-y0,x1-x0,v);n=(x1-x0) if v else (y1-y0);p=np.linspace(0,1,n);pr=.62+.55*np.sin(p*np.pi)**.7-.25*p;b*=(pr[None,:,None] if v else pr[:,None,None]);c[y0:y1,x0:x1]=b;al[y0:y1,x0:x1]=1
bar(20,20,90,1280);bar(810,20,880,1280);bar(20,20,880,85);bar(0,1210,900,1290)
sv('window',c,al)
h,w=1180,420;c=np.zeros((h,w,3),'f4');al=np.zeros((h,w),'f4');c[:]=(46,92,100);al[:]=.38
for b in((0,0,46,h),(w-46,0,w,h),(0,0,w,50),(0,h-50,w,h),(0,375,w,411),(0,770,w,806)):bar(*b)
sv('leaf',c,al)
# paintings from the earlier set
for a,b in(('mucha','mucha'),('ring','ring'),('mframe','mframe'),('hero','hero')): cv2.imwrite(O+b+'.png',cv2.imread(f'tex/{a}.webp',-1))
# thumbnails
t=[]
for n in('sky','cloud1','cloud2','dust2','smoke','crescent','window','leaf','mucha','ring','hero'):
    q=cv2.imread(O+n+'.png',-1);q=q if q.shape[2]==4 else np.dstack([q,np.full(q.shape[:2],255,'u1')]);A=q[...,3:]/255.;v=(q[...,:3]*A+np.array([60,50,40])*(1-A)).astype('u1');t.append(cv2.resize(v,(int(v.shape[1]*420/v.shape[0]),420),interpolation=cv2.INTER_AREA));print(n,q.shape,end=' ')
cv2.imwrite(O+'p2.jpg',np.hstack(t))
