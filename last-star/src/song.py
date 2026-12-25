"""THE LAST STAR, the song -> score.wav. 80 bpm, D minor, 3 s bars.
One sung take (Seed Audio 1.5) opened out to the length of the film on its own bar lines, with its own orchestra as the interludes;
drums, brass, hits and the sound scenes go underneath. Effects are written in the first cut's time and mapped by NEW()."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,wave
SR=48000;D=1720/30;N=int(D*SR);PAD=SR*8;r=np.random.default_rng(21)
BUS={k:np.zeros((2,N+PAD),'f4') for k in('dry','hall','sfx','txt')}
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
ns=lambda d:r.standard_normal(int(d*SR))
def flt(x,lo=0,hi=20000,o=6):
    n=len(x);F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR)+1e-9;F=F/np.sqrt(1+(f/hi)**o)
    if lo:F=F*(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(F,n)
NEW=lambda t:float(np.interp(t,(-1,0,2.95,4.7,5.8,10.8,13.75,18.15,22.75,27.3,60),(-1,0,2.3,3.68,4.5,8.25,10.5,13.5,16.5,19.8,52.5)))   # first cut -> this cut
EARLY=True
def put(x,at,g=1,pan=0,rv=.35,bus='dry'):   # x mono or stereo
    x=np.atleast_2d(x);at=NEW(at) if bus=='sfx' and EARLY else at;i=int(at*SR);
    if i<0: x=x[:,-i:];i=0
    x=x[:,:N+PAD-i];n=x.shape[1]
    for c,q in((0,np.cos((pan+1)*np.pi/4)*1.414),(1,np.sin((pan+1)*np.pi/4)*1.414)):
        s=x[c%len(x)]*g*q;BUS[bus][c,i:i+n]+=s;BUS['hall'][c,i:i+n]+=s*rv
def env(d,a,rel): t=t_(d);return np.minimum(1,t/a)**1.5*np.minimum(1,np.maximum(0,(d-t)/rel))**1.3
def saws(m,d,vo,spread=11,vib=.0011,seed=0):
    t=t_(d);o=np.zeros((2,len(t)));q=np.random.default_rng(int(m*100)+seed)
    for k in range(vo):
        c=q.normal(0,spread);ph=hz(m)*2**(c/1200)*t+hz(m)*vib/(2*np.pi*5)*np.sin(2*np.pi*(4.8+q.random())*t+q.random()*6)*np.minimum(1,t/1.0)+q.random();s=2*(ph%1)-1;p=q.random();o[0]+=s*np.sqrt(p);o[1]+=s*np.sqrt(1-p)
    return o/np.sqrt(vo)
def strings(m,d,a=.7,cut=2400,rel=1.2): x=saws(m,d,7);return np.stack([flt(c,80,cut,5) for c in x])*env(d,a,rel)
def stac(m,d=.34,cut=2600): t=t_(d);x=saws(m,d,5,8,0);return np.stack([flt(c,70,cut,5) for c in x])*np.minimum(1,t/.008)*np.exp(-t*9)*(1-t/d)
def brass(m,d,a=.5,bright=1.):   # opens up as it gets louder
    x=saws(m,d,5,6,.0008,5);e=env(d,a,.9);lo=np.stack([flt(c,60,420) for c in x]);hi=np.stack([flt(c,300,1500+1400*bright,4) for c in x]);return np.tanh((lo*e+hi*e**2.6*bright)*1.1)*.8
def choir(m,d,a=1.0,rel=1.4,vow=0):
    x=saws(m,d,9,13,.0016,9);f=np.fft.rfftfreq(x.shape[1],1/SR);F0=((640,120,1),(1100,140,.55),(2650,280,.20),(3400,300,.10)) if not vow else ((360,90,1),(760,120,.55),(2450,260,.10),(3300,300,.05));Hh=sum(g*np.exp(-((f-c)/w)**2) for c,w,g in F0)+.10*np.exp(-(f/500)**2);air=np.stack([flt(ns(d),2200,7000) for _ in(0,1)])*.05
    return (np.stack([np.fft.irfft(np.fft.rfft(c)*Hh,x.shape[1]) for c in x])*2.2+air*.35)*env(d,a,rel)
def piano(m,d=4.5,v=.5):
    t=t_(d);f=hz(m);s=0
    for k in range(1,12):
        fk=f*k*np.sqrt(1+.00035*k*k)
        if fk>14000: break
        s=s+(np.sin(2*np.pi*fk*t+r.random()*6)+.6*np.sin(2*np.pi*fk*1.0007*t+r.random()*6))*np.exp(-t*(.55+.42*k)*(f/260)**.35)/k**(2.0-.8*v)
    th=flt(ns(d),120,900)*np.exp(-t*55)*.18;return (s*.34*(1-np.exp(-t*260))+th)*np.minimum(1,(d-t)/.4)
def bell(m,d=3.,soft=0): t=t_(d);return sum(np.sin(2*np.pi*hz(m)*k*t+r.random()*6)*np.exp(-t*q)*g for k,q,g in((1,1.2,1),(2.0,2.2,.3),(2.756,3.2,.32*(1-soft)),(5.404,5.5,.16*(1-soft)),(8.93,9,.07)))*.35*(1-np.exp(-t*900))
def pad(ms,d,a=2.,cut=900): return sum(strings(m,d,a,cut,min(2.5,d/2.5)) for m in ms)/np.sqrt(len(ms))
# --- effects
def boom(d=4.5,f0=30,f1=90,drv=2.2): t=t_(d);b=np.tanh(np.sin(2*np.pi*np.cumsum(f0+f1*np.exp(-t*9))/SR)*drv)*np.exp(-t*1.25);return np.stack([b+flt(ns(d),40,700)*np.exp(-t*3.6)*.9+flt(ns(d),1500,9000)*np.exp(-t*11)*.16 for _ in(0,1)])
def thud(d=1.4,f=44): t=t_(d);return np.sin(2*np.pi*(f*t+1.5*(1-np.exp(-t*26))))*np.exp(-t*4.2)
def taiko(d=1.6,f=66,hard=1.): t=t_(d);return np.tanh(np.sin(2*np.pi*(f*t+1.9*(1-np.exp(-t*28))))*1.9)*np.exp(-t*4.4)+flt(ns(d),180,1700)*np.exp(-t*26)*.75*hard+flt(ns(d),2200,6000)*np.exp(-t*60)*.25*hard
def sweep(d,a,b,shape,q=.55):   # noise through a moving band; overlapping windows, no clicks
    n=int(d*SR);K=max(8,int(d*18));hop=n//K;o=np.zeros((2,n+4*hop));w=np.hanning(2*hop)
    for i in range(K+1):
        c=a*(b/a)**(i/K);seg=np.stack([flt(r.standard_normal(2*hop+2048),c*q,c/q,8)[1024:1024+2*hop] for _ in(0,1)]);o[:,i*hop:(i+2)*hop]+=seg*w
    x=np.linspace(0,1,n);return o[:,:n]*shape(x)
def whoosh(d=1.2,a=300,b=2600,peak=.55): return sweep(d,a,b,lambda x:np.where(x<peak,(x/peak)**2.4,((1-x)/(1-peak))**1.6))
def rise(d,a=200,b=8000): return sweep(d,a,b,lambda x:x**2.6)
def suck(d=1.2): return sweep(d,500,5200,lambda x:x**4.2*(1-np.maximum(0,x-.985)/.015))
MJ=lambda ms:[m+{6:-1,1:-1,11:-1,8:-1}.get(m%12,0) for m in ms]   # keep the star in the key of the song
def shimmer(d,ms,dens=26,up=True,g=1.):
    ms=MJ(ms)   # a cloud of tiny glass grains: the star's own voice
    o=np.zeros((2,int(d*SR)+SR*2));K=int(d*dens)
    for i in range(K):
        x=(i+r.random())/K;m=r.choice(ms)+12*r.integers(0,3);b=bell(m,.9,.3)*(.3+.7*r.random());j=int(x*d*SR);e=(x if up else 1-x)**1.2;p=r.random();o[0,j:j+len(b)]+=b*e*np.sqrt(p);o[1,j:j+len(b)]+=b*e*np.sqrt(1-p)
    return o*g*.35
def ring(ms,d=5.,a=.02): ms=MJ(ms);t=t_(d);return np.stack([sum(np.sin(2*np.pi*hz(m)*(1+.0009*s)*t+m)*np.exp(-t*(.5+.12*i)) for i,m in enumerate(ms))/len(ms) for s in(-1,1)])*np.minimum(1,t/a)
def glide(d,f,g): t=t_(d);x=t/d;fr=f(x);return np.sin(2*np.pi*np.cumsum(fr)/SR+.6*np.sin(2*np.pi*np.cumsum(fr*2)/SR))*g(x)
def whale(d,pts,rough=.5):   # sung through a long throat
    x=np.linspace(0,1,int(d*SR));px,pf=zip(*pts);f=np.exp(np.interp(x,px,np.log(pf)));k=np.hanning(int(.12*SR));f=np.convolve(np.pad(f,len(k)//2,mode='edge'),k/k.sum(),'same')[len(k)//2:][:len(x)];f=f*(1+.006*np.sin(2*np.pi*5.5*x*d));ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(ph*k+k)*a for k,a in((1,1),(2,.55),(3,.34),(4,.16),(5,.10),(6,.05)))+rough*np.sin(ph*.5)*.35;s*=1+.25*np.sin(2*np.pi*(23+9*x)*x*d)*rough;s=np.tanh(s)*np.sin(np.pi*x**.7)**1.1;e=int(.31*SR);o=s.copy();o[e:]+=.35*s[:-e];o[2*e:]+=.2*s[:-2*e];return flt(o,60,2600)
def clank(f=310,d=2.2,q=1.): t=t_(d);return sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(2.2+k*1.3)*q)*g for k,g in((1,1),(1.47,.7),(2.09,.6),(2.56,.5),(3.7,.35),(5.3,.22),(7.9,.12)))*.35+flt(ns(d),1500,8000)*np.exp(-t*55)*.5
def tick(f=3200,d=.09): t=t_(d);return flt(ns(d),f*.6,f*1.6)*np.exp(-t*90)+.5*np.sin(2*np.pi*f*.62*t)*np.exp(-t*120)
def drip(m,d=.5): t=t_(d);return np.sin(2*np.pi*np.cumsum(hz(m)*(1+.55*np.exp(-t*38)))/SR)*np.exp(-t*13)*.6
def step_(): d=.45;t=t_(d);return flt(ns(d),300,2600)*np.exp(-t*17)*(1-np.exp(-t*150))*.6+drip(74+r.integers(-3,4),d)*.35
def wind(d,c=500,s=0): x=t_(d);o=[];q=np.random.default_rng(s);
def bed(d,lo,hi,rate=.15):
    t=t_(d);return np.stack([flt(ns(d),lo,hi)*(.6+.4*np.sin(2*np.pi*rate*t+p)*np.sin(2*np.pi*rate*.37*t+2*p)) for p in(0,1.7)])
# ================= UNDER THE SONG =================
def bra(m,b,L,g,br=1.): put(np.stack([flt(c,24,2200) for c in brass(m,L,.05,br)])*np.exp(-t_(L)*.55),b,g,0,.6);put(brass(m+12,L,.05,br*.8)*np.exp(-t_(L)*.7),b,g*.55,.2,.6)
R_=lambda b:{0:26,1:26}.get(b,26)
for b,m,g in((12,26,.10),(15,26,.13),(18,26,.34),(21,29,.30),(24,33,.32),(27,33,.16),(30,29,.20),(33,26,.24),(36,33,.30)): bra(m,b,3.1,g,.7 if b<18 else 1.)
for b,c in((9,(38,45,50,45)),(12,(38,45,50,53)),(15,(36,43,48,52)),(18,(38,45,50,53)),(21,(41,48,53,57)),(24,(33,40,45,49)),(33,(38,45,50,53)),(36,(33,40,45,49))):   # low strings that never stop walking
    for k in range(16):
        g=np.interp(b,(9,12,18,24,33,36),(.07,.05,.10,.12,.12,.16))*(1+.5*(k%4==0));put(stac(c[(0,2,1,3)[k%4]]+(12 if k%8>3 else 0),.32,np.interp(b,(9,36),(900,3000))),b+k*.1875,g,.4*(-1)**(k//2),.45)
for b in np.arange(12,38.9,1.5):   # drums: far away in the wood, on top of us at the machine
    g=float(np.interp(b,(12,16.5,18,26,27,30,33,38),(.07,.12,.36,.40,.16,.26,.40,.60)));put(taiko(1.8,56),b,g,0,.6);put(taiko(1.2,82,.8),b+1.125,g*.5,.3,.6)
    if 18<=b<27 or b>=33:
        for q,k in((.375,.35),(.75,.55),(.9375,.3),(1.3125,.42)): put(taiko(.9,98,.9),b+q,g*k,-.35,.6)
for k in range(24): put(taiko(.7,110,1.),36.75+k*.0890,.08+.015*k,.3*(-1)**k,.4)
HIT=39.0
for m,g in((26,.34),(38,.28),(50,.16),(57,.14),(62,.13),(65,.11),(69,.11)): put(brass(m,4.4,.015,1.2)*np.exp(-t_(4.4)*.85),HIT,g*.85,.4*np.sin(m),.9)
put(pad((50,57,62,65),4.4,.8,900),39.6,.11,0,.9);put(choir(69,3.9,1.2,1.4,1),40.0,.05,.2,1.);put(choir(74,3.9,1.4,1.4,1),40.0,.04,-.2,1.)
for m,b,g in((69,40.5,.5),(74,41.25,.5),(76,42.0,.5),(77,42.75,.6)): put(piano(m,5,.45),b,g*.6,0,.9)
for b,m in((43.5,26),(46.5,29),(49.5,24)):   # the last chorus gets the floor under it
    bra(m,b,3.2,.46,1.1);put(boom(3.8,27,80),b,.42 if b==43.5 else .30,0,.7)
    for o,g,f in((0,.62,54),(.75,.30,80),(1.125,.26,84),(1.5,.50,56),(2.25,.34,80),(2.625,.28,84),(2.8125,.24,90)): put(taiko(1.7 if f<60 else 1.1,f),b+o,g,.3*np.sin(o*9),.7)
put(boom(5,26,60),52.5,.30,0,.9);put(bell(86,3.5,.3),54.0,.16,.15,1.);put(bell(93,3.,.3),54.06,.07,.15,1.);put(pad((38,50,57),4.4,.8,600),52.6,.09,0,.8)
# ================= EFFECTS =================
F_=lambda x,at,g,pan=0,rv=.4:put(x,at,g,pan,rv,'sfx')
# space, and the stars going out: glass falling, one by one, from the edges in
F_(bed(5.2,60,320),0,.045,0,.2)
G=MJ((98,93,89,86,81,77,74,69,65,62))
for i in range(95):
    x=(i/95)**.8;b=2.95+1.70*x+r.normal(0,.03);m=G[min(9,int(x*10))]+r.choice((0,0,12,-5));q=bell(m,.9,.1);t=t_(.9);F_(q*np.exp(-t*3)+flt(ns(.9),4000,12000)*np.exp(-t*80)*.12,b,.10+.05*r.random(),r.uniform(-1,1)*(1-x),.7)
F_(sweep(1.9,2600,90,lambda x:x**.8*(1-x)**.5),2.9,.20,0,.6);F_(thud(2.2,36),4.62,.55,0,.8)
F_(ring((86,93),2.4,.4)*np.minimum(1,t_(2.4)[::-1]/.8),4.2,.045,0,.6)   # one is left
F_(glide(1.15,lambda x:2300*np.exp(-1.45*x**1.6),lambda x:x**1.6*(1-np.maximum(0,x-.93)/.07)),4.85,.075,0,.9);F_(suck(1.1),4.85,.42,0,.4)
F_(boom(5,28,80),5.95,.55,0,.9);F_(ring((62,69,74,81,86),5),5.95,.20,0,.8);F_(shimmer(2.2,(74,77,81),30,False),5.95,.30,0,.8)
# salt desert: wind, thin water
F_(bed(4.3,180,900,.23)*env(4.3,1.0,1.2),5.8,.075,0,.3)
for b in np.arange(6.9,10.4,.75): F_(step_(),b,.16,.1*np.sin(b*5),.5)
def starhum(b,d,g=.05): F_(np.stack([sum(np.sin(2*np.pi*hz(m)*(1+s*.0012)*t_(d)+i)*(.6+.4*np.sin(2*np.pi*(.7+.3*i)*t_(d)+s)) for i,m in enumerate((74,81,86,93)))/4 for s in(-1,1)])*env(d,.5,.5),b,g,0,.6)
starhum(6.5,3.6,.045);starhum(10.4,2.8,.085);starhum(13.4,3.5,.05);starhum(47.5,4,.05)
# cuts: the star flares, the world changes
for b,g,ms in((10.8,.7,(74,81,86)),(13.75,.55,(77,81,89)),(18.15,.85,(74,77,86)),(22.75,1.,(70,77,82)),(27.3,.9,(74,82,86)),(33.3,.9,(72,79,84)),(37.85,.9,(73,81,88)),(41.3,1.,(72,79,88)),(47.8,.5,(78,81,86)),(51.0,1.2,(74,78,81,86))):
    F_(suck(.95),b-.95,.38*g,0,.3);F_(whoosh(1.5,2600,260,.12),b-.08,.34*g,0,.5);F_(thud(1.8,40),b,.45*g,0,.6);F_(ring(ms,3.2),b,.10*g,0,.8);F_(shimmer(1.2,ms,24,False),b,.22*g,0,.8)
# hands and face: heartbeat, embers
for b in(11.25,12.0,12.75,13.5,14.25,15,15.75,16.5,17.25): F_(thud(.5,52),b,.30,0,.2);F_(thud(.45,46),b+.24,.20,0,.2)
for i in range(60): F_(tick(r.uniform(2500,7000),.05),r.uniform(10.7,18.2),r.uniform(.01,.05),r.uniform(-.8,.8),.3)
F_(flt(ns(1.7),700,3200)*np.sin(np.pi*np.linspace(0,1,int(1.7*SR)))**2,14.9,.030,0,.4)
# forest: drips, wood, steps in water
F_(bed(3.6,120,1400,.2)*env(3.6,.5,.7),18,.040,0,.3)
for i in range(22): F_(drip(r.integers(72,96)),r.uniform(18.2,22.6),r.uniform(.03,.11),r.uniform(-.9,.9),1.)
for b,f in((19.3,74),(21.0,58)): F_(flt(glide(1.3,lambda x:f*(1+.35*np.sin(x*9)+.3*x),lambda x:np.sin(np.pi*x)**.6*(np.sign(np.sin(2*np.pi*x*46*(1+.4*x)))*.5+.5)),90,900),b,.12,-.6 if f>60 else .6,.9)
for b in np.arange(18.4,22.4,.75): F_(step_(),b,.15,0,.7)
# giants: stone turning over in its sleep
for b,g in((22.9,.55),(25.1,.42)): F_(bed(3.2,24,130,.9)*env(3.2,.8,1.4)*np.stack([1+.6*np.sign(np.sin(2*np.pi*(9+3*np.sin(t_(3.2)*2))*t_(3.2)))]*2),b,g*.55,0,.8);F_(boom(4,26,40),b,g*.55,0,.9)
for i in range(26): F_(flt(ns(.12),500,3500)*np.exp(-t_(.12)*45),23.2+r.random()*3.6,r.uniform(.02,.09),r.uniform(-.9,.9),.9)
F_(bed(3.9,90,600,.3)*env(3.9,.6,.8),22.5,.06,0,.4)
# whale
F_(whale(3.0,((0,120),(.25,190),(.55,310),(.8,240),(1,150)),.35),27.7,.30,-.45,1.);F_(whale(2.6,((0,210),(.3,170),(.6,420),(.75,520),(1,330)),.25),30.7,.24,.35,1.);F_(whale(3.4,((0,62),(.5,86),(1,54)),.9),29.0,.28,0,.8)
F_(whoosh(5.6,70,320,.5),27.3,.55,0,.5);F_(bed(6.4,150,800,.2)*env(6.4,1,1),27.1,.07,0,.3)
# stairs: her steps, climbing with the pulse
for i,b in enumerate(np.arange(33.75,37.4,.375)): F_(flt(ns(.2),700,3600)*np.exp(-t_(.2)*38)+.6*thud(.2,95),b,.10+.006*i,.12*(-1)**i,.8)
F_(bed(4.8,200,1000,.3)*env(4.8,.7,.9),33.2,.055,0,.3);F_(rise(3.2,180,6000),34.6,.17,0,.5)
# release: it leaves her hands
F_(glide(3.0,lambda x:hz(74)*2**(x**1.3*2),lambda x:np.sin(np.pi*x**.8)**1.2*(1+.12*np.sin(x*110))),38.2,.060,0,1.);F_(shimmer(2.8,(74,77,81,86),34,True),38.3,.42,0,.9);F_(whoosh(2.6,260,3600,.75),38.4,.30,0,.6)
F_(bed(4,300,1600,.4)*env(4,.6,.8),37.8,.045,0,.3)
# the machine
k=0;b=41.35
while b<46.3:   # ratchets, faster and faster
    F_(tick(2600 if k%2 else 3500),b,.20,.5*(-1)**k,.35);F_(tick(1300,.12),b+.05,.14,-.4*(-1)**k,.35)
    if k%4==0: F_(clank(210+30*(k%3),1.1,2.2),b,.12,.6*(-1)**(k//4),.7)
    b+=np.interp(b,(41.3,46.3),(.1875,.062));k+=1
F_(bed(5.1,34,170,.7)*env(5.1,.8,.1),41.3,.42,0,.4)
for f,g in((55,.10),(82.4,.07),(110,.05)): F_(np.stack([flt(np.tanh(3*glide(5.1,lambda x:f*(1+.95*x**2),lambda x:np.sqrt(x)*(1-np.maximum(0,x-.98)/.02))),50,900)]*2),41.35,g,0,.4)
for b,p,g in((42.1,-.7,.8),(43.0,.7,1.),(43.8,-.6,1.1),(44.5,.6,1.),(45.1,-.5,.9),(45.6,.5,.9)): F_(whoosh(.95,170,900,.5),b-.45,.75*g,p,.5);F_(clank(150+r.integers(0,60),2.4,1.),b,.10*g,p,.9)   # rings passing the lens
F_(rise(2.6,220,9500),43.8,.34,0,.4);F_(suck(1.0),45.42,.55,0,.2)
# lock. light.
for f,g in((174,.55),(262,.40),(97,.6)): F_(clank(f,3.8,.6),46.5,g,0,1.)
F_(boom(6,27,120,3.),46.5,.95,0,1.);F_(boom(5,40,150,3.),46.5+.02,.35,0,.6);F_(whoosh(3.2,6500,240,.03),46.5,.62,0,.8);F_(ring((74,81,86,90,93),6),46.5,.24,0,.9);F_(shimmer(2.6,(74,78,81,86),40,False),46.5,.42,0,.9)
# the eye: one heart
for b in(48.3,49.3,50.3): F_(thud(.5,50),b,.42,0,.25);F_(thud(.45,45),b+.26,.28,0,.25)
F_(rise(1.6,300,7000),49.45,.18,0,.4)
# shooting stars, water, night
for b,p in((53.1,-.4),(54.6,.5),(55.05,.2),(56.7,-.3),(57.4,.5),(58.2,-.5)): F_(glide(1.0,lambda x:3400*np.exp(-1.0*x),lambda x:np.sin(np.pi*x**.5)**2),b,.026,p,1.);F_(whoosh(.9,5200,1300,.25),b,.11,p,.8);F_(shimmer(.6,(86,90,93),26,False),b+.1,.16,p,1.)
F_(shimmer(7.5,(74,78,81,86,88),20,False),51.2,.24,0,.9);F_(bed(9,200,1200,.12)*env(9,1.2,2.2),51,.035,0,.3)
from ana import load
GD=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'gen')+'/'
def scene(f,at,g,a=0.,b=None,fi=.3,fo=.8,rv=.25,lo=0):   # one generated scene, trimmed and faded, at a set loudness
    x=load(GD+f)[:,int(a*SR):int(b*SR) if b else None].astype('f8');n=x.shape[1];t=np.arange(n)/SR;x/=np.sqrt(np.mean(x**2))+1e-9
    if lo: x=np.stack([flt(c,lo) for c in x])
    F_(x*np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo),at,g*.1,0,rv)
att=lambda f:(lambda e:np.argmax(e>.35*e.max())*240/SR)(np.abs(load(GD+f)).max(0)[:SR*3].copy()[:SR*3//240*240].reshape(-1,240).max(1))
scene('out.wav',2.75,.50,.95,4.4,.15,.6,.5);scene('salt.wav',5.9,.32,0,4.0,.7,.8);scene('star.wav',10.7,.34,0,5.,.4,1.0);scene('forest.wav',17.9,.40,0,3.6,.4,.7)
scene('giants.wav',22.5,.60,0,4.0,.4,.8,.4);scene('whale.wav',27.05,.80,0,7.2,.25,1.2,.5);scene('rise.wav',37.95,.50,0,4.6,.2,.8,.3);scene('machine.wav',41.0,.85,.45,5.9,.4,.05)
scene('hit.wav',46.5-att('hit.wav'),1.5,0,5.6,.005,1.5,.3);scene('lake.wav',51.2,.25,0,7.5,1.,1.5)
# the machine of the sky, alive for one breath, then running down (this cut's own time)
EARLY=False
scene('machine.wav',0.0,.75,1.2,3.9,.25,.9,.4)
F_(bed(3.7,30,140,.8)*env(3.7,.3,1.2),0,.42,0,.4)
b=.15;k=0
while b<3.4: F_(tick(2600 if k%2 else 3500),b,.16,.5*(-1)**k,.4);b+=float(np.interp(b,(0,1.9,3.4),(.12,.13,.42)));k+=1
for i in range(6): F_(clank(150+22*i,1.8,1.4),2.25+.26*i,.10,.6*(-1)**i,.9)   # its lamps die one by one
F_(np.stack([flt(np.tanh(3*glide(2.6,lambda x:92*(1-.72*x**1.4),lambda x:(1-x)**.6*np.minimum(1,x*8))),40,900)]*2),1.5,.16,0,.6)
F_(whoosh(1.6,120,900,.45),.2,.45,-.4,.5);F_(whoosh(1.4,160,1100,.5),1.0,.40,.5,.5)
# the star comes down and dots the i
F_(glide(1.55,lambda x:hz(98)*2**(-x*1.0),lambda x:np.sin(np.pi*x**.7)**1.3),52.5,.05,.1,1.);F_(shimmer(1.6,(74,77,81,86),30,False),52.5,.30,.1,.9);F_(ring((74,81,86,93),4.),53.95,.20,.1,1.);F_(thud(1.8,42),53.95,.35,0,.7)
# ================= THE WORDS: each one has the sound of what it does (times = when it is sung) =================
W=lambda x,at,g,pan=0,rv=.45:put(x,at,g,pan,rv,'txt')
air=lambda b,pan,g=.10,a=1500,z=5200:W(whoosh(.34,a,z,.45),b-.16,g,pan,.4)
def notes(b,ms,gap,g,p0=-.4,p1=.4,d=1.6,soft=.5):
    for i,m in enumerate(MJ(ms)): W(bell(m,d,soft),b+i*gap,g,p0+(p1-p0)*i/max(1,len(ms)-1),.9)
def home(b,g=.22,pan=0): W(shimmer(1.0,(81,86,89,93),34,True),b,g,pan,.9);W(whoosh(1.0,700,5200,.8),b,.10,pan,.5)   # a word turns to dust and flies to her star
for b,x in((3.38,-.3),(4.06,-.5),(4.76,.1),(6.28,-.35),(6.55,-.2),(7.72,-.5),(7.98,-.4),(8.72,.5),(12.47,.5),(13.12,.6),(13.36,-.1),(13.85,.1),(14.62,.2),(15.62,-.1),(16.20,.1),(17.12,.2),(29.98,.3),(30.40,.4),(31.05,.3),(32.02,.3),(32.66,.3),(34.0,0),(46.30,-.3),(48.87,-.1),(49.32,.1),(49.90,-.3),(50.52,-.3)): air(b,x)
notes(3.72,(74,77,81,86,89),.055,.075,-.1,.3);W(whoosh(.7,300,2200,.4),3.52,.16);home(4.18)
notes(4.36,(81,86,89,93),.05,.10,-.5,-.1)
for j,m in enumerate((93,89,86,81)): W(tick(5200,.08)+0,4.80+.13*j,.10,-.5+.1*j,.6);W(bell(m-12,.7,0)*np.exp(-t_(.7)*7),4.80+.13*j,.10,-.5+.1*j,.7)   # its letters go out
W(ring((86,89,93,98),2.2,.12)*np.linspace(1,0,int(2.2*SR)),4.98,.07,.5,.9)
for i in range(34): W(tick(r.uniform(5000,11000),.05),5.0+r.random()**1.6*.9,r.uniform(.02,.07),r.uniform(.2,.9),.7)   # frost
for i in range(16): W(bell(r.choice(MJ((98,101,105,93))),.5,0)*np.exp(-t_(.5)*9),5.85+r.random()*.5,.035,r.uniform(.1,.8),.9)
W(whoosh(.5,400,2600,.75),6.40,.20,.1);W(thud(1.6,46),6.76,.34,0,.6);W(ring((62,69,74,81),2.6),6.76,.12,.1,.9);home(7.42)
W(whoosh(.8,220,1800,.5),7.95,.18,-.45);notes(8.17,(69,74,77,81,86),.05,.06,-.7,-.2)
W(suck(.6),8.42,.16,.5,.4);W(thud(1.0,58),9.02,.20,.45,.5);W(ring((69,74,81),1.8),9.0,.08,.45,.9);home(10.0,.20)
for j in range(4): W(step_(),12.69+.12*j,.22-.02*j,.35+.12*(-1)**j,.5)
W(flt(glide(1.1,lambda x:70+60*x+9*np.sin(x*40),lambda x:np.sin(np.pi*x)**.7*(np.sign(np.sin(2*np.pi*x*38*(1+.5*x)))*.45+.55)),90,1100),13.98,.16,-.1,.9);W(whoosh(1.0,120,900,.5),13.85,.30,0,.6);W(taiko(1.3,60,.5),14.03,.20,0,.7)   # trunks growing
for j in range(5): W(thud(.7,62-3*j)+flt(ns(.7),250,2400)*np.exp(-t_(.7)*30)*.7,14.83+.055*j,.26,.25+.12*j,.6)   # stone falls into place
for i in range(40): W(flt(ns(.10),500,4200)*np.exp(-t_(.10)*50),15.93+r.random()**1.4*.75,r.uniform(.03,.10),r.uniform(.1,.8),.6)
W(bed(1.9,26,130,.9)*env(1.9,.5,.9),16.25,.42,0,.7);W(boom(3.2,27,46),16.42,.34,0,.8);W(bed(1.0,60,420,.9)*env(1.0,.1,.7),18.72,.16,0,.5)
W(bell(81,3.2,.6),17.77,.11,.35,1.5);W(bell(77,3.2,.6),18.25,.07,.45,1.5)
notes(28.22,(62,65,69,74,77,81,86),.075,.085,-.75,-.35);W(whoosh(.9,260,2600,.6),28.05,.20,-.5)
notes(29.22,(69,74,77,81,86,89,93),.075,.095,.3,.8);W(whoosh(1.0,320,4200,.65),29.02,.24,.5);home(30.05,.22,.4)
W(suck(.8),29.92,.18,.3,.4);W(boom(2.6,25,50),30.69,.40,.2,.9);W(np.stack([flt(c,60,700) for c in whoosh(1.2,900,90,.15)]),30.66,.40,.3,.7)
W(whoosh(.8,300,5200,.55),31.36,.26,.4);notes(31.49,(74,77,81,86,89,93),.06,.06,.1,.8);W(ring((69,74,77,81),2.0,.06),32.17,.11,.4,.9);home(32.6,.24,.4)
W(ring((74,81,86),1.8,.03),32.97,.10,.4,.9)
for j,m in enumerate((81,86,89,93)): W(whoosh(.62,500,4600,.8),33.30+.07*j,.13,.6-.15*j,.5);W(bell(MJ((m,))[0],1.2,.5),33.84+.07*j,.09,.5-.15*j,1.)
W(whoosh(.75,3200,200,.62),33.90,.40,0,.5);W(thud(1.6,44),34.37,.34,0,.6);W(suck(.75),35.12,.30,0,.4);W(ring((74,81,86,93),2.4),35.86,.13,0,1.);W(shimmer(1.0,(81,86,93),36,False),35.86,.24,0,.9)
W(suck(.6),45.24,.20,0,.4);W(thud(1.8,42),45.82,.36,0,.7);W(ring((62,69,74,78),2.2),45.82,.10,0,.9);W(whoosh(.7,300,5200,.65),46.20,.26,0,.4)
W(thud(1.2,52),46.60,.24,-.25,.6);W(thud(1.2,46),47.0,.28,.25,.6);notes(46.60,(74,78,81,86,90),.09,.07,-.5,.5)
W(whoosh(.9,180,1700,.42),47.68,.46,0,.5);W(np.stack([flt(ns(1.5),120,900)*(1+.6*np.sin(2*np.pi*11*t_(1.5)+c))*env(1.5,.12,1.0) for c in(0,2)]),47.92,.13,0,.4)   # it catches fire
for i in range(60): W(tick(r.uniform(1200,5200),.045),47.95+r.random()**1.3*1.2,r.uniform(.03,.13),r.uniform(-.7,.7),.3)
air(48.37,.4,.13);home(48.62,.24)
W(np.stack([flt(c,30,420) for c in whoosh(1.1,700,70,.2)]),49.36,.50,0,.6);W(boom(2.4,28,50),49.48,.30,0,.8)
W(sweep(.75,240,5200,lambda x:x**1.2*(1-np.maximum(0,x-.9)/.1)),49.92,.17,0,.5);notes(49.98,(62,66,69,74,78,81,86,90),.075,.075,-.5,.5)   # it fills up
W(suck(.5),50.36,.22,0,.4);W(ring((74,78,81,86,90,93),3.6),50.87,.17,0,1.);W(whoosh(1.6,6500,420,.08),50.86,.30,0,.7);W(thud(2.,40),50.87,.34,0,.7);W(shimmer(1.3,(74,78,81,86),38,False),50.87,.30,0,.9)
W(whoosh(.8,600,6000,.8),52.25,.20,0,.5);notes(52.12,(78,81,86),.09,.07,-.1,.2);home(53.0,.18,.1)
notes(53.90,(74,78,81,86),.16,.085,-.35,.35,2.6,.6)   # Tait
# ================= MIX =================
nI=int(5.5*SR);t=t_(5.5);ir=[]
for c in(0,1):
    a=sum(flt(ns(5.5),lo,hi)*np.exp(-t*q)*g for lo,hi,q,g in((90,500,1.15,1.),(500,2200,1.35,.9),(2200,7000,2.4,.62)));a*=1-np.exp(-t*60);ir.append(np.concatenate([np.zeros(int(.022*SR)),a]))
n=N+PAD+len(ir[0]);W_=np.stack([np.fft.irfft(np.fft.rfft(BUS['hall'][c],n)*np.fft.rfft(ir[c],n),n)[:N] for c in(0,1)]);W_*=.55*np.sqrt(np.mean(BUS['hall'][:,:N]**2)/np.mean(W_**2));W_=np.stack([flt(c,110,9000) for c in W_])
T=np.arange(N)/SR;ds=np.interp(T,(38.80,38.88,38.98,39.0),(1,.0,.0,1))   # the held breath before the lock
# ---- the song. Source bars start at .48 + 3k; (what, source second, film second, length, fade in, fade out, gain)
full=load(GD+'song_a.wav').astype('f8');vox=load(GD+'song_vox.wav').astype('f8');n_=min(full.shape[1],vox.shape[1]);full,vox=full[:,:n_],vox[:,:n_];orc=full-vox
ILD=load(GD+'interlude.mp3').astype('f8')
SONG=np.zeros((2,N+SR*8));VX=np.zeros_like(SONG)
def lay(X,src,dst,L,fi,fo,g=1.,to=None):
    a,b=int(round((src-fi)*SR)),int(round((src+L+fo)*SR));x=X[:,max(0,a):b];x=np.pad(x,((0,0),(max(0,-a),0)));t=np.arange(x.shape[1])/SR;T_=x.shape[1]/SR;e=np.sin(np.pi/2*np.clip(t/max(fi,1e-3),0,1))*np.sin(np.pi/2*np.clip((T_-t)/max(fo,1e-3),0,1));i=int(round((dst-fi)*SR));j=max(0,-i);i=max(0,i);Y=SONG if to is None else to;n=min(x.shape[1]-j,Y.shape[1]-i);Y[:,i:i+n]+=(x*e)[:,j:j+n]*g
for X,to,gv in((orc,None,1.),(vox,VX,1.)):
    v=X is vox
    lay(X,.48,0,9.0+(.30 if v else 0),0,.12,1,to)                 # One night every star went cold, all but one, for her hands to hold
    if not v: lay(full,.48,9.0,3.0,.12,.10,1.25)                  # its own first bar again, a held breath
    lay(X,9.48 if not v else 9.80,12.0 if not v else 12.32,(6.0 if not v else 6.0-.32),.10,.10 if not v else .25,1,to)   # She walked it through the forest of stone, past the giants, all alone
    if not v: lay(ILD,.01,18.0,6.0,.01,.06,.85);lay(ILD,15.01,24.0,3.0,.06,.12,.80)   # over the edge of the world: the orchestra alone, Dm F A
    lay(X,15.48,27.0,10.5,.10,.03,1,to)                            # Higher, higher, into the black, she opened her hands and gave it back
    if not v: lay(orc,27.48,37.5,1.4,.03,.02,1.1)
    else: lay(vox,27.48,37.5,1.4,.03,.02,1.,to)
    if not v: lay(orc,30.48,39.0,.9,.004,1.6,.9)                   # the lock
    lay(X,30.48,43.5,13.85,.004,.02,1,to)                          # Now the last star burns again
def hall(X,q=.55): return np.stack([np.fft.irfft(np.fft.rfft(X[c,:N],n)*np.fft.rfft(ir[c],n),n)[:N] for c in(0,1)])
wet=hall(VX);wet*=np.sqrt(np.mean(VX[:,:N]**2)/np.mean(wet**2));wet=np.stack([flt(c,220,8000) for c in wet])
lv=lambda *k:10**(np.interp(T,k[::2],k[1::2])/20)
songv=lv(0,3.,9,3.,12,2.,16,1.,18,1.5,26.5,1.5,27.2,1.,33,1.5,38.8,2.5,39,1.,43.4,0,43.5,3.,52.5,3.,54,3.5,57,3.)
song=((SONG[:,:N]+VX[:,:N]*1.12+wet*.34)*ds)*songv
kick=1-.22*sum(np.exp(-np.clip(T-b,0,9)*7)*(T>=b) for b in(18,21,24,33,36,39,43.5,46.5,49.5))   # everything ducks for the big drums
und=BUS['dry'][:,:N]*ds;sfx=BUS['sfx'][:,:N]*np.where((T>38.90)&(T<38.97),0.,1.);r_=lambda x:np.sqrt(np.mean(x**2))
und*=r_(song)/r_(und)*.62;fx_=r_(song)/r_(sfx)*.42*lv(0,4,4,4,5,0,38,0,39,3,43.3,2,43.6,-2,52,0,57,2);sfx=sfx*fx_
W_*=r_(song)/r_(W_)*.30*np.interp(T,(38.80,38.92,38.999,39.02),(1,.35,.30,1))
txt=BUS['txt'][:,:N]*ds;txt=np.stack([flt(c,34,14000) for c in txt])*.92*np.interp(np.arange(N),np.arange(0,N-SR//10,SR//10)+SR//20,np.convolve(np.sqrt(np.add.reduceat((song**2).mean(0),np.arange(0,N-SR//10,SR//10))/(SR//10)),np.ones(9)/9,'same'))/.14   # they breathe with the song
out=song*kick*1.0+und+sfx+W_+txt
out=np.stack([flt(c,26,19000) for c in out]);out/=np.percentile(np.abs(out),99.7)*1.30
pk=np.abs(out).max(0);w=int(.004*SR);from numpy.lib.stride_tricks import sliding_window_view as sw
hold=sw(np.pad(pk,(w,w),mode='edge'),2*w+1).max(1);g=np.minimum(1,.92/np.maximum(hold,1e-6));k=np.hanning(2*w+1);g=np.convolve(np.pad(g,w,mode='edge'),k/k.sum(),'valid');rel=g.copy()   # look-ahead limiter
out=np.tanh(out*g*1.02)*.93*np.minimum(1,T/.05);f=int(1.5*SR);out[:,-f:]*=np.linspace(1,0,f)**1.5
p=os.path.join(GD,'../score.wav');w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out.T*32767).clip(-32767,32767).astype('<i2').tobytes());w.close()
for nm,x in(('song',song),('under',und),('sfx',sfx),('txt',txt)): print(nm,[int(20*np.log10(np.sqrt(np.mean(x[:,a*SR:(a+3)*SR]**2))+1e-9)) for a in range(0,57,3)])
for a in range(0,57,3): print(a,round(20*np.log10(np.sqrt(np.mean(out[:,a*SR:(a+3)*SR]**2))+1e-9),1),end=' | ')
