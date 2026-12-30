"""THE EDGE, the sound. python edge_sound.py FX.mp3 OUT.wav
Music by code (cello, piano, choir, brass, drums) on one idea: a four-note phrase that stops before its last note while everybody waits, and finds it when the stone lands.
Recorded effects from the Epidemic Sound library (FX.mp3, not kept in this repo: 16 s per sound, in the order of N_)."""
import os,sys,json,subprocess as sp
ME=os.path.dirname(os.path.abspath(__file__));P=ME+'/../../law-25/src';s=open(P+'/song.py').read()
CUTL=[('foot',2.8),('wide',3.8),('suit',2.6),('ring',2.4),('gtr',2.4),('two',5.6),('oldf',2.0),('floor',3.4),('creep',3.4),('look',2.6),('step',1.4),('black',1.2),('land',2.2),('bridge',5.5),('thaw',2.3),('foot2',2.0),('final',5.5),('card',2.6)]
AT={};t0=0.
for n_,d_ in CUTL: AT[n_]=t0;t0+=d_
# python edge_sound.py FX.mp3 OUT.wav 30 : the same score for the cut under 30 seconds. Every cue keeps its place in its shot; whatever is held gets shorter.
SHORT=sys.argv[3:]==['30'];TL=t0;W0=[0,99];W1=[0,99]
if SHORT:
    f_=open(ME+'/film.py').read();i_=f_.index("if SHORT: CUTL=[");exec(f_[i_+len("if SHORT: "):f_.index("\n",i_)].replace('CUTL','CUTS'));W0,W1,x_=[],[],0.
    for n_,d_ in CUTS:
        if n_=='wide': W0.append(AT[n_]);W1.append(x_);W0.append(AT[n_]+.8);W1.append(x_+.001)
        else: W0.append(AT[n_]);W1.append(x_)
        x_+=d_
    W0+=[t0,t0+9];W1+=[x_,x_+9];TL=x_
import numpy as np
WP=lambda t:float(np.interp(t,W0,W1));K_=.55 if SHORT else 1.
__file__=P+'/song.py';exec(s[:s.index('C=5.26')].replace('D=1422/24','D=%r'%TL,1));dB=lambda v:10**(v/20)
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).T.astype('f8')
if SHORT:
    put_,str_,bra_,cho_,ris_,shi_=put,strings,brass,choir,rise,shimmer;RAW=False
    def put(x,at,*a,**k): put_(x,at if RAW else WP(at),*a,**k)
    strings=lambda m,d,a=.7,cut=2400,rel=1.2:str_(m,d*K_+.05,a*K_,cut,rel*K_)
    brass=lambda m,d,a=.5,bright=1.:bra_(m,d*K_+.05,a*K_,bright)
    choir=lambda m,d,a=1.,rel=1.4,vow=0:cho_(m,d*K_+.05,a*K_,rel*K_,vow)
    rise=lambda d,a=200,b=8000:ris_(d*K_,a,b)
X=rd(sys.argv[1]);N_='wind howl steps grind crack burst slab thud2 pebbles blocks lantern crowd heart breath'.split()
i=s.index('def fx(');exec(s[i:s.index("fx('room',0")])
if SHORT:
    fx_=fx
    def fx(n,at,g,a=0.,d=1.,pan=0,rv=.25,fi=.003,fo=.12,sp_=1.,bus='sfx'): q=K_ if d>1.1 else 1.;fx_(n,at,g,a,d*q,pan,rv,fi*q,fo*q,sp_,bus)
A=AT;pan=lambda m:.45*np.sin(m*1.7)
def cello(m,d,at,g,a=.35,rel=.9): d,a,rel=d*K_,a*K_,rel*K_;x=saws(m,d,3,5,.0032,3);x=np.stack([flt(c,70,1500,4) for c in x]);bow=flt(ns(d),900,3200)*.02;put((x+bow)*env(d,a,rel),at,g,-.15,.55)
# ================= the air of the cliff: it stops when she steps
for k,(b,a) in enumerate(((0,0),(7.,6),(14.,2),(21.,7),(27.4,1))): d=min(8.,32.4-b);fx('wind',b,-21,a,d,.3*(-1)**k,.05,1.2 if k else .5,1.2 if b<27 else .05)
fx('howl',2.8,-22,8,7.5,-.3,.2,1.5,2.);fx('howl',16.6,-20,0,8.5,.3,.2,1.6,2.5);fx('howl',25.,-21,9,7.,0,.2,1.,1.)
fx('wind',34.2,-24,3,7.,0,.05,1.5,2.);fx('wind',40.,-25,1,11.,.2,.05,2.,2.)
# ================= the phrase that stops
def phrase(at,ms,step,g,v=.45):
    for j,m in enumerate(ms): put(piano(m,4.2,v),at+j*step,g*(1 if j<len(ms)-1 else 1.12),pan(m)*.6,.6);put(piano(m-12,3.6,.3),at+j*step+.012,g*.35,-.2,.6)
for m,g in((26,.30),(38,.24),(45,.13)): put(strings(m,14.6,2.6,420+260*(m>30),2.4),0,g,pan(m),.5)
phrase(.55,(62,65,69),.62,.34);phrase(3.15,(62,65,69,73),.80,.32)
cello(50,2.6,6.7,.20);cello(53,2.4,9.3,.20);cello(57,2.3,11.7,.20);phrase(7.15,(69,65),.70,.22);phrase(9.7,(70,65),.70,.22);phrase(12.1,(73,69),.70,.22)
for m,g in((38,.22),(50,.10)): put(strings(m,4.4,1.,520,1.6),14.,g,pan(m),.5)
# ================= the edge: foot in the air, footsteps past the crowd, three reasons
put(boom(3.,30,60),.02,.20,0,.6);fx('pebbles',.45,-19,.2,2.0,.4,.5,.05,.8,.8)
for n,y0,v,g in(('wide',15.2,1.45,-16),('suit',11.3,1.45,-19),('ring',8.9,1.45,-19),('gtr',6.2,1.45,-18),('bridge',-1.6,1.75,-15),('thaw',-14,1.6,-22),('final',-17.5,1.45,-15)):
    d=dict(CUTL)[n];K=0
    for q in np.arange(-3,14,1.)+.5:   # heel down each time the stride is widest
        t=(y0+q*2.05)/v
        if .02<=t<d-.05: fx('steps',A[n]+t,g,(2.2,5.0,8.64,2.2)[K%4],.42,.25*(-1)**K,.4,.004,.18,(1.,1.06,.95,1.03)[K%4]);K+=1
for b,a in((3.3,1.02),(5.4,3.5),(7.3,1.85),(9.7,4.52),(12.6,5.16)): fx('lantern',b,-25,a,.6,.3,.45,.01,.3)
for n in('suit','ring','gtr'): put(thud(1.2,40),A[n]+.02,.16,0,.5);fx('pebbles',A[n]+.9,-28,3.3,1.0,-.4,.5,.05,.5)
# ================= the question, and stone for an answer
fx('steps',14.15,-19,2.2,.45,.1,.4);fx('steps',14.55,-21,5.0,.45,-.1,.4);fx('lantern',14.7,-24,5.9,.6,.2,.4)
fx('grind',19.65,-10,12.4,1.75,-.1,.4,.10,.25,.8);fx('slab',21.18,-13,4.24,.6,-.1,.6,.002,.4)
for m,g in((26,.30),(27,.16),(33,.18)): put(strings(m,2.2,.5,360,.6),19.6,g,0,.5)
# ================= the faces in the floor
for m,g in((38,.16),(39,.11),(45,.11),(50,.07),(51,.06)): put(strings(m,4.2,1.8,700,.8),21.5,g,pan(m),.7)
for m in(50,53,57,63): put(choir(m,3.6,1.7,.9,1),21.9,.040,pan(m),1.2)
fx('lantern',21.9,-21,3.4,1.2,.3,.45,.02,.5);put(boom(3.6,26,55),23.0,.19,0,.8);fx('breath',23.35,-20,1.28,.7,0,.5,.01,.3);fx('pebbles',22.6,-27,5.4,2.,-.3,.5,.1,.8)
# ================= stone climbs: a heart that slows, a chord that tightens
for i,b in enumerate((25.05,26.20,27.45,28.85)): fx('heart',b,-9+i,1.6,1.15,0,.15,.01,.3,1.-.04*i)
fx('grind',25.15,-19,2.,3.4,.2,.35,.8,.3,.72);fx('grind',28.3,-13,9.5,2.3,-.2,.35,.3,.1,.72)
for i,(b,a) in enumerate(((25.7,1.46),(26.5,1.98),(27.3,2.5),(27.9,11.27),(28.7,11.5),(29.3,12.2),(29.75,12.55),(30.1,2.5),(30.4,12.75),(30.62,11.5),(30.8,13.1))): fx('crack',b,-20+i*.9,a,.45,.5*(-1)**i,.4,.002,.2,1.-.02*i)
for j,(b,ms) in enumerate(((25.,(38,45,50)),(26.7,(39,46,51)),(28.4,(41,48,53,56)),(29.8,(44,50,56,62,68)))):
    d=(1.95,1.95,1.6,1.32)[j]
    for m in ms: put(strings(m,d,.35,900+500*j,.22),b,.15+.03*j,pan(m),.5)
for k in range(0,24,2 if SHORT else 1): put(stac(50+(0,1,3,6)[k%4]+(k//8)*3,.3,1500+60*k),28.4+k*.1125,.035+.006*k,.4*(-1)**k,.35)
put(shimmer(1.,(69,74,81),22,True),30.05,.12,0,.9);put(rise(1.5,250,6500),29.6,.16,0,.3)
# ================= she breaks it, she steps, and there is nothing at all
b=A['step']+.12;fx('burst',b,-3,5.45,.5,0,.5,.001,.2);fx('burst',b+.02,-5,2.14,1.5,.1,.5,.001,.6);fx('slab',b,-6,.22,.8,-.1,.5,.001,.4,.85);put(boom(3.4,28,80),b,.50,0,.7);put(taiko(1.6,54),b,.42,0,.6);fx('pebbles',b+.2,-11,.2,1.1,.3,.5,.01,.3)
for m in(50,57,62,65,69): put(strings(m,1.25,.03,2600,.12),b,.16,pan(m),.5)
fx('breath',31.75,-15,2.46,.6,0,.2,.01,.1)
# ================= the stone under her foot: the last note of the phrase
L_=A['land']+.22;fx('slab',L_,-2,4.24,2.2,0,.6,.001,.9);fx('thud2',L_,-4,2.93,.9,.1,.6,.001,.4,.8);put(boom(4.5,27,85),L_,.62,0,.9);put(taiko(1.8,48),L_,.45,0,.7);fx('pebbles',L_+.25,-19,2.0,1.6,.3,.6,.02,.8)
put(piano(74,4.5,.55),34.62,.40,.1,.9);put(piano(62,4.5,.4),34.63,.22,-.1,.9);fx('breath',34.85,-23,3.36,.7,0,.4,.05,.3)
put(strings(38,3.2,1.4,700,.5),34.5,.20,0,.6);put(strings(57,3.0,1.6,1000,.4),34.8,.10,.3,.7);phrase(35.95,(62,66,69),.46,.26)
# ================= the bridge
for b,g in((35.95,-6),(37.0,-6)): fx('slab',b,g,.21,1.4,.1,.5,.001,.6,.95);put(boom(2.,34,80),b,.30,0,.5)
fx('grind',36.2,-24,12.6,1.2,0,.4,.1,.4)
BL=(1.38,3.07,4.41,7.9,9.8,13.22);T0=A['bridge']+2.
for i in range(0,46,2 if SHORT else 1): b=T0+i*.075;fx('blocks',b,-11-.18*i,BL[i%6],.20,.6*np.sin(i*.9),.45,.001,.12,.82+.014*i)
for m,g in((38,.2),(45,.16),(50,.16),(57,.14)): put(strings(m,1.0,.8,1800,.1),36.85,g,pan(m),.6)
put(rise(1.2,250,5200),36.62,.12,0,.4)
CH=((37.8,1.9,(26,38,45,50,57,62,66,69)),(39.7,1.65,(23,35,47,54,59,62,66,71)),(41.3,1.75,(31,43,50,55,59,62,67)),(43.05,1.55,(33,45,52,57,61,64,69)),(44.6,2.,(26,38,45,50,57,62,66,69)),(46.6,1.5,(23,35,47,54,59,62,66,74)),(48.1,1.5,(31,43,50,55,59,67,71)),(49.6,1.5,(33,45,52,57,61,69,73)))
for j,(b,d,ms) in enumerate(CH):
    q=.62 if j in(2,3) else 1.
    for m in ms[1:]: put(strings(m,d+.55,.12 if j in(0,4) else .3,2300 if q==1 else 1300,.6),b,.115*q,pan(m),.7)
    put(np.stack([flt(c,24,2200) for c in brass(ms[0]+12,d+.3,.08,.9*q)]),b,.17*q,0,.6);put(np.stack([flt(c,24,900) for c in brass(ms[0],d+.3,.05,.5)]),b,.16*q,0,.4)
    if j!=2:
        for m in ms[-4:]: put(choir(m,d+.7,.35,.8,0),b,.050*q,pan(m)*1.3,1.1)
    if q==1: put(taiko(1.7,52),b,.38 if j in(0,4) else .28,0,.6);put(taiko(1.1,80),b+d*.5,.15,.25,.6);put(taiko(1.1,80),b+d*.75,.13,-.25,.6)
put(boom(4.,27,80),37.8,.42,0,.8)
for b,m,d,g in((37.8,74,1.0,1),(38.75,78,.9,1),(39.7,81,1.25,1),(40.9,78,.5,.9),(41.3,79,1.1,.6),(42.3,74,.8,.6),(43.05,76,.8,.6),(43.8,73,.8,.6),(44.6,74,2.0,1),(46.6,78,.8,1),(47.35,81,.8,1),(48.1,83,1.1,1),(49.1,81,.55,1),(49.6,79,.8,1),(50.35,76,.8,1)):
    put(strings(m,d+.45,.09,3400,.4),b,.15*g,.12,.8);put(strings(m-12,d+.45,.09,2600,.4),b,.13*g,-.12,.8);put(piano(m,2.6,.6),b,.17*g,.1,.6)
# ================= the old one thaws, the foot comes down, they all walk
for i,(b,a) in enumerate(((41.7,1.48),(41.95,2.52),(42.25,11.5),(42.5,12.57),(42.8,13.12))): fx('crack',b,-15,a,.4,.3*(-1)**i,.4,.002,.2)
fx('pebbles',42.3,-20,3.3,1.3,-.2,.5,.03,.6);fx('breath',42.75,-22,.08,.8,-.1,.4,.02,.3)
fx('crack',43.7,-14,12.55,.6,0,.4,.002,.2);fx('grind',43.75,-20,12.4,.8,0,.3,.1,.2);fx('slab',44.6,-3,6.83,1.2,0,.6,.001,.6);put(boom(3.4,28,82),44.6,.45,0,.8);fx('pebbles',44.75,-19,.8,1.2,.3,.5,.02,.6)
fx('crowd',45.6,-11,2.3,5.5,0,.3,.25,.6)
# ================= the card
put(ring((62,69,74,78,81),3.4),51.1,.16,0,1.1);put(piano(38,3.6,.6),51.12,.42,0,.8);put(piano(62,3.6,.5),51.12,.26,0,.8);put(piano(74,3.6,.5),51.70,.30,.1,.9)
for m,g in((26,.18),(38,.18),(45,.12),(50,.10),(54,.07)): put(strings(m,2.5,.2,900,1.6),51.1,g,pan(m),.7)
# ================= every word its own breath
W=json.loads(sp.run([sys.executable,'-c',f"import sys,runpy,json;sys.argv=['film','x','x',{('en30' if SHORT else 'en')!r}];g=runpy.run_path({ME+'/film.py'!r},run_name='w');print('@'+json.dumps([[q['a'],q['b'],float(q['x']),q['mat'],q.get('tr')==.22] for q in g['WORDS']]))"],capture_output=True,text=True).stdout.split('@')[1])
RAW=True
for a_,e_,x_,mat,sm in W:
    b=a_+.09;p=float(np.clip((x_-540)/540,-.7,.7));put(whoosh(.42,1000,5200,.5),b-.2,.045 if sm else .085,p,.5,'txt')
    if mat=='gold' and not sm: put(bell(int(r.choice((74,78,81,86))),2.,.35),b,.07,p,1.,'txt');put(shimmer(.7,(74,81,86),18,False),b,.09,p,1.,'txt')
    if not sm: t=t_(.8);put(np.stack([flt(c,500,4200,4) for c in whoosh(.8,3400,480,.22)])*np.exp(-t*1.8),e_-.06,.07,p,.8,'txt')
# ================= MIX
q=np.random.default_rng(8);n=int(2.6*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*2.6);ir=np.stack([flt(c,170,5400) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
def knots(*k): t=np.arange(N)/SR;x,y=zip(*k);x=[WP(v) for v in x];return dB(np.interp(t,x,y))
cut=lambda x:x*np.interp(np.arange(x.shape[1])/SR,(0,WP(32.4)-.12,WP(32.4)+.01,WP(33.82)-.08,WP(33.82)-.02,999),(1,1,0,0,1,1))   # the silence: nothing, not even the hall
wet=np.stack([fftconvolve(BUS['hall'][c],ir[c]) for c in(0,1)]);z_=int(WP(33.6)*SR);wet2=np.stack([fftconvolve(np.r_[np.zeros(z_),BUS['hall'][c][z_:]],ir[c]) for c in(0,1)]);wet=np.concatenate([wet[:,:z_],wet2[:,z_:]],1)[:,:N]
mix=(BUS['dry'][:,:N]*knots((0,0),(13.9,0),(14.6,-3),(18.3,-5),(19.5,-1),(31,0),(41.2,0),(51.1,0),(60,0))+BUS['sfx'][:,:N]+BUS['txt'][:,:N]+wet*.30)*knots((0,1.),(13,1.),(14.5,9. if SHORT else 4.),(19,10. if SHORT else 4.5),(24.9,5),(28.4,5),(31.,3.5),(31.1,1),(37.7,1),(60,1))
mix=np.tanh(cut(mix)*.80);z=int(.6*SR);mix[:,-z:]*=np.linspace(1,0,z)**1.4
wavfile.write(sys.argv[2],SR,(mix.T/np.abs(mix).max()*.89*32767).astype('i2'));h=SR//2;L=20*np.log10(np.sqrt((mix[:,:mix.shape[1]//h*h].reshape(2,-1,h)**2).mean((0,2)))+1e-6)
for i in range(0,len(L),12): print(f'{i/2:5.1f}',' '.join('%4d'%v for v in L[i:i+12]))
