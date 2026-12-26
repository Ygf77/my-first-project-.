"""The sound of the teaser. python tease_song.py FX.mp3 MIX.wav OUT.wav : the film's own mix, re-cut, with new hits."""
import os,sys
P=os.path.dirname(os.path.abspath(__file__));s=open(P+'/song.py').read();a=s.index('C=5.26');b=s.index('X=rd(sys.argv[1])');c=s.index("fx('room',0");__file__=P+'/song.py'
exec(s[:a]);exec(s[b:c]);LEN=int(274/24*SR);F_=rd(sys.argv[2])
def cutin(a,b,at,g,fi,fo):
    x=F_[:,int(a*SR):int(b*SR)].copy();n=x.shape[1];e=np.ones(n);i,o=int(fi*SR),int(fo*SR);e[:i]=np.linspace(0,1,i);e[-o:]*=np.linspace(1,0,o)**1.3;j=int(at*SR);mus[:,j:j+n]+=x*e*dB(g)
cutin(19.62,25.42,1.08,2.5,.10,.03);cutin(30.05,31.02,6.85,3.,.004,.10);cutin(55.75,59.25,190/24,.5,.01,.05)
put(boom(2.6,28,70),0,.40,0,.7);put(taiko(1.6,54),0,.36,0,.6);put(brass(26,2.2,.02,1.)*np.exp(-t_(2.2)*.9),0,.22,0,.6)
fx('rope',.05,-12,4.3,1.6,-.3,.4,.03,.4,1.1);fx('boom',0,-9,.05,1.8,0,.5,fo=1.);fx('joints',.55,-18,1.42,.5,.3,.4);fx('whip',1.75-.95/1.5,-10,.30,1.75,0,.35,.05,.5,1.5)
fx('riser',6.88-3.30,-9,.25,3.32,0,.3,.8,.03);fx('suck',5.95,-11,.5,.95,0,.3,.2,.04);fx('rope',4.2,-16,7.3,2.4,.3,.4,.3,.3,1.)
put(bell(77,2.,.35),9.4,.08,0,1.,'txt');put(shimmer(.7,(74,81,86),18,False),9.35,.10,0,1.,'txt')
q=np.random.default_rng(8);n=int(1.6*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*4);ir=np.stack([flt(c_,170,5400) for c_ in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
g=np.ones(LEN);t=np.arange(LEN)/SR;g[(t>6.88)&(t<190/24)]=.0   # the new sounds stop dead at the cut
B_={k:v[:,:LEN] for k,v in BUS.items()};wet=np.stack([fftconvolve(B_['hall'][k],ir[k])[:LEN] for k in(0,1)])
x=mus[:,:LEN]+(B_['dry']*.8+B_['sfx']*.7+B_['txt']+wet*.28)*g;x=np.tanh(x*.95);z=int(.25*SR);x[:,-z:]*=np.linspace(1,0,z)
wavfile.write(sys.argv[3],SR,(x.T/np.abs(x).max()*.89*32767).astype('i2'))
