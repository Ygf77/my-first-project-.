"""LAW 25, the sound. python song.py FX.mp3 OUT.wav
One sung take from Seed Audio 1.5 (song/), moved to the picture; recorded effects from the Epidemic Sound library (FX.mp3, not kept in this repo: 16 s per sound, in the order of N),
one for every thing that moves, lands, snaps, breaks or is written; a few low hits, strings and shimmers by code."""
import os,sys,subprocess as sp;HERE=os.path.dirname(os.path.abspath(__file__));from scipy.signal import fftconvolve;from scipy.io import wavfile
import numpy as np
SR=48000;D=1422/24;N=int(D*SR);PAD=SR*8;r=np.random.default_rng(21)
BUS={k:np.zeros((2,N+PAD),'f4') for k in('dry','hall','sfx','txt')}
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
ns=lambda d:r.standard_normal(int(d*SR))
def flt(x,lo=0,hi=20000,o=6):
    n=len(x);F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR)+1e-9;F=F/np.sqrt(1+(f/hi)**o)
    if lo:F=F*(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(F,n)
EARLY=True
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
def bed(d,lo,hi,rate=.15):
    t=t_(d);return np.stack([flt(ns(d),lo,hi)*(.6+.4*np.sin(2*np.pi*rate*t+p)*np.sin(2*np.pi*rate*.37*t+2*p)) for p in(0,1.7)])

dB=lambda v:10**(v/20)
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).T.astype('f8')
V,M=rd(HERE+'/../song/vocals.mp3'),rd(HERE+'/../song/music.mp3');mus=np.zeros((2,N+PAD));voc=mus.copy();THR=mus.copy()
def lay(bus,src,a,b,off,g=0,fi=.012,fo=.03,thr=0):
    x=src[:,int(a*SR):int(b*SR)].copy();n=x.shape[1];e=np.ones(n);i,o=int(fi*SR),int(fo*SR);e[:i]=np.linspace(0,1,i)**.5;e[-o:]*=np.cos(np.linspace(0,np.pi/2,o))**1.4;j=int((a+off)*SR);bus[:,j:j+n]+=x*e*dB(g)
    if thr: k=min(n,int((fo+.5)*SR));w=np.zeros(n);w[-k:]=np.sin(np.linspace(0,np.pi,k))**.8;THR[:,j:j+n]+=x*w*thr*dB(g)
C=5.26
lay(mus,M,0,25.3,0,1.,.02,.5,.3);lay(voc,V,0,7.95,0,1.,.05,.12);lay(voc,V,7.95,22.75,0,2.,.03,.10);lay(voc,V,22.75,24.93,0,1.5,.03,.25,.5)
lay(mus,M,26.10,28.96,1.12,0,.004,.05,.9);lay(voc,V,24.95,27.55,2.35,3.,.02,.5,.7)            # YOU kept it on: held back until we see whose hands they are
lay(mus,M,28.95,46.6,C,1.8,.55,1.2,.2);lay(voc,V,29.95,46.2,C,3.4,.03,1.0,.4)
lay(mus,M,48.35,50.95,3.95,3.,.5,.4);lay(voc,V,47.30,49.35,3.62,3.,.03,.2,.15);lay(voc,V,50.45,52.55,2.88,3.5,.03,.25,.3);lay(mus,M,50.98,54.6,5.12,0,.004,1.4,.3)
# strings and one held breath under the climb
for m,g in((38,.30),(50,.24),(57,.18),(62,.16),(69,.12)): put(strings(m,2.7,1.9,900+400*(m>55),.25)*np.linspace(.25,1,int(2.7*SR)),24.75,g,.4*np.sin(m),.6)
for k in range(18): put(stac(50+(0,7,3,10)[k%4],.3,1800),24.95+k*.125,.05+.010*k,.4*(-1)**k,.4)
put(brass(26,2.6,.02,1.1)*np.exp(-t_(2.6)*.9),27.25,.34,0,.7);put(boom(3.6,27,70),27.24,.34,0,.7)
for b,m in((35.76,26),(37.76,29),(39.76,24),(41.76,26),(43.76,29),(45.76,33),(47.76,26)): put(np.stack([flt(c,24,2000) for c in brass(m,2.2,.05,1.)])*np.exp(-t_(2.2)*.6),b,.20,0,.6);put(taiko(1.6,54),b,.34,0,.6);put(taiko(1.1,80),b+1.,.18,.2,.6)
put(boom(4,26,66),56.12,.34,0,.8)
for m in(62,66,69,74): put(choir(m,3.1,.10,1.2,0),56.1,.05,.5*np.sin(m),1.)
# ================= THE LIBRARY
X=rd(sys.argv[1]);N_='curtain spot hit2 hit3 joints rope room whip deep chair riser snap twang sticks logs china shards boom chisel scrape steps switch wind shing planks blocks suck'.split()
def fx(n,at,g,a=0.,d=1.,pan=0,rv=.25,fi=.003,fo=.12,sp_=1.,bus='sfx'):
    """a..a+d seconds of a sound, its peak brought to g dB, so that it starts at this film time"""
    k=N_.index(n);x=X[:,int((k*16+a)*SR):int((k*16+a+d*sp_)*SR)].copy();x-=x.mean(1,keepdims=True)
    if sp_!=1: m=x.shape[1];q=np.arange(0,m-1,sp_);x=np.stack([np.interp(q,np.arange(m),c) for c in x])
    m=x.shape[1];i,o=max(2,int(fi*SR)),min(m,int(fo*SR));e=np.ones(m);e[:i]=np.linspace(0,1,i);e[-o:]*=np.cos(np.linspace(0,np.pi/2,o));x*=e/max(1e-4,np.abs(x).max())*dB(g);put(x,at,1.,pan,rv,bus)
fx('room',0,-30,2,8.2,fi=.6,fo=.6);fx('room',7.7,-25,1,15.6,fi=.4,fo=.5,sp_=.9);fx('room',30.0,-27,3,5.2,fi=.3,fo=.6,sp_=.8)
fx('spot',.0,-13,8.72,2.2,fo=1.);fx('curtain',.12,-12,4.62,1.5,fi=.05,fo=.4,rv=.3);fx('rope',.15,-22,1.5,1.2,pan=-.4)
for i,b in enumerate((1.,2.,3.,4.,5.,6.)): fx(('hit2','hit3')[i%2],b,-15 if not 3<=b<4.2 else -24,0,.35,.25*(-1)**i,.35,sp_=(1.,1.08,.94,1.04,.97,1.1)[i]);fx('joints',b-.48,-23,(.55,1.4,2.4,2.8,3.35,4.65)[i],.42,-.25*(-1)**i,.3)
for b,g,p,q in((1.5,-13,0,1.),(3.0,-10,.5,1.12),(4.25,-10,-.5,1.),(6.5,-14,0,1.25),(7.75,-11,.5,.85),(25.75,-9,0,1.1),(31.25,-13,0,1.2),(38.75,-13,0,1.15),(43.,-11,.6,1.35),(44.,-11,0,1.45),(45.,-11,-.6,1.4)): fx('whip',b-.95/q,g,.30,1.75,p,.35,.05,.5,q)
fx('chair',9.05,-21,4.8,.9,.3,.4);fx('rope',8.0,-25,3.4,1.6,-.5,.5,.2,.5);fx('chair',10.95,-22,1.65,.7,.2,.4);fx('joints',12.75,-24,1.42,.5,-.2,.4);fx('chair',15.85,-20,6.3,1.,.1,.4,fo=.4);fx('rope',17.6,-24,7.3,2.2,.4,.6,.3,.7);fx('joints',20.55,-22,2.42,.5,0,.4);fx('rope',21.0,-20,11.4,1.0,0,.5,.1,.4)
fx('deep',21.55,-9,1.0,2.6,0,.5,.1,.7);fx('rope',23.3,-17,4.3,2.3,-.4,.5,.2,.5,1.2);fx('riser',27.25-3.55,-8,0,3.62,0,.4,.6,.06);fx('boom',27.0,-7,.05,2.4,0,.5,fo=1.2);fx('hit2',27.25,-9,0,.4,0,.7,sp_=.7);fx('rope',28.2,-15,7.3,1.7,0,.4,.05,.3,1.15)
# five strings
for i,b in enumerate((30.10,30.22,30.34,30.46,30.70)): fx('snap',b,-4,0,.25,(-.4,.4,-.6,.6,0)[i],.5,.001,sp_=(1.,1.12,.92,1.2,.8)[i]);fx('twang',b+.004,-7+2*(i==4),0,.5,(-.4,.4,-.6,.6,0)[i],.7,.001,.3,(1.,1.12,.84,1.26,.6)[i])
fx('whip',30.55,-16,.6,1.3,0,.5,.05,.5,1.4);fx('sticks',31.42,-9,.05,1.1,-.3,.45,.002,.4);fx('logs',31.60,-6,1.93,1.5,.2,.45,.002,.6);fx('planks',31.86,-7,.08,.5,.1,.5,.002,.3);fx('sticks',31.98,-10,2.6,1.4,.4,.45,.002,.6)
fx('boom',31.80,-5,.05,2.4,0,.6,fo=1.4);fx('china',32.06,-3,12.98,1.2,0,.6,.001,.5);fx('shards',32.10,-10,0,1.6,.3,.6,.002,.7);fx('shards',32.72,-15,1.62,2.3,-.3,.6,.01,1.);fx('joints',33.0,-20,4.65,.7,.6,.6,fo=.4)
fx('suck',33.55,-13,.5,1.2,0,.4,.1,.1);fx('riser',35.76-3.3,-16,.2,3.42,0,.4,.8,.05,1.)
for i in range(24): b=34.5+(.10+i*.040+.55)/1.8;fx(('blocks','hit2','hit3','blocks')[i%4],b,-17+i*.32,.03 if i%4 in(0,3) else 0,.22,r.uniform(-.6,.6),.35,.001,.1,.8+.02*i)
CH=(.38,.68,1.08,1.63,1.93,2.28,2.63,2.98,3.33,3.68,4.03,4.38,4.73,5.03,.38,1.08,2.28)
for i,h in enumerate((0,.25,.5,.75,1.,1.25,1.5,1.625,1.75,1.875,2.,2.125,2.25,2.375,2.5,2.625,2.75)): b=35.75+h/1.86;fx('chisel',b,-9 if i%2==0 else -12,CH[i],.26,.12*(-1)**i,.35,.002,.1);fx('scrape',b+.05,-20,(.45,3.1,4.4,5.1,6.1,6.8,8.4)[i%7],.24,-.1,.3,.02,.1)
fx('shing',37.5,-15,0,1.8,0,.9,fo=.9)
for i,(b,a) in enumerate(zip((39.05,39.64,40.24,40.83,41.43),(.12,2.08,6.38,8.5,12.27))): fx('steps',b,-13+i*.9,a,.4,.2*(-1)**i,.45,.003,.15)
fx('suck',41.0,-13,.5,1.25,0,.4,.1,.1)
for k in range(7): fx('switch',46.5+.5*k,-10+.7*k,0,1.5 if k<6 else 4.,.35*np.sin(k*2),.7,.001,.8,1.12-.05*k)
fx('deep',49.95-2.35/1.,-8,0,3.4,0,.5,.3,1.);fx('wind',49.8,-17,1,6.3,0,.1,1.0,1.4);fx('wind',49.8,-21,8,6.3,.6,.1,1.6,1.4)
for i in range(3): fx('blocks',56.12+.05*i,-15,.03,.22,-.3+.3*i,.5,.001,.1,1.2)
fx('planks',56.14,-5,.08,.6,-.1,.6,.001,.3,.85);fx('planks',56.27,-6,.08,.6,.2,.6,.001,.3,.75);fx('boom',55.86,-6,.05,2.4,0,.6,fo=1.4)
for i in range(9): fx(('blocks','hit2','hit3')[i%3],56.68+.035*i,-17,.03 if i%3==0 else 0,.18,-.5+.12*i,.5,.001,.08,1.1+.03*i)
for i in range(8): fx(('blocks','hit3','hit2')[i%3],56.96+.035*i,-16,.03 if i%3==0 else 0,.18,-.45+.12*i,.5,.001,.08,1.0+.03*i)
# ================= EVERY WORD: a breath in, a breath out; gold words ring
sys.path.insert(0,HERE)
from lyrics import WORDS
for q in WORDS:
    b,e=q['a']+.09,q['b'];p=float(np.clip((q['x']-540)/540,-.7,.7));sm=q.get('tr')==.22
    put(whoosh(.42,1000,5200,.5),b-.2,.040 if sm else .085,p,.5,'txt')
    if q['mat'] in('gold','fire') and not sm: put(bell(int(r.choice((74,77,81,86))),2.,.35),b,.085,p,1.,'txt');put(shimmer(.7,(74,81,86),18,False),b,.10,p,1.,'txt')
    if not sm: t=t_(.8);put(np.stack([flt(c,500,4200,4) for c in whoosh(.8,3400,480,.22)])*np.exp(-t*1.8),e-.06,.075,p,.8,'txt')
# ================= MIX
def curve(w,depth,a=.10,rl=.25):
    g=np.zeros(N+PAD);t=np.arange(N+PAD)/SR
    for x,y in w: i,j=max(0,int((x-a)*SR)),int((y+rl)*SR);g[i:j]=np.maximum(g[i:j],np.clip(np.minimum((t[i:j]-(x-a))/a,((y+rl)-t[i:j])/rl),0,1))
    return dB(depth*g)
say=[(8.0,9.1),(9.6,10.7),(11.2,12.15),(12.9,13.85),(14.3,16.8),(20.1,21.8),(22.1,22.65),(50.95,52.4),(53.4,55.2)];sung=[(.4,7.9),(17.3,19.6),(23.1,24.9),(35.5,50.)]
q=np.random.default_rng(8);n=int(2.4*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*2.8);ir=np.stack([flt(c,170,5400) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));cv=lambda b:np.stack([fftconvolve(b[c],ir[c])[:N+PAD] for c in(0,1)])
B_={k:np.pad(v,((0,0),(0,max(0,N+PAD-v.shape[1]))))[:,:N+PAD] for k,v in BUS.items()};say_wet=cv(voc*(1-curve(say,-60)))*.0
mix=(mus*curve(say,-3.5)+voc*curve(say,2.5)+B_['dry']+B_['sfx']*1.05*curve(say,-5)*curve(sung,-3.5)+B_['txt']*curve(say,-6)+cv(B_['hall'])*.34*curve(say,-4)+cv(THR)*.30+cv(voc)*.10)[:,:N]
mix=np.tanh(mix*.95);z=int(.45*SR);mix[:,-z:]*=np.linspace(1,0,z)**1.4
wavfile.write(sys.argv[2],SR,(mix.T/np.abs(mix).max()*.89*32767).astype('i2'));h=SR//2;L=20*np.log10(np.sqrt((mix[:,:mix.shape[1]//h*h].reshape(2,-1,h)**2).mean((0,2)))+1e-6)
for i in range(0,len(L),12): print(f'{i/2:5.1f}',' '.join('%4d'%v for v in L[i:i+12]))
