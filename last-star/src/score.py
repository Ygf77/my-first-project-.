"""THE LAST STAR, sound. 80 bpm, 3 s bars, 60 s -> score.wav
HYB=1 (default): generated orchestra + generated sound scenes, cut to the picture, with synthesised drums, hits, stars and transitions on top.
HYB=0: everything synthesised, no samples."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));HYB=os.environ.get("HYB","1")=="1"
import numpy as np,wave
SR=48000;D=60.0;N=int(D*SR);PAD=SR*8;r=np.random.default_rng(21)
BUS={k:np.zeros((2,N+PAD),'f4') for k in('dry','hall','sfx')}
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
ns=lambda d:r.standard_normal(int(d*SR))
def flt(x,lo=0,hi=20000,o=6):
    n=len(x);F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR)+1e-9;F=F/np.sqrt(1+(f/hi)**o)
    if lo:F=F*(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(F,n)
def put(x,at,g=1,pan=0,rv=.35,bus='dry'):   # x mono or stereo
    x=np.atleast_2d(x);i=int(at*SR);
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
MJ=lambda ms:[{0:2,3:4,5:6,8:9,10:11}.get(m%12,m%12)+m//12*12 for m in ms] if HYB else list(ms)   # keep the star in the key of the orchestra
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
# ================= MUSIC =================
P=lambda m,b,g=.5,pan=0,v=.45,d=5.:put(piano(m,d,v),b,g*.62,pan,.85)
# I. a full sky (0-3), and then it goes out
put(pad((50,57,62,66,69),4.6,1.0,1500),0,.10,0,.7);put(choir(69,4.4,1.2,2.,1),0,.05,.2,.9);put(choir(74,4.4,1.4,2.,1),0,.045,-.2,.9)
for i,m in enumerate((74,81,86,90,93,90,86,81,74,81,88,93)): put(bell(m,2.6,.4),.12+i*.25,.13,.6*(-1)**i,.9)
for m,b in((69,0.75),(74,1.5),(78,2.25)): P(m,b,.55,0)
# II. alone: the star theme  A - D - E - F | A . G | F - E - C | D
TH=[(69,0,.62),(74,.75,.6),(76,1.5,.55),(77,2.25,.66),(81,3,.8),(79,4.5,.6),(77,5.25,.55),(76,6,.62),(72,6.75,.5),(74,7.5,.7)]
for m,o,g in TH[:6]: P(m,6.75+o,g,.05)
for b,m in((6.0,38),(9.0,34),(9.0,46),(12.0,41),(12.0,53)): P(m,b,.55,-.2,.3,6)
for b,d,c in((6,3.6,(50,57)),(9,3.6,(46,53,62)),(12,3.6,(48,53,57,65)),(15,3.6,(48,52,55,64))):
    for i,m in enumerate(c): put(strings(m,d,1.4,1100+250*(b>11)),b,.060+.012*(b>11),.5*(-1)**i,.7)
for m,b,g in((72,12.75,.5),(77,13.5,.6),(79,14.25,.55),(81,15,.7),(79,16.5,.55),(76,17.25,.5)): P(m,b,g,.05)
# III. the walk (18-27): pulse, low strings, drums far away
CH=[(18,50,(50,57,62,65)),(21,46,(46,53,58,65)),(24,43,(43,55,58,62)),(27,46,(46,53,62,65)),(30,41,(41,53,60,69)),(33,48,(48,55,64,67)),(36,45,(45,52,61,64)),(39,46,(46,58,62,65)),(42,48,(48,55,60,64)),(45,48,(48,58,64,67))]
for b,root,c in CH:
    vol=np.interp(b,(18,27,36,45),(.55,.8,1.,1.15));L=3 if b!=45 else 1.35
    for i,m in enumerate(c): put(strings(m,L+.5,.35,np.interp(b,(18,45),(1300,3000)),.7),b,.062*vol,.5*(-1)**i,.55)
    put(strings(root-12,L+.4,.2,700,.6),b,.13*vol,0,.25)
    arp=[c[0]+12,c[1]+12,c[2]+12,c[1]+12,c[3]+12,c[1]+12,c[2]+12,c[1]+12]
    for k in range(int(L/.1875)):
        if b<24 and k%2: continue
        put(stac(arp[(k if b>=24 else k//2)%8],.34,np.interp(b,(18,45),(1300,3600))),b+k*.1875,(.10+.045*(k%4==0))*vol,.35*(-1)**(k//2),.45)
for b in np.arange(18,45,1.5):
    g=np.interp(b,(18,27,33,45),(.16,.30,.40,.62));put(taiko(1.8,58),b,g,0,.6)
    if b>=22.5: put(taiko(1.2,82,.8),b+1.125,g*.55,.3,.6)
    if b>=33:
        for q,k in((.375,.35),(.75,.5),(.9375,.3),(1.3125,.4)): put(taiko(.9,98,.9),b+q,g*k,-.35,.6)
for m,o,g in TH: put(strings(m+0,(.95 if o not in(3,7.5) else 1.9),.12,2600,.45),18.75+o,.115*g/.6,.15,.7);P(m,18.75+o,g*.5,.15)
# IV. whale and stairs: the choir carries the theme, horns below
for m,o,g in TH: 
    L=.95 if o not in(3,7.5) else 1.8;put(choir(m,L+.35,.16,.5),27.75+o,.17*g/.6,-.1,.9);put(strings(m+12,L+.3,.15,3200,.5),27.75+o,.050,.3,.8)
for b,m,L in((27,46,2.9),(30,41,2.9),(33,48,2.9),(36,45,1.6),(37.5,49,1.5),(39,46,2.9),(42,48,2.9),(45,48,1.4)):
    for k,i in((0,0),(7,1),(12,2)): put(brass(m+k,L+.3,.6,np.interp(b,(27,45),(.25,1.1))),b,.070*np.interp(b,(27,45),(.6,1.25)),(-.4,.4,0)[i],.6)
# V. the machine: theme in horns, rising line, everything tightening until the lock
for m,b,L in((74,39,.75),(77,39.75,.75),(79,40.5,.75),(81,41.25,1.5),(79,42.75,.75),(81,43.5,.75),(82,44.25,.75),(84,45.0,.72),(86,45.7,.62)):
    put(brass(m-12,L+.25,.10,1.1),b,.13,-.15,.65);put(choir(m,L+.3,.12,.35),b,.15,.15,.9);put(strings(m+12,L+.2,.08,4200,.3),b,.050,0,.7)
for k in range(24): put(taiko(.7,110,1.),44.25+k*.0905,.10+.016*k,.3*(-1)**k,.4)
# VI. silence, one breath, the eye
HIT=46.5
for m,g in((26,.30),(38,.26),(50,.16),(57,.14),(62,.14),(66,.12),(69,.12),(74,.11)): put(brass(m,3.4,.015,1.2)*np.exp(-t_(3.4)*.85),HIT,g*.85,.4*np.sin(m),.8)
for m in(62,66,69,74,78): put(choir(m,4.6,.05,3.2),HIT,.10,.5*np.sin(m*3),1.)
for i,m in enumerate((86,90,93,98,93,90,86,81)): put(bell(m,3,.3),HIT+.25+i*.32,.15,.5*(-1)**i,1.)
put(pad((50,57,62,66),4.4,1.2,900),47.4,.10,0,.8)
for m,b,g in((69,48.0,.6),(74,48.75,.6),(76,49.5,.55),(78,50.25,.72)): P(m,b,g,0)
# VII. every star comes back: the theme in D major, all of it
FI=[(51,38,(50,57,62,66,69)),(52.5,37,(49,57,61,64,69)),(54,35,(47,54,62,66,71)),(55.5,43,(43,55,59,62,71)),(57,38,(50,57,62,66,69))]
for b,ro,c in FI:
    L=1.5 if b<57 else 3.4
    for i,m in enumerate(c): put(strings(m,L+.45,.10,3800,.6 if b<57 else 2.4),b,.078,.6*np.sin(i*2.1),.7);put(choir(m if m>55 else m+12,L+.45,.14,.6 if b<57 else 2.4),b,.075,-.6*np.sin(i*2.1),.95)
    for k in(0,12): put(brass(ro+k,L+.3,.05,.9)*(1 if b<57 else np.exp(-t_(L+.3)*.6)),b,.14,0,.6)
    put(strings(ro,L+.4,.06,700,.6),b,.17,0,.3);put(boom(3.5),b,.30 if b in(51,57) else .13,0,.6);put(taiko(1.8,56),b,.50,0,.7)
    if b<57:
        for q,g in((.75,.32),(1.125,.24),(1.3125,.22)): put(taiko(1.1,84),b+q,g,.3*np.sin(q*9),.7)
        for k in range(8): put(stac(c[(k*2)%5]+12,.34,4200),b+k*.1875,.11,.4*(-1)**k,.5);put(bell(c[(k*3)%5]+24,2,.35),b+k*.1875,.055,-.6*(-1)**k,.9)
for m,b,L in((81,51,.75),(86,51.75,.75),(88,52.5,.75),(90,53.25,.75),(93,54,1.5),(91,55.5,.75),(90,56.25,.4),(88,56.65,.4),(86,57,3.0)):
    put(strings(m,L+.35,.07,5200,.4 if b<57 else 2.2),b,.085,.2,.8);put(strings(m-12,L+.35,.07,4200,.4 if b<57 else 2.2),b,.095,-.2,.8);put(choir(m-12,L+.35,.10,.4 if b<57 else 2.),b,.15,0,1.);put(brass(m-24,L+.25,.05,1.),b,.10,.1,.6)
for m,b in((69,57.75),(74,58.5)): P(m,b,.55,0,.4,3)
P(78,59.1,.4,0,.3,3)
# ================= EFFECTS =================
if HYB:   # below the orchestra only the drums, the opening glass and the lock stay synthesised
    q=np.interp(np.arange(N+PAD)/SR,(0,5.0,6.2),(1,1,0));BUS['dry']*=q*.8;BUS['hall']*=q*.8
    for b in np.arange(22.5,46.4,1.5):
        g=np.interp(b,(22.5,33,40.5,46),(.10,.20,.26,.42));put(taiko(1.8,58),b,g,0,.6);put(taiko(1.2,82,.8),b+1.125,g*.5,.3,.6)
        if b>=33:
            for q,k in((.375,.35),(.75,.5),(1.3125,.4)): put(taiko(.9,98,.9),b+q,g*k,-.35,.6)
    for k in range(22): put(taiko(.7,110,1.),44.25+k*.0975,.07+.013*k,.3*(-1)**k,.4)
    for m,g in((26,.30),(38,.24),(50,.12),(57,.12),(62,.12),(66,.10),(69,.10)): put(brass(m,3.4,.015,1.2)*np.exp(-t_(3.4)*.95),46.5,g*.7,.4*np.sin(m),.8)
    put(taiko(2.,54),51.0,.5,0,.8)
F_=lambda x,at,g,pan=0,rv=.4:put(x,at,g,pan,rv,'sfx')
# space, and the stars going out: glass falling, one by one, from the edges in
F_(bed(5.2,60,320),0,.045,0,.2);
G=MJ((98,93,89,86,81,77,74,69,65,62))
for i in range(95):
    x=(i/95)**.8;b=2.85+1.75*x+r.normal(0,.03);m=G[min(9,int(x*10))]+r.choice((0,0,12,-5));q=bell(m,.9,.1);t=t_(.9);F_(q*np.exp(-t*3)+flt(ns(.9),4000,12000)*np.exp(-t*80)*.12,b,.10+.05*r.random(),r.uniform(-1,1)*(1-x),.7)
F_(sweep(1.9,2600,90,lambda x:x**.8*(1-x)**.5),2.9,.20,0,.6);F_(thud(2.2,36),4.62,.55,0,.8)
F_(ring((86,93),2.4,.4)*np.minimum(1,t_(2.4)[::-1]/.8),4.2,.045,0,.6)   # one is left
F_(glide(1.15,lambda x:2300*np.exp(-1.45*x**1.6),lambda x:x**1.6*(1-np.maximum(0,x-.93)/.07)),4.85,.075,0,.9);F_(suck(1.1),4.85,.42,0,.4)
F_(boom(5,28,80),5.95,.55,0,.9);F_(ring((62,69,74,81,86),5),5.95,.20,0,.8);F_(shimmer(2.2,(74,77,81),30,False),5.95,.30,0,.8)
# salt desert: wind, thin water
F_(bed(5.6,180,900,.23)*env(5.6,1.2,1.4),5.8,.075,0,.3)
for b in np.arange(6.9,10.4,.75): F_(step_(),b,.16,.1*np.sin(b*5),.5)
def starhum(b,d,g=.05): F_(np.stack([sum(np.sin(2*np.pi*hz(m)*(1+s*.0012)*t_(d)+i)*(.6+.4*np.sin(2*np.pi*(.7+.3*i)*t_(d)+s)) for i,m in enumerate((74,81,86,93)))/4 for s in(-1,1)])*env(d,.5,.5),b,g,0,.6)
starhum(6.5,4.6,.045);starhum(10.4,3.6,.085);starhum(13.4,4.8,.06);starhum(47.5,4,.05)
# cuts: the star flares, the world changes
for b,g,ms in((10.8,.7,(74,81,86)),(13.75,.55,(77,81,89)),(18.15,.85,(74,77,86)),(22.75,1.,(70,77,82)),(27.3,.9,(74,82,86)),(33.3,.9,(72,79,84)),(37.85,.9,(73,81,88)),(41.3,1.,(72,79,88)),(47.8,.5,(78,81,86)),(51.0,1.2,(74,78,81,86))):
    F_(suck(.95),b-.95,.38*g,0,.3);F_(whoosh(1.5,2600,260,.12),b-.08,.34*g,0,.5);F_(thud(1.8,40),b,.45*g,0,.6);F_(ring(ms,3.2),b,.10*g,0,.8);F_(shimmer(1.2,ms,24,False),b,.22*g,0,.8)
# hands and face: heartbeat, embers
for b in(11.25,12.0,12.75,13.5,14.25,15,15.75,16.5,17.25): F_(thud(.5,52),b,.30,0,.2);F_(thud(.45,46),b+.24,.20,0,.2)
for i in range(60): F_(tick(r.uniform(2500,7000),.05),r.uniform(10.7,18.2),r.uniform(.01,.05),r.uniform(-.8,.8),.3)
F_(flt(ns(1.7),700,3200)*np.sin(np.pi*np.linspace(0,1,int(1.7*SR)))**2,14.9,.030,0,.4)
# forest: drips, wood, steps in water
F_(bed(5.2,120,1400,.2)*env(5.2,.6,.8),18,.040,0,.3)
for i in range(22): F_(drip(r.integers(72,96)),r.uniform(18.2,22.6),r.uniform(.03,.11),r.uniform(-.9,.9),1.)
for b,f in((19.3,74),(21.0,58)): F_(flt(glide(1.3,lambda x:f*(1+.35*np.sin(x*9)+.3*x),lambda x:np.sin(np.pi*x)**.6*(np.sign(np.sin(2*np.pi*x*46*(1+.4*x)))*.5+.5)),90,900),b,.12,-.6 if f>60 else .6,.9)
for b in np.arange(18.4,22.4,.75): F_(step_(),b,.15,0,.7)
# giants: stone turning over in its sleep
for b,g in((22.9,.55),(25.1,.42)): F_(bed(3.2,24,130,.9)*env(3.2,.8,1.4)*np.stack([1+.6*np.sign(np.sin(2*np.pi*(9+3*np.sin(t_(3.2)*2))*t_(3.2)))]*2),b,g*.55,0,.8);F_(boom(4,26,40),b,g*.55,0,.9)
for i in range(26): F_(flt(ns(.12),500,3500)*np.exp(-t_(.12)*45),23.2+r.random()*3.6,r.uniform(.02,.09),r.uniform(-.9,.9),.9)
F_(bed(5.2,90,600,.3)*env(5.2,.8,.9),22.5,.06,0,.4)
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
for f,g in((174,.55),(262,.40),(97,.6)): F_(clank(f,3.8,.6),HIT,g,0,1.)
F_(boom(6,27,120,3.),HIT,.95,0,1.);F_(boom(5,40,150,3.),HIT+.02,.35,0,.6);F_(whoosh(3.2,6500,240,.03),HIT,.62,0,.8);F_(ring((74,81,86,90,93),6),HIT,.24,0,.9);F_(shimmer(2.6,(74,78,81,86),40,False),HIT,.42,0,.9)
# the eye: one heart
for b in(48.3,49.3,50.3): F_(thud(.5,50),b,.42,0,.25);F_(thud(.45,45),b+.26,.28,0,.25)
F_(rise(1.6,300,7000),49.45,.18,0,.4)
# shooting stars, water, night
for b,p in((53.1,-.4),(54.6,.5),(55.05,.2),(56.7,-.3),(57.4,.5),(58.2,-.5)): F_(glide(1.0,lambda x:3400*np.exp(-1.0*x),lambda x:np.sin(np.pi*x**.5)**2),b,.026,p,1.);F_(whoosh(.9,5200,1300,.25),b,.11,p,.8);F_(shimmer(.6,(86,90,93),26,False),b+.1,.16,p,1.)
F_(shimmer(7.5,(74,78,81,86,88),20,False),51.2,.24,0,.9);F_(bed(9,200,1200,.12)*env(9,1.2,2.2),51,.035,0,.3)
if HYB:
    from ana import load
    GD=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'gen')+'/'
    def scene(f,at,g,a=0.,b=None,fi=.3,fo=.8,rv=.25,lo=0):   # one generated scene, trimmed and faded, at a set loudness
        x=load(GD+f)[:,int(a*SR):int(b*SR) if b else None].astype('f8');n=x.shape[1];t=np.arange(n)/SR;x/=np.sqrt(np.mean(x**2))+1e-9
        if lo: x=np.stack([flt(c,lo) for c in x])
        F_(x*np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo),at,g*.1,0,rv)
    att=lambda f:(lambda e:np.argmax(e>.35*e.max())*240/SR)(np.abs(load(GD+f)).max(0)[:SR*3].copy()[:SR*3//240*240].reshape(-1,240).max(1))
    scene('out.wav',2.75,.62,.95,5.,.15,.6,.5);scene('salt.wav',5.9,.50,0,5.2,.8,.8);scene('star.wav',10.7,.62,0,7,.4,1.2);scene('forest.wav',17.9,.62,0,5.4,.5,.8)
    scene('giants.wav',22.5,.80,0,5.6,.5,.9,.4);scene('whale.wav',27.05,1.05,0,7.2,.25,1.2,.5);scene('rise.wav',37.95,.72,0,4.6,.2,.8,.3);scene('machine.wav',41.0,.95,.45,5.9,.4,.05)
    scene('hit.wav',46.5-att('hit.wav'),1.5,0,5.6,.005,1.5,.3);scene('lake.wav',51.2,.42,0,9,1.,1.5)
# ================= MIX =================
nI=int(5.5*SR);t=t_(5.5);ir=[]
for c in(0,1):
    a=sum(flt(ns(5.5),lo,hi)*np.exp(-t*q)*g for lo,hi,q,g in((90,500,1.15,1.),(500,2200,1.35,.9),(2200,7000,2.4,.62)));a*=1-np.exp(-t*60);ir.append(np.concatenate([np.zeros(int(.022*SR)),a]))
n=N+PAD+len(ir[0]);W_=np.stack([np.fft.irfft(np.fft.rfft(BUS['hall'][c],n)*np.fft.rfft(ir[c],n),n)[:N] for c in(0,1)]);W_*=.55*np.sqrt(np.mean(BUS['hall'][:,:N]**2)/np.mean(W_**2));W_=np.stack([flt(c,110,9000) for c in W_])
T=np.arange(N)/SR;ds=np.interp(T,(46.30,46.38,46.48,46.5),(1,.0,.0,1))   # the held breath before the lock
music=(BUS['dry'][:,:N])*ds
if HYB:
    A,Bm=load(GD+'music_a.mp3').astype('f8'),load(GD+'music_b.mp3').astype('f8');M=np.zeros((2,N+SR));
    def lay(X,src,dst,L,fi,fo,g=1.):   # beat-exact piece with equal-power joins
        a,b=int((src-fi)*SR),int((src+L+fo)*SR);x=X[:,max(0,a):b];x=np.pad(x,((0,0),(max(0,-a),0)));t=np.arange(x.shape[1])/SR;T_=x.shape[1]/SR;e=np.sin(np.pi/2*np.clip(t/max(fi,1e-3),0,1))*np.sin(np.pi/2*np.clip((T_-t)/max(fo,1e-3),0,1));i=int((dst-fi)*SR);j=max(0,-i);i=max(0,i);n=min(x.shape[1]-j,M.shape[1]-i);M[:,i:i+n]+=(x*e)[:,j:j+n]*g
    lay(A,0,0,27,0,.10);lay(A,30,27,13.5,.10,.08);lay(A,48.75,40.5,10.35,.08,.5);lay(Bm,70.13,51.0,9.0,.32,.0,1.25)
    level=10**(np.interp(np.arange(N)/SR,(0,3,5.5,6.5,16.5,18.5,27,40.5,46.4,46.5,47.6,48.3,50.6,50.9,51),(8,7,4,5.5,5.5,2.,2.,.5,0,1,3,8.5,8.5,0,0))/20)
    music=music*.9+M[:,:N]*level*ds*1.45;out=music*1.0+BUS['sfx'][:,:N]*np.where((T>46.40)&(T<46.47),0.,1.)*(.95 if HYB else .95)+W_*np.interp(T,(46.30,46.42,46.499,46.52),(1,.35,.30,1))
ride=np.interp(T,(0,3,5,6,10,14,18,27,33,41,46.4,46.5,48,50.8,51,60),(1.35,1.35,1.5,1.35,1.55,1.45,1.25,1.08,1.,.95,.95,1.,1.35,1.4,1.0,1.0)) if not HYB else 1.;out=out*ride
out=np.stack([flt(c,26,19000) for c in out]);out/=np.percentile(np.abs(out),99.7)*(1.32 if HYB else 1)
pk=np.abs(out).max(0);w=int(.004*SR);from numpy.lib.stride_tricks import sliding_window_view as sw
hold=sw(np.pad(pk,(w,w),mode='edge'),2*w+1).max(1);g=np.minimum(1,.92/np.maximum(hold,1e-6));k=np.hanning(2*w+1);g=np.convolve(np.pad(g,w,mode='edge'),k/k.sum(),'valid');rel=g.copy()   # look-ahead limiter
out=np.tanh(out*g*1.02)*.93*np.minimum(1,T/.05);f=int(1.5*SR);out[:,-f:]*=np.linspace(1,0,f)**1.5
import os;p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),('score.wav' if HYB else 'score_code.wav'));w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out.T*32767).clip(-32767,32767).astype('<i2').tobytes());w.close()
if HYB:
    for nm,x in(('music',music),('sfx',BUS['sfx'][:,:N]*.62)): print(nm,[int(20*np.log10(np.sqrt(np.mean(x[:,a*SR:(a+3)*SR]**2))+1e-9)) for a in range(0,60,3)])
for a in range(0,60,3): print(a,round(20*np.log10(np.sqrt(np.mean(out[:,a*SR:(a+3)*SR]**2))+1e-9),1),end=' | ')
