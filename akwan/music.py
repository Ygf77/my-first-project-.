"""Synthesised score: 100 BPM, 51 beats, 30.6 s, D minor. No samples."""
import numpy as np, wave
SR=48000;B=.6;D=30.6;N=int(D*SR);PAD=SR*6;r=np.random.default_rng(8)
dry=np.zeros((2,N+PAD));wet=np.zeros((2,N+PAD))
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def put(x,b,g=1,pan=0,rv=.3):
    i=int(b*B*SR); x=x[:dry.shape[1]-i]
    for c,q in((0,min(1,1-pan)),(1,min(1,1+pan))): dry[c,i:i+len(x)]+=x*g*q; wet[c,i:i+len(x)]+=x*g*q*rv
def flt(x,lo=0,hi=20000):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F/=np.sqrt(1+(f/hi)**6)
    if lo:F*=(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(F,len(x))
ns=lambda d:r.standard_normal(int(d*SR))
def piano(m,d=3.5,v=1):
    t=T(d);f=hz(m);s=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t+r.random()*6)*np.exp(-t*(.9+.55*k)*(f/260)**.4)/k**(1.7-.5*v) for k in range(1,9)); return (s*(1-np.exp(-t*500))+flt(ns(d),200,1400)*np.exp(-t*70)*.10)*.5
def strings(m,d,a=.9,cut=2600):
    t=T(d);s=sum(2*((hz(m)*2**(c/1200)*t+.0009*np.sin(2*np.pi*(5+.3*k)*t)*np.minimum(1,t/1.2)+r.random())%1)-1 for k,c in enumerate((-11,-5,0,6,12)))/4; e=np.minimum(1,t/a)*np.minimum(1,(d-t)/min(.9,d/3)); return flt(s,90,cut)*e
def choir(m,d):
    t=T(d);s=sum(2*((hz(m)*2**(c/1200)*t+.0014*np.sin(2*np.pi*(4.7+.4*k)*t)+r.random())%1)-1 for k,c in enumerate((-14,-6,0,7,15)))/4; F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/SR); H=sum(g*np.exp(-((f-c)/w)**2) for c,w,g in((720,130,1),(1150,150,.6),(2700,300,.22),(300,200,.5))); return np.fft.irfft(F*H,len(s))*np.minimum(1,t/1.1)*np.minimum(1,(d-t)/1.2)*2
def oud(m,d=1.0):
    p=int(SR/hz(m));n=int(d*SR);b=flt(r.uniform(-1,1,p),0,5000);o=np.zeros(n+p);o[:p]=b;i=p
    while i<n+p: e=min(i+p-1,n+p);a=i-p;o[i:e]=.5*(o[a:a+e-i]+o[a+1:a+1+e-i])*.996;i=e
    return np.tanh(o[p:]*2.6)*.55
def bell(m,d=2.4): t=T(d);return sum(np.sin(2*np.pi*hz(m)*k*t)*np.exp(-t*q)*g for k,q,g in((1,1.8,1),(2.76,3.4,.45),(5.4,6,.25),(8.9,10,.12)))*.35
def boom(d=3.5,g=1): t=T(d);return (np.tanh(np.sin(2*np.pi*np.cumsum(32+95*np.exp(-t*8))/SR)*2.4)*np.exp(-t*1.4)+flt(ns(d),30,900)*np.exp(-t*4)*1.2+flt(ns(d),1800)*np.exp(-t*13)*.22)*g
def taiko(d=1.1): t=T(d);return np.tanh(np.sin(2*np.pi*(72*t+1.6*(1-np.exp(-t*30))))*2)*np.exp(-t*5)+flt(ns(d),150,1800)*np.exp(-t*32)*.7
def tick(d=.06,c=3800): t=T(d);return flt(ns(d),c*.7,c*1.5)*np.exp(-t*110)
def rise(d,a=250,b=7000):
    n=int(d*SR);x=ns(d);o=np.zeros(n);K=20
    for i in range(K): s,e=n*i//K,n*(i+1)//K;c=a*(b/a)**(i/K);o[s:e]=flt(x,c*.6,c*1.5)[s:e]
    return o*np.linspace(0,1,n)**2.4*1.3
def suck(d=1.4): return (flt(ns(d),400,6000)*np.linspace(0,1,int(d*SR))**4)*.9
def whoosh(d=.9,c=1400): t=np.linspace(0,1,int(d*SR));return flt(ns(d),c*.4,c*2)*np.sin(np.pi*t**.55)**2
def heart(b,g=.6): put(boom(.45)*.8,b,g,0,.2);put(boom(.4)*.55,b+.42,g,0,.2)
# --- bed: Dm Bb Gm A | per world
ch=[(0,6.6,(38,50,57,62,65)),(6.6,6,(34,46,53,58,65,69)),(12.4,5.8,(43,50,55,58,62,70)),(18,5,(45,52,57,61,64,70)),(23,5,(46,53,58,62,65,74)),(28,4,(43,55,58,65,69))]
for b,d,c in ch:
    for i,m in enumerate(c): put(strings(m,d*B+.9,1.0 if b else 2.2,1500+b*50),b,.052+.0012*b,(-1)**i*.35,.5)
    put(np.sin(2*np.pi*hz(c[0])*T(d*B))*np.minimum(1,T(d*B)*4)*np.minimum(1,(d*B-T(d*B))*3),b,.16,0,0)
for b in(0,2,4):heart(b,.5)
for b,m in((.9,69),(2,74),(2.75,77),(3.5,76),(4.2,74),(5,69),(5.6,70)):put(piano(m),b,.42,.12,.6)
# star: broken triplets that swirl
sw=[58,65,70,74,77,74,70,65]
for i in range(30): put(piano(sw[i%8]+(12 if i%16>11 else 0),1.8,.6),7+i*.1667*1.0,.19+.004*i,.6*np.sin(i*.5),.6)
for b,m in((8.7,77),(9.7,81),(10.4,82),(11.2,81)):put(bell(m),b,.30,-.2,.8);put(piano(m-12),b,.38,.1,.5)
# wave: sea and drums
x=flt(ns(6.4*B),80,1500);t=np.linspace(0,1,len(x));put(x*np.sin(np.pi*t)**1.3*(.6+.4*np.sin(t*17)),12.2,.42,0,.3)
for b in(12.6,14,14.75,15.5,16,16.5,17,17.25,17.5,17.75):put(taiko(),b,.55,.25*(-1)**int(b*4),.45)
for b,m in((13.8,74),(14.8,79),(15.4,77),(16.1,74),(16.8,70)):put(piano(m),b,.45,0,.5);put(piano(m-12),b,.3,0,.5)
# queen: hijaz on A
for b,m in((18.7,69),(19.1,70),(19.35,73),(19.9,74),(20.4,73),(20.65,70),(20.9,69),(21.5,76),(21.9,74),(22.15,73),(22.4,70)):put(oud(m-12),b,.55,-.2,.45);put(oud(m,.7),b,.2,.3,.5)
for b in(18,19.5,20,21,22,22.5):put(taiko(.7),b,.33,0,.4)
for i in range(18):put(tick(.08,5200),18.5+i*.25,.20 if i%2 else .32,.4,.2)
# stars: clockwork + celesta
for i in range(20):put(tick(.05,2600 if i%2 else 3400),23+i*.25,.42,.5*(-1)**i,.15)
for i,m in enumerate((82,86,89,94,93,89,86,81,82,84,89,86)):put(bell(m,1.8),23.6+i*.375,.17,.5*np.sin(i),.8)
for b,m in((24.1,74),(24.7,77),(25.5,82),(26.4,81)):put(piano(m),b,.45,0,.5);put(piano(m-24),b,.35,0,.4)
# circles: syncopated mallets
for i,m in enumerate((67,70,74,77,81,77,74,79,82,86,82,79)):put(bell(m,1.1),28.2+i*.333,.24,.7*np.sin(i*1.7),.5);put(piano(m-24,1.0),28.2+i*.333,.24,0,.3)
for b in(28,29,29.67,30.33,31,31.5):put(taiko(.8),b,.42,0,.4)
# falling
t=T(4.3*B);put(np.sin(2*np.pi*np.cumsum(900*2**(-t/ (4.3*B)*2.6))/SR)*np.linspace(.2,1,len(t))*np.minimum(1,(t[-1]-t)*20),32,.10,0,.8)
for i in range(9):put(whoosh(.5,900+i*260),32+i*.45,.42,.7*(-1)**i,.4);put(piano(81-i*3,1.4),32.1+i*.45,.36,-.5*(-1)**i,.6)
for m in(33,45,52,57,61):put(strings(m,4.4*B,.5,2200),32,.07,0,.4)
# match cuts: every hit is a universe
hits=[36+i/3 for i in range(9)]
for i,b in enumerate(hits):put(taiko(.5),b,.45+.04*i,.3*(-1)**i,.25);put(tick(.09,1800+i*450),b,.5,0,.1);put(strings(57+[0,1,4,5,7,8][i%6]+12*(i//6),.3,.01,6000),b,.13,0,.3)
put(rise(3*B),36,.6,0,.3)
# the empyrean
put(boom(4),39,.85,0,.7)
for b,d,c in((39.1,3.2,(50,57,62,65,69,74)),(42,3.2,(46,58,62,65,70,77))):
    for i,m in enumerate(c):put(choir(m,d*B+1),b,.20,.5*(-1)**i,.9);put(strings(m,d*B+.8,.6,3600),b,.055,-.4*(-1)**i,.6)
for b,m in((40.4,77),(41,76),(41.4,81),(42.4,82),(43.2,86)):put(piano(m,3),b,.5,0,.7);put(piano(m-12,3),b,.35,0,.6)
put(rise(2.6*B,300,9000),42.45,.5,0,.4)
# home
for i,m in enumerate((38,50,57,62,66,69)):put(strings(m,5.2*B,1.2,2000),45.8,.055,.4*(-1)**i,.7)
heart(46.4,.5);heart(48.05,.62)
for b,m in((46.3,69),(47.2,74),(47.6,77),(48.05,78),(48.05,62),(48.05,50),(49,81)):put(piano(m,5),b,.5,.1,.8)
# portals: breath in, then impact
for b,g in((7,.6),(12.6,.75),(18,.65),(23,.6),(28,.6),(32,.6),(45.05,.95)):put(suck(1.25),b-1.25/B,.5,0,.2);put(boom(3,g),b,.85,0,.55);put(whoosh(1.0,1800),b-.35,.4,0,.5)
t=T(2.9);ir=np.stack([flt(ns(2.9),180,5200)*np.exp(-t*2.0) for _ in(0,1)]);n=wet.shape[1]+ir.shape[1]
out=np.stack([dry[c]+np.fft.irfft(np.fft.rfft(wet[c],n)*np.fft.rfft(ir[c],n),n)[:dry.shape[1]]*.020 for c in(0,1)])[:,:N]
# hold the breath before 39
a,b=int(38.86*B*SR),int(39*B*SR);out[:,a:b]*=np.linspace(1,0,b-a)**2
out/=np.percentile(abs(out),99.7);out=np.tanh(out*.95)*.80;f=int(1.0*SR);out[:,-f:]*=np.linspace(1,0,f)**1.5
w=wave.open('score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out.T*32767).astype('<i2').tobytes());w.close()
print(' '.join(f'{k}:{20*np.log10(np.sqrt((out[:,int(k*B*SR):int((k+3)*B*SR)]**2).mean())+1e-9):.0f}' for k in range(0,51,3)))
