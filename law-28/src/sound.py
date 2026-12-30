"""Sound of the test shot, all by code. python sound.py OUT.wav"""
import os,sys
P=os.path.dirname(os.path.abspath(__file__))+'/../../law-25/src';s=open(P+'/song.py').read();a=s.index('C=5.26');__file__=P+'/song.py'
exec(s[:a]);LEN=9*SR
put(strings(38,5.2,.9,700,.25),0,.30,-.2,.6);put(strings(45,5.2,1.4,800,.25),0,.16,.3,.6);w=t_(9.);r_=np.random.default_rng(4);put(np.stack([flt(r_.normal(0,1,len(w)),90,900) for _ in(0,1)])*(.5+.5*np.sin(w*.9)),0,.020,0,.3)
def stone(b,g,p): put(boom(1.1,46,90),b,.30*g,p,.4);put(np.stack([flt(r_.normal(0,1,int(.35*SR)),180,2600)]*2)*np.exp(-t_(.35)*22),b,.22*g,p,.5)
for i in range(4): b=2.02+i*.9615;put(whoosh(.62,300,2400,.9),b-.60,.10,.3*(-1)**i,.4);stone(b,1.25 if i==0 else .8,.2*(-1)**i)
put(boom(3.,30,72),2.02,.34,0,.7)
for i in range(30): stone(5.+i*.052,.26+.008*i,.6*np.sin(i))
for m_,g in((50,.24),(57,.20),(62,.18),(66,.16),(69,.13)): put(strings(m_,4.,.7,1500,.6),4.9,g,.4*np.sin(m_),.7)
put(brass(26,3.2,.05,1.)*np.exp(-t_(3.2)*.5),5.7,.26,0,.7);put(boom(3.4,27,70),5.7,.36,0,.7);put(taiko(1.6,54),5.7,.36,0,.6)
for m_ in(62,66,69,74): put(choir(m_,3.,.5,1.2,0),5.7,.05,.5*np.sin(m_),1.)
put(bell(81,2.2,.35),7.32,.09,0,1.);put(shimmer(.9,(74,81,86),18,False),7.25,.10,0,1.)
q=np.random.default_rng(8);n=int(2.2*SR);ir=q.normal(0,1,(2,n))*np.exp(-np.arange(n)/SR*3);ir=np.stack([flt(c_,170,5400) for c_ in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
x=(sum(v[:,:LEN] for k,v in BUS.items() if k!='hall')+np.stack([fftconvolve(BUS['hall'][k],ir[k])[:LEN] for k in(0,1)])*.34);x=np.tanh(x*1.1);z=int(.6*SR);x[:,-z:]*=np.linspace(1,0,z)**1.3
wavfile.write(sys.argv[1],SR,(x.T/np.abs(x).max()*.89*32767).astype('i2'))
