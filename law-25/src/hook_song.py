"""The sound of the opening, 2.75 s. python hook_song.py FX.mp3 OUT.wav : the sung line itself, brought forward, with its own music."""
import os,sys
P=os.path.dirname(os.path.abspath(__file__));s=open(P+'/song.py').read();a=s.index('C=5.26');b=s.index('X=rd(sys.argv[1])');c=s.index("fx('room',0");__file__=P+'/song.py'
exec(s[:a]);exec(s[b:c]);LEN=int(2.75*SR);O=-17.0
lay(mus,M,17.0,19.72,O,2.,.004,.25);lay(voc,V,17.0,19.66,O,3.5,.01,.12)
put(boom(2.4,28,70),0,.34,0,.6);put(taiko(1.6,54),0,.34,0,.6);put(taiko(1.4,54),1.25,.40,0,.6);put(taiko(1.4,60),2.18,.40,0,.6);put(brass(26,2.2,.02,1.)*np.exp(-t_(2.2)*.9),0,.20,0,.6);put(brass(29,1.3,.02,1.)*np.exp(-t_(1.3)*.9),1.25,.18,0,.6)
CH=(.38,1.08,1.63,1.93,2.28,2.63,2.98,3.33)
for i,b in enumerate((.02,.36,.70,1.02,1.86,2.04,2.18,2.34)): fx('chisel',b,-10 if i not in(0,6) else -5,CH[i],.26,.14*(-1)**i,.3,.002,.1);fx('scrape',b+.05,-20,(.45,3.1,4.4,5.1,6.1,6.8,8.4,.45)[i],.24,-.1,.3,.02,.1)
fx('whip',1.25-.95/1.6,-10,.30,1.75,.3,.3,.05,.5,1.6);fx('hit2',1.25,-7,0,.35,0,.5,sp_=.8);fx('joints',1.28,-14,.55,.42,.2,.3);fx('whip',1.75-.95/1.9,-12,.30,1.75,-.3,.3,.05,.5,1.9);fx('shing',2.18,-15,0,.55,0,.5,fo=.3);fx('suck',1.72,-10,.5,1.1,0,.3,.2,.08)
q=np.random.default_rng(8);n=int(1.2*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*5);ir=np.stack([flt(c_,170,5400) for c_ in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));W_=LEN+SR
B_={k:np.pad(v,((0,0),(0,W_)))[:,:W_] for k,v in BUS.items()};wet=np.stack([fftconvolve(B_['hall'][k],ir[k])[:W_] for k in(0,1)])
x=(mus[:,:W_]*.8+voc[:,:W_]*1.25+B_['dry']*.8+B_['sfx']*.75+wet*.25)[:,:LEN];x=np.tanh(x*.95);z=int(.10*SR);x[:,-z:]*=np.linspace(1,0,z)
wavfile.write(sys.argv[2],SR,(x.T/np.abs(x).max()*.89*32767).astype('i2'))
