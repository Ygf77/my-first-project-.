"""Synthesised score for nott: 144 BPM, 48 beats, 20 s. Everything here is generated, no samples."""
import numpy as np, wave
SR=48000; B=60/144; N=int(20.0*SR); rng=np.random.default_rng(3)
mixL=np.zeros(N+SR*4); mixR=np.zeros_like(mixL); send=np.zeros_like(mixL); duck=np.ones_like(mixL)
T=lambda d:np.arange(int(d*SR))/SR
def put(x,beat,g=1,pan=0,rev=0):
    i=int(beat*B*SR); x=x[:len(mixL)-i]; mixL[i:i+len(x)]+=x*g*min(1,1-pan); mixR[i:i+len(x)]+=x*g*min(1,1+pan); send[i:i+len(x)]+=x*g*rev
def filt(x,lo=0,hi=24000):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(f/hi)**6)**.5
    if lo: F*=(f/lo)**3/(1+(f/lo)**6)**.5
    return np.fft.irfft(F,len(x))
noise=lambda d:rng.standard_normal(int(d*SR))
def kick(d=.42,f=48,p=170,dr=2.2): t=T(d); ph=2*np.pi*np.cumsum(f+p*np.exp(-t*38))/SR; return np.tanh(np.sin(ph)*dr)*np.exp(-t*7)+filt(noise(d),2500)*np.exp(-t*400)*.5
def snare(d=.28): t=T(d); return np.tanh((np.sin(2*np.pi*(190+90*np.exp(-t*60))*t)*np.exp(-t*22)*.9+filt(noise(d),1300,11000)*np.exp(-t*17)*.9)*1.7)*.8
def clap(d=.3): t=T(d); e=sum(np.where(t>=o,np.exp(-np.clip(t-o,0,9)*(120 if o<.03 else 18)),0) for o in(0,.011,.022,.032)); return filt(noise(d),900,7000)*e*.8
def hat(d=.05): t=T(d); return filt(noise(d),7500)*np.exp(-t*(3.2/d))*.5
def bass(m,d,dr=3.5,wob=0):
    t=T(d); f=440*2**((m-69)/12); s=np.sin(2*np.pi*f*t)+.5*np.sign(np.sin(2*np.pi*f*t))*(0.55+.45*np.sin(2*np.pi*wob*t) if wob else .35); return filt(np.tanh(s*dr),0,1500)*np.minimum(1,t*300)*np.minimum(1,(d-t)*60)
def saw(m,d,det=.12,cut=5000):
    t=T(d); s=sum(2*((440*2**((m+k*det-69)/12)*t+rng.random())%1)-1 for k in(-1,-.4,0,.5,1))/3; return filt(s,120,cut)
def pluck(m,d=.5): # oud-ish Karplus string
    p=int(SR/(440*2**((m-69)/12))); n=int(d*SR); b=filt(rng.uniform(-1,1,p),0,6000); o=np.zeros(n+p); o[:p]=b
    for i in range(p,n+p,p-1 or 1):
        e=min(i+p-1,n+p); a=i-p; o[i:e]=.5*(o[a:a+e-i]+o[a+1:a+1+e-i])*.996
    return np.tanh(o[p:]*3)*.6
def chip(m,d,duty=.25): t=T(d); return np.where((440*2**((m-69)/12)*t)%1<duty,1.,-1.)*np.minimum(1,(d-t)*80)*.33
def dum(d=.4): t=T(d); return np.sin(2*np.pi*(82+55*np.exp(-t*45))*t)*np.exp(-t*10)+filt(noise(d),300,1500)*np.exp(-t*90)*.4
def tek(d=.12): t=T(d); return filt(noise(d),1500,7000)*np.exp(-t*60)*.7+np.sin(2*np.pi*760*t)*np.exp(-t*55)*.5
def riser(d,a=300,b=9000):
    n=int(d*SR); x=noise(d); o=np.zeros(n); K=24
    for i in range(K):
        s,e=n*i//K,n*(i+1)//K; c=a*(b/a)**(i/K); o[s:e]=filt(x,c*.6,c*1.6)[s:e]
    t=np.linspace(0,1,n); return o*t**2*1.6+np.sin(2*np.pi*np.cumsum(180*(6**t))/SR)*t**3*.25
def whoosh(d=.6,c=1800): t=np.linspace(0,1,int(d*SR)); return filt(noise(d),c*.4,c*1.8)*np.sin(np.pi*t**.6)**2
def boom(d=3.2): t=T(d); ph=2*np.pi*np.cumsum(30+120*np.exp(-t*9))/SR; return np.tanh(np.sin(ph)*3.2)*np.exp(-t*1.5)*1.1+filt(noise(d),40,2600)*np.exp(-t*4.5)*1.1+filt(noise(d),2500)*np.exp(-t*11)*.5
def glitch(beat,n=6,g=.35):
    for i in range(n):
        d=.012+rng.random()*.03; put(np.sign(np.sin(2*np.pi*rng.choice([220,440,880,1760,3300])*T(d)))*.6+rng.standard_normal(int(d*SR))*.3,beat+i*.125*rng.choice([1,.5]),g,rng.uniform(-.8,.8))
def kk(b,g=1): put(kick(),b,.95*g); i=int(b*B*SR); n=int(.22*SR); duck[i:i+n]=np.minimum(duck[i:i+n],np.linspace(.3,1,n))
def drums(a,e,hats=4,g=1):
    b=a
    while b<e-.01:
        p=(b-a)%4
        if p in(0,1.5,2.75): kk(b,g)
        if p in(1,3): put(snare(),b,.62*g,0,.12); put(clap(),b,.4*g,.1,.2)
        put(hat(.09 if (p*2)%2==1 else .045),b,.3*g,.25*(-1)**int(b*4)); b+=.25 if hats==4 else .5
    for i in range(6): put(hat(.03),e-.75+i*.125,.16+.05*i,.3)
bed=np.zeros((2,len(mixL)))
def pad(ns,a,d,g=.12,cut=2500):
    for k,n in enumerate(ns):
        for c in(0,1):
            x=saw(n,d*B,.14,cut); t=np.linspace(0,1,len(x)); x*=np.minimum(1,t*12)*np.minimum(1,(1-t)*16); i=int(a*B*SR); bed[c,i:i+len(x)]+=x*g
# D hijaz: D Eb F# G A Bb C
# 1 rooftop
pad([38,50,57,62],0,6,.12,900); w=filt(noise(6.2*B),200,900); w*=.6+.4*np.sin(np.linspace(0,14,len(w))); put(w,0,.10,0,.3)
for b in(0,1,2,3,4,5): put(kick(.3,44,30,1.2),b,.5); put(kick(.3,44,30,1.2),b+.28,.3)
for b,m in((.5,74),(1,75),(1.5,78),(2,79),(2.75,78),(3,75),(3.5,74),(4.5,69),(5,70),(5.5,74)): put(pluck(m,.9),b,.30,.2,.6)
for b in(4.55,5.25): put(boom(1.2),b,.32,0,.3)
put(riser(2.1*B*1.15),3.65,.4); put(whoosh(.5,1200),6.35,.6,0,.3); put(boom(1.4),7.2,.6,0,.4); put(riser(.8*B,900,12000),7.2,.45)
# 2 drop
put(boom(1.8),8,.75,0,.3); drums(8,16)
for i,(b,m,d) in enumerate([(8,26,1.4),(9.5,26,.45),(10,30,.9),(11,31,.9),(12,26,1.4),(13.5,33,.45),(14,34,.9),(15,30,.9)]): put(bass(m+0,d*B,4,5 if i%2 else 0),b,.42)
for b0 in(8,12):
    for b,m in((0,74),(.75,75),(1.5,78),(2,81),(2.5,79),(3,78),(3.5,75)): put(saw(m,.34*B,.18,7000)*np.linspace(1,.2,int(.34*B*SR)),b0+b,.27,-.2,.35)
pad([50,57,62,66],8,8,.075,3500); put(whoosh(.7),12,.4,.3); glitch(15,8)
# 3 papyrus: darbuka maqsum + oud
put(boom(1),16,.4,0,.4)
for bar in(16,18,20):
    for b,f in((0,dum),(.25,tek),(.5,tek),(1,dum),(1.5,tek),(1.75,tek)): put(f(),bar+b,.75 if f is dum else .5,.15 if f is tek else 0,.18); 
    kk(bar,.75); kk(bar+1,.6); put(clap(),bar+1.5,.25,0,.2)
for b,m in((0,62),(.25,63),(.5,66),(.75,67),(1,69),(1.5,67),(1.75,66),(2,70),(2.5,69),(2.75,67),(3,66),(3.25,67),(3.5,66),(3.75,63),(4,62),(4.25,66),(4.5,69),(4.75,70),(5,72),(5.25,70),(5.5,69),(5.75,66)): put(pluck(m,.7),16+b,.52,-.15,.25); put(pluck(m+12,.4),16+b,.2,.35,.25)
pad([38,50,57],16,6,.09,1300); put(bass(26,1.8*B,2.5),16,.3); put(bass(26,1.8*B,2.5),18,.3); put(bass(31,.9*B,2.5),20,.3); put(bass(30,.9*B,2.5),21,.3); glitch(21,8)
# 4 ink: big drums, dirt
for b in(22,22.75,23.5,24,25,25.75,26.5,27,27.25,27.5,27.75): put(np.tanh(dum(.6)*3),b,.62,0,.35); kk(b,.55)
for b in(23,25,26,27): put(snare(),b,.6,0,.45)
for b,m in((22,26),(23,27),(24,26),(25,26),(26,33),(27,30)): put(np.tanh(saw(m+12,.92*B,.2,2600)*6)*.6,b,.33); put(bass(m,.92*B,5,8),b,.3)
for b in(22,23.5,25,25.8,27): put(whoosh(.28,5000),b,.55,rng.uniform(-.7,.7),.2)
glitch(27.1,8)
# 5 8-bit
seq=[74,78,81,86,75,79,82,87,78,81,84,90,79,82,86,91,81,86,90,93]
for i,m in enumerate(seq): put(chip(m,.22*B),28+i*.25,.46,.25*(-1)**i); 
for b in np.arange(28,33,.5): put(chip(38 if int(b)%2 else 43,.4*B,.5),b,.5); put(np.repeat(noise(.05),1)[::1]*np.linspace(.5,0,int(.05*SR)),b+.25,.3)
for b in(28,29,30,31): kk(b,.7)
for b in(29,31): put(np.repeat(rng.uniform(-1,1,400),12)*np.linspace(.6,0,4800),b,.5)
for b in(28.6,29.6,30.6): put(np.concatenate([chip(83,.06),chip(88,.22)*np.linspace(1,0,int(.22*SR))]),b,.4,.3)
for i in range(6): put(chip(74-i*2,.1),32.2+i*.13,.5)
# 6 collision
put(boom(1.4),33,.55,0,.3); drums(33,37,4,1.05)
for i in range(20): put(chip(seq[i],.2*B),33+i*.25,.2,.6*(-1)**i); put(pluck([62,63,66,67,69,70,69,66][i%8]+12*(i//8%2),.4),33+i*.25,.36,-.4*(-1)**i,.2)
for i,m in enumerate((26,30,31,33,34)): put(bass(m,.95*B,5,6+i*2),33+i,.4); pad([50+m-26,57+m-26,62+m-26],33+i,1,.09,3000+i*1500)
for i in range(8): put(snare(),36+i*.25,.25+.05*i,0,.2)
put(riser(5*B,200,12000),33,.6); glitch(36,14,.4)
# 7 held breath
put(kick(.35,44,30,1.2),38.25,.55,0,.3); put(kick(.35,44,30,1.2),38.55,.35,0,.3); put(filt(noise(2*B),2500,6000)*np.linspace(.02,.22,int(2*B*SR)),38,.35); t=T(1.6*B); put(np.sin(2*np.pi*np.cumsum(np.linspace(1500,480,len(t)))/SR)*np.linspace(.3,1,len(t)),38.4,.10,0,.6)
# 8 BOOM
put(boom(4),40,1.25,0,.55); put(boom(1.6),40.3,.5,0,.3); drums(42,45); 
for b,m,d in((41,26,.9),(42,26,1.4),(43.5,30,.45),(44,31,.95),(45,26,2.8)): put(bass(m,d*B,4.5,0),b,.45)
for b,m in((42,74),(42.75,75),(43.5,78),(44,81),(44.5,82),(45,86)): put(saw(m,(.34 if b<45 else 2.4)*B,.2,8000)*np.linspace(1,.05,int((.34 if b<45 else 2.4)*B*SR)),b,.27,.15,.45); put(pluck(m,.8),b,.3,-.3,.4)
pad([50,57,62,66],41,4,.085,3600); pad([38,50,57,62,66,74],45,3,.085,3000)
for b in(41.95,42.95,43.95): glitch(b,3,.3)
kk(45); put(boom(2.4),45,.75,0,.6); put(clap(),45,.5,0,.5); glitch(46.4,4,.2)
L=mixL+bed[0]*duck; R=mixR+bed[1]*duck
def ir(): t=T(1.7); return filt(noise(1.7),250,6500)*np.exp(-t*3.4)
def conv(x,h): n=len(x)+len(h); return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(h,n),n)[:len(x)]
L=L+conv(send,ir())*.035; R=R+conv(send,ir())*.035
# hard stop before the landing, then master
gap=np.ones(len(L)); a,b=int(39.86*B*SR),int(40*B*SR); gap[a:b]=np.linspace(1,0,b-a)**3; L*=gap;R*=gap
S=np.stack([L,R],1)[:N]; S/=np.percentile(np.abs(S),99.6); S=np.tanh(S*1.05)*.78
f=int(.45*SR); S[-f:]*=np.linspace(1,0,f)[:,None]; S[:480]*=np.linspace(0,1,480)[:,None]
with wave.open('score.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((S*32767).astype('<i2').tobytes())
print('score',len(S)/SR,'peak',abs(S).max().round(3))
for k in range(0,48,4): s=S[int(k*B*SR):int((k+4)*B*SR)]; print(k,round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1),end=' | ')
