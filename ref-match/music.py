"""Synthesised score: a quiet 48 s piece in A minor, timed to the edit. No samples."""
import numpy as np, wave
SR=48000;B=1.0;D=48.0;N=int(D*SR);PAD=SR*6;r=np.random.default_rng(8)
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
# beats are seconds here. Felt piano, low strings, a music box, a ticking clock.
def felt(m,d=4.5,v=.35): x=piano(m,d,v);return flt(x,60,1500+m*14)
def note(m,b,g=.5,pan=0): put(felt(m),b,g,pan,.75);put(flt(ns(.05),100,900)*np.exp(-T(.05)*80)*.25,b,g*.35,pan,.1)
ch=[(0,5,(45,52,57,60)),(5,4,(41,53,57,60)),(9,3,(43,50,55,59)),(14.1,3.9,(41,53,57,64)),(18,3,(48,55,60,64)),(24.4,3.3,(38,50,53,57)),(27.6,4,(41,53,57,60)),(31.6,4,(43,55,59,62)),(35.5,3.2,(45,52,57,60)),(38.7,3,(40,52,55,59)),(41.7,6,(41,48,53,57))]
for b,d,c in ch:
    for i,m in enumerate(c): put(strings(m,d+1.4,1.3,1300),b,.036,.4*(-1)**i,.7)
arp={0:(57,64,69,72,71,69),5:(53,60,65,69,67,65),9:(55,62,67,71,69,67),14.2:(53,60,65,72,71,69),18:(60,67,72,76,74,72),24.5:(50,57,62,65,64,62),27.7:(53,60,65,69,72,69),31.7:(55,62,67,71,74,71)}
for b,ns_ in arp.items():
    for i,m in enumerate(ns_): note(m,b+.25+i*.5,.30-.02*(i%3),-.25+.1*i)
for b,m in((1.0,76),(2.5,74),(3.2,72),(4.6,71),(6.2,69),(8.6,72),(10.2,74),(14.2,76),(15.7,77),(16.8,76),(18,79),(19.2,76),(24.8,74),(26,72),(28.3,77),(29.7,76),(30.8,72),(32.4,74),(33.8,71)): note(m,b,.50,.12)
# the clock: it runs, slows and stops with the hands
b=5.1;g=.16
while b<8.3: put(tick(.05,2900),b,.34,.3,.2);put(tick(.05,2100),b+g/2,.22,-.3,.2);b+=g;g*=1.14
for i,m in enumerate((81,84,88,84,81,76)): put(bell(m,2.2),5.4+i*.42,.10,.4*(-1)**i,.9)
# cards, coin
for b,p in((.5,-.5),(1.0,.2),(1.6,.5),(2.5,0)): put(whoosh(.55,2400),b,.16,p,.4)
for i in range(9): put(bell(97,.5)*.8,12.0+i*.25+.01*i*i,.09*(1-i*.06),.2,.8)
put(boom(3,.6),11.72,.42,0,.6);put(boom(4,.6),14.1,.45,0,.8);put(suck(1.0),13.1,.22,0,.4);put(whoosh(.9,2600),17.4,.30,-.3,.5)
# recap: a heart, and nothing else
for b in(20.7,21.35,21.8,22.15,22.55,22.9,23.3): put(boom(.5)*.7,b,.42,0,.35)
put(rise(1.4,200,3000),19.5,.12,0,.5)
put(whoosh(.8,2200),27.25,.26,.3,.4);put(whoosh(.7,1800),29.75,.16,0,.4)
# words alone, then the window
for b,m in((36.0,69),(36.7,72),(38.2,71),(38.8,64),(40.2,67),(41.9,65),(42.6,69),(43.3,72),(44.2,76),(45.4,74),(46.2,69)): note(m,b,.52,0)
for b,m in((41.9,41),(44.2,48),(46.2,45)): note(m,b,.42,-.2)
put(boom(4,.5),41.7,.30,0,.7)
air=flt(ns(48),300,2600);put(air*np.minimum(1,T(48)/2),0,.0085,0,0)
t=T(3.6);ir=np.stack([flt(ns(3.6),160,4200)*np.exp(-t*1.55) for _ in(0,1)]);n=wet.shape[1]+ir.shape[1]
out=np.stack([dry[c]+np.fft.irfft(np.fft.rfft(wet[c],n)*np.fft.rfft(ir[c],n),n)[:dry.shape[1]]*.026 for c in(0,1)])[:,:N]
out/=np.percentile(abs(out),99.8);out=np.tanh(out*.85)*.80;f=int(2.6*SR);out[:,-f:]*=np.linspace(1,0,f)**1.6
w=wave.open('score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out.T*32767).astype('<i2').tobytes());w.close()
