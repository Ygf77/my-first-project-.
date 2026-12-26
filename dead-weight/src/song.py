"""DEAD WEIGHT, the sound. python song.py RAW.mkv OUT.wav
The song is one take from Seed Audio 1.5 (120 bpm, D minor), opened out on its own beats to the length of the film; drums, brass and choir go under the summit;
every hit, chain, pane of glass and every word on screen has its own sound (tools from The Last Star, some Seed Audio 1.5 scenes)."""
import os,sys,subprocess as sp;HERE=os.path.dirname(os.path.abspath(__file__));from scipy.signal import fftconvolve;from scipy.io import wavfile
import numpy as np
SR=48000;D=58.0;N=int(D*SR);PAD=SR*8;r=np.random.default_rng(21)
BUS={k:np.zeros((2,N+PAD),'f4') for k in('dry','hall','sfx','txt')}
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
ns=lambda d:r.standard_normal(int(d*SR))
def flt(x,lo=0,hi=20000,o=6):
    n=len(x);F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR)+1e-9;F=F/np.sqrt(1+(f/hi)**o)
    if lo:F=F*(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(F,n)
NEW=lambda t:t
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
def bed(d,lo,hi,rate=.15):
    t=t_(d);return np.stack([flt(ns(d),lo,hi)*(.6+.4*np.sin(2*np.pi*rate*t+p)*np.sin(2*np.pi*rate*.37*t+2*p)) for p in(0,1.7)])

dB=lambda v:10**(v/20)
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).T.astype('f8')
V,M=rd(HERE+'/../song/vocals.mp3'),rd(HERE+'/../song/music.mp3');GEN=HERE+'/../../last-star/gen/';F=rd(sys.argv[1])[:,:N];F=np.pad(F,((0,0),(0,N+PAD-F.shape[1])))
mus=np.zeros((2,N+PAD));voc=mus.copy()
def lay(bus,src,a,b,off,g=0,fi=.012,fo=.03):   # seconds a..b of the song, moved by off
    x=src[:,int(a*SR):int(b*SR)].copy();n=x.shape[1];e=np.ones(n);i,o=int(fi*SR),int(fo*SR);e[:i]=np.linspace(0,1,i)**.5;e[-o:]*=np.linspace(1,0,o)**.5;j=int((a+off)*SR);bus[:,j:j+n]+=x*e*dB(g)
A,C1,C2,C3,C4=.204,.288,4.288,1.288,-.712
lay(mus,M,0,8.0,A,-3.5,.01,.03);lay(mus,M,8.0,17.6,A,-2.5);lay(mus,M,17.57,19.60,A,-1,.03,.05);lay(voc,V,8.45,18.3,A,1,.05,.5)
lay(mus,M,23.98,25.95,-.87,0,.004,.9);lay(mus,M,.0,3.2,23.2,-7,.4,.5)
lay(mus,M,26.13,30.13,C1,-1.5,.004,.03);lay(voc,V,26.2,29.33,C1,1.5,.05,.10);lay(mus,M,26.10,32.15,C2,-1,.03,.05);lay(voc,V,29.42,33.3,C2,1.5,.03,.9)
lay(mus,M,36.13,41.13,C1,-1,.03,.03);lay(voc,V,39.92,41.45,C1,2.5,.02,.15)      # RISE
lay(mus,M,40.10,46.13,C3,.8,.03,.03);lay(voc,V,41.42,46.65,C3,2,.03,.30)          # from the chain that held me down
lay(mus,M,48.10,53.9,C4,.8,.03,.4);lay(voc,V,48.55,53.8,C4,2.5,.03,.4)              # RISE
lay(mus,M,.1,2.2,52.75,-4,.3,.3)
# ================= UNDER THE SONG: the summit gets a floor
def bra(m,b,L,g,br=1.): put(np.stack([flt(c,24,2200) for c in brass(m,L,.05,br)])*np.exp(-t_(L)*.55),b,g,0,.6);put(brass(m+12,L,.05,br*.8)*np.exp(-t_(L)*.7),b,g*.55,.2,.6)
for b,m,g in((40.417,26,.42),(41.417,26,.36),(43.417,29,.34),(45.417,24,.36),(47.95,26,.46)): bra(m,b,3.0,g,1.1)
for b in(40.417,41.417,42.417,43.417,44.417,45.417,46.417,47.95,49.0):
    for o,g,f in((0,.50,54),(.375,.20,84),(.5,.30,60),(.75,.24,80),(.875,.18,90)): put(taiko(1.5 if f<62 else 1.,f),b+o,g*(1 if b<48 else .45),.3*np.sin(o*9+b),.7)
for k in range(28): put(taiko(.7,104,1.),38.95+k*.05,.03+.012*k,.35*(-1)**k,.4)
for b,ms,L in((40.33,(62,69,74,77),2.4),(47.95,(62,66,69,74,78),3.2)):
    for m in ms: put(choir(m,L,.10,1.0,0),b,.075,.5*np.sin(m),1.)
# ================= EFFECTS
F_=lambda x,at,g,pan=0,rv=.4:put(x,at,g,pan,rv,'sfx');T_=lambda x,at,g,pan=0,rv=.6:put(x,at,g,pan,rv,'txt')
hit_,rise_,glass_,stone_=(rd(GEN+n+'.wav') for n in('hit','rise','out','giants'))
def chains(b,n,sp_,g,pan=0):
    for i in range(n): F_(clank(r.uniform(420,980),.5,3.2),b+i*sp_+r.normal(0,.008),g*r.uniform(.5,1),pan+r.uniform(-.3,.3),.35)
def blow(b,g,f0=28,cr=1.): F_(boom(3.6,f0,84),b,.50*g,0,.7);F_(thud(1.5,42),b,.55*g,0,.4);F_(flt(ns(.5),900,9000)*np.exp(-t_(.5)*16),b,.20*g*cr,0,.6)
def glass(b,g,n=30,pan=0):
    for i in range(n): F_(bell(r.integers(86,108),.5,.0)*np.exp(-t_(.5)*7)+flt(ns(.5),4500,14000)*np.exp(-t_(.5)*60)*.3,b+r.exponential(.13),g*r.uniform(.2,1),pan+r.uniform(-.8,.8),.6)
def swing(b,g=.4,pan=0,lo=240,hi=3000): F_(whoosh(.62,lo,hi,.6),b-.36,g,pan,.4)
F_(bed(8.4,50,260,.2),0,.035,0,.2);chains(.12,7,.055,.10,-.2);F_(thud(1.2,44),.23,.35)
swing(.92,.22,0,2600,240);swing(5.75,.40,.5);swing(8.37,.55,0,300,5200);F_(suck(.9),7.48,.30);blow(8.67,.75);chains(8.7,9,.05,.13)
swing(9.38,.42,0,4000,200);F_(stone_[:,:int(3*SR)],9.45,.35,0,.4);swing(10.88,.40);blow(11.26,1.05);glass(11.28,.13,46);F_(clank(150,2.6,.7),11.27,.42,0,.8);F_(glass_[:,:int(2.5*SR)],11.3,.35)
swing(11.88,.36,-.6);blow(12.92,.45);glass(12.95,.11,34,.5);swing(13.38,.55,.4,300,5000)
for b in(13.6,14.2): F_(bed(1.2,200,2600,1.)*env(1.2,.3,.7),b,.10,-.2,.5)
swing(14.88,.40);blow(15.2,.6,26,.5);F_(bed(1.8,300,5200,1.3)*env(1.8,.05,1.5),15.15,.26,0,.6);swing(16.38,.45,0,2200,120)
F_(bed(1.1,40,420,.8)*env(1.1,.15,.2),16.35,.24,0,.5)
for i in range(16): F_(drip(r.integers(58,80)),16.4+r.random()*.9,r.uniform(.05,.14),r.uniform(-.8,.8),.8)
swing(17.38,.5,0,300,6000);blow(17.45,.5);chains(17.5,8,.06,.12);chains(18.45,4,.10,.08)
# nothing. two heartbeats, one high thread. then the bullet
for b in(20.9,21.9,22.6): F_(thud(.6,50),b,.32,0,.15);F_(thud(.5,45),b+.22,.20,0,.15)
F_(ring((86,93),3.4,1.6)*np.linspace(.2,1,int(3.4*SR)),19.75,.045,0,.6);F_(clank(1900,1.4,1.4),21.62,.12,.3,.7);F_(suck(1.3),21.8,.50);F_(rise_[:,-int(1.6*SR):]*np.linspace(0,1,int(1.6*SR)),21.52,.35)
blow(23.13,1.35,24);F_(hit_,23.12,.60,0,.6);chains(23.16,16,.035,.20);glass(23.2,.09,40);F_(clank(210,3.2,.6),23.14,.50,.3,.9);F_(shimmer(1.8,(74,78,81,86),40,False),23.6,.35,0,.8)
swing(26.42,.6,-.5);blow(26.46,.55);swing(27.96,.6,.5);swing(28.96,.42);F_(stone_[:,:int(1.4*SR)],29.0,.35);F_(shimmer(1.6,(74,78,81,86),30),29.3,.35,0,.9);swing(29.96,.55,0,300,6000);F_(ring((74,78,81,86),3.),29.98,.10,0,.9)
swing(32.46,.5,0,3000,200);swing(33.46,.35);blow(33.72,.55,30,.3);F_(ring((62,69,74,81),2.6),33.72,.16,0,.9);swing(34.46,.45,0,300,5000)
F_(glide(1.1,lambda x:300*2**(x*2.4),lambda x:x*(1-x)*4),35.0,.05,0,1.);swing(35.96,.6,0,400,7000);F_(bed(1.0,200,2400,.6)*env(1.0,.3,.2),36.0,.18);swing(37.0,.42);blow(36.98,.45);F_(bed(3.6,40,300,.4)*env(3.6,.4,.6),36.9,.10)
F_(rise(1.5,180,9000),38.8,.32,0,.5);F_(rise_[:,-int(2.*SR):]*np.linspace(0,1,int(2.*SR)),38.38,.40);F_(suck(.8),39.5,.35)
for b,g in((40.417,1.05),(40.958,1.0),(41.417,1.3)): blow(b,g,26);F_(clank(330,3.,.7),b,.42*g,0,.9);F_(clank(1240,1.6,1.),b+.004,.16*g,.2,.8)
F_(hit_,41.40,.45,0,.6);F_(shimmer(1.6,(74,78,81,86),46,False),40.42,.30,0,.8)
swing(41.96,.45,.5);swing(43.46,.42);swing(44.0,.36,-.5);swing(44.5,.42);swing(45.0,.36);swing(45.46,.42);blow(45.99,1.1);chains(46.0,14,.03,.18);F_(clank(190,3.,.6),46.0,.42,.2,.9);swing(46.58,.45,0,300,3600);F_(suck(.9),47.0,.40)
swing(47.5,.7,0,300,8000);blow(47.95,.9,30);F_(ring((62,69,74,78,81,86),5),47.95,.20,0,1.);F_(shimmer(3.,(74,78,81,86,90),36,False),48.0,.34,0,.9)
swing(49.75,.25);swing(51.75,.5,0,300,6000);swing(52.5,.55,0,5000,200);blow(52.99,.6);F_(suck(.7),54.12,.35)
for b in(53.0,54.0): F_(thud(.6,50),b+.1,.30,0,.2);F_(thud(.5,45),b+.33,.20,0,.2)
# the title: two iron words come down on their chains
chains(54.62,8,.03,.16);blow(54.87,1.3,24);F_(clank(140,4.,.5),54.87,.55,-.2,1.);F_(hit_,54.85,.40,0,.7);chains(55.0,5,.03,.12);blow(55.12,1.1,26);F_(clank(115,4.4,.45),55.12,.55,.2,1.);chains(55.3,9,.11,.07)
for m,g in((26,.30),(38,.22),(50,.10),(57,.08),(62,.08),(66,.08)): put(brass(m,2.9,.02,.9)*np.exp(-t_(2.9)*.9),55.12,g,.4*np.sin(m),1.)
F_(whoosh(1.4,1200,7000,.5),55.5,.10,0,.9);F_(shimmer(1.4,(74,78,81,86),34),56.05,.30,0,1.);F_(ring((74,81,86),1.9),56.1,.07,0,1.)
# ================= EVERY WORD HAS A SOUND
soft=lambda b,g=1.,pan=0:(T_(whoosh(.5,900,5200,.5),b-.24,.10*g,pan,.5),T_(bell(int(r.choice((74,77,81,86))),1.6,.4),b,.07*g,pan,.9))
for b,p in((8.82,-.6),(9.66,-.6),(11.76,0),(12.7,.4),(13.7,0),(14.78,0),(26.78,-.6),(27.35,.6),(30.0,-.5),(31.1,.5),(34.12,0),(34.88,0),(42.85,-.3)): soft(b,1.,p)
T_(bed(.6,120,900,2.)*env(.6,.2,.2),9.1,.16,-.3)
for b in(10.32,10.47,10.80): T_(thud(.5,58),b,.34,0,.3)
T_(flt(ns(.9),200,3800)*np.exp(-t_(.9)*3.2)*(1-np.exp(-t_(.9)*40)),11.08,.34,0,.6)
for i in range(26): T_(drip(r.integers(74,98)),12.05+r.random()*.7,r.uniform(.05,.14),r.uniform(-.2,.9),.9)
T_(ring((74,77,81),2.),14.05,.12,.3,.9);T_(suck(.4),28.0,.2);T_(whoosh(.9,300,6000,.4),28.2,.32,0,.7);T_(ring((69,74,81),1.6),30.45,.09,-.4,.9);T_(shimmer(1.,(74,78,81,86),30),31.5,.26,.4,.9);T_(shimmer(.9,(74,81,86),24,False),33.8,.24,-.3,.9)
chains(16.2,14,.05,.15);T_(clank(230,2.,1.),16.38,.26,0,.8);chains(34.40,6,.03,.14);blow(34.56,.95,26);F_(clank(150,3.2,.6),34.56,.48,0,.9);chains(34.75,6,.13,.05);T_(whoosh(1.,3200,160,.3),36.0,.34,0,.8);chains(35.78,8,.03,.13)
for b,g in((43.4,.34),(44.3,.34),(45.42,.45)): T_(clank(r.uniform(170,260),2.,.9),b,g,0,.8);T_(thud(.9,50),b,.4,0,.4)
T_(ring((74,78,81),1.6),44.85,.10,0,.9)
# ================= MIX
say=[(1.25,2.35),(2.3,3.4),(3.35,4.0),(4.3,5.4),(5.0,5.6),(5.8,8.3),(18.25,19.7),(19.9,21.45),(23.4,24.7),(24.9,26.35),(29.95,32.2),(37.0,38.75),(39.2,39.75),(48.9,49.55),(49.85,51.5),(53.45,54.35)]
def curve(w,depth,a=.12,rl=.3):
    g=np.zeros(N+PAD);t=np.arange(N+PAD)/SR
    for x,y in w: i,j=max(0,int((x-a)*SR)),int((y+rl)*SR);g[i:j]=np.maximum(g[i:j],np.clip(np.minimum((t[i:j]-(x-a))/a,((y+rl)-t[i:j])/rl),0,1))
    return dB(depth*g)
sung=[(8.8,17.4),(26.7,29.3),(33.7,36.7),(40.3,41.5),(42.8,46.8),(47.9,48.8)]
q=np.random.default_rng(8);n=int(2.6*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*2.6);ir=np.stack([flt(c,160,5200) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
hall=np.stack([fftconvolve(BUS['hall'][c],ir[c])[:N+PAD] for c in(0,1)])*.42;j=int(19.35*SR);k=int(19.80*SR);tail=np.zeros_like(mus);tail[:,j:k]=mus[:,j:k];j=int(49.6*SR);hall+=np.stack([fftconvolve(tail[c],ir[c])[:N+PAD] for c in(0,1)])*.22
hush=np.ones(N+PAD);a,b=int(20.3*SR),int(23.10*SR);hush[a:b]=dB(-9);film=np.stack([flt(c,75) for c in F])*curve(sung,-8)*dB(3.5)
B_={k_:np.pad(v,((0,0),(0,max(0,N+PAD-v.shape[1]))))[:,:N+PAD] for k_,v in BUS.items()}
mix=(mus*dB(-1)*curve(say,-10)*curve(sung,-1.5)+voc*curve(say,-12)*dB(2)+B_['dry']*curve(say,-8)+B_['sfx']*.80*curve(say,-4)*curve(sung[:3],-2)+B_['txt']*.85+hall*hush*curve(say,-5)+film)[:,:N]
mix=np.tanh(mix*.80);z=int(.7*SR);mix[:,-z:]*=np.linspace(1,0,z)**1.5
wavfile.write(sys.argv[2],SR,(mix.T/np.abs(mix).max()*.89*32767).astype('i2'));h=SR//2;L=20*np.log10(np.sqrt((mix[:,:mix.shape[1]//h*h].reshape(2,-1,h)**2).mean((0,2)))+1e-6)
for i in range(0,len(L),12): print(f'{i/2:5.1f}',' '.join('%4d'%v for v in L[i:i+12]))
