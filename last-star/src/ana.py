import numpy as np,subprocess,sys
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar','48000','-ac','2','-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).T
if __name__=='__main__':
    for p in sys.argv[1:]:
        x=load(p);m=x.mean(0);n=48000
        r=[20*np.log10(np.sqrt(np.mean(m[i*n:(i+1)*n]**2))+1e-6) for i in range(len(m)//n)];print(p,len(m)/n);print(' '.join(f'{i}:{v:.0f}' for i,v in enumerate(r)))
        h=480;w=2048;S=np.abs(np.stack([np.fft.rfft(m[i:i+w]*np.hanning(w)) for i in range(0,len(m)-w,h)]));L=np.log1p(S*20);fl=np.maximum(0,np.diff(L,axis=0)).sum(1);o=np.argsort(-fl);pk=[]
        for k in o:
            if all(abs(k-q)>40 for q in pk): pk.append(k)
            if len(pk)>=12: break
        print('onsets',sorted((round(k*h/n,2),int(fl[k])) for k in pk))
        f=fl-fl.mean();ac=np.correlate(f,f,'full')[len(f):];b=[(60/(l*h/n),ac[l]) for l in range(30,110)];b.sort(key=lambda t:-t[1]);print('bpm',[round(t[0],1) for t in b[:4]])
        fr=np.fft.rfftfreq(w*8,1/n);C=np.zeros(12);G=np.zeros((0,12))
        for i in range(0,len(m)-w*8,w*8):
            s=np.abs(np.fft.rfft(m[i:i+w*8]*np.hanning(w*8)));c=np.zeros(12);ok=(fr>70)&(fr<2000);np.add.at(c,np.round(12*np.log2(fr[ok]/440)+69).astype(int)%12,s[ok]**1.2);C+=c/c.max();G=np.vstack([G,c/c.sum()])
        print('chroma',dict(zip('C C# D D# E F F# G G# A A# B'.split(),(C/C.max()).round(2))))
