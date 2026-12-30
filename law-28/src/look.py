"""Test shot of Law 28: glow, grade, words. python look.py RENDERS OUT [frames]"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
P=os.path.dirname(os.path.abspath(__file__))+'/../../law-25/src';s=open(P+'/lyrics.py').read()
i=s.index("s_('THEY',300,.42");j=s.index("for q in WORDS:\n    F=skia.Font");k=s.index("for ks in ((");m=s.index("def live(")
NEW='''s_('THERE IS NO',250,.30,1.75,sz=66);Wh('bridge','K',270,470,.62,1.72,'rise',fall=1)
s_('THE BRIDGE WAS NEVER',210,5.20,6.72,sz=47,mat='gold');G('missing','K',250,410,5.60,6.70,'land',dust=1)
s_('IT WAS WAITING FOR',210,6.92,8.75,sz=50,mat='gold');G('you','K',340,440,7.30,8.75,'light')
'''
s=s[:i]+NEW+s[j:k]+s[m:];s=s.replace("STAR=[(0,540,900)","STAR=[(0,900,680),(4.4,640,560)]\n_=[(0,540,900)",1).replace("if __name__=='__main__': main()","")
__file__=P+'/lyrics.py';exec(compile(s,P+'/lyrics.py','exec'));HITS[:]=[[2.02,9],[2.98,5],[3.94,5],[4.90,5],[5.7,10]];N=216
def one(f):
    cv2.setNumThreads(1);src=min(f,167)//2*2+1;x=cv2.imread(f'{sys.argv[1]}/{src:04d}.png').astype('f4')/255;x=cv2.resize(x,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    x=np.clip(x,0,1);x+=.35*(x-cv2.GaussianBlur(x,(0,0),2.2));x=np.clip(x,0,1)
    z=1+.045*max(0,f-160)/56*1.;t=f/24;q=shake(t);M=np.float32([[z,0,540*(1-z)+q[0]*.5],[0,z,700*(1-z)+q[1]*.5]]);M[:,:2]*=1.012;M[0,2]-=6;M[1,2]-=11;x=cv2.warpAffine(x,M,(1080,1920),borderMode=cv2.BORDER_REFLECT)
    l=np.clip(x-.70,0,1);x=x+cv2.GaussianBlur(l,(0,0),14)*.9+cv2.resize(cv2.GaussianBlur(cv2.resize(l,(270,480)),(0,0),30),(1080,1920))*np.array([.45,.95,1.5],'f4')*1.5
    L=x.mean(2,keepdims=True);x=x*(np.array([1.10,.98,.90],'f4')*(1-np.clip(L*1.6,0,1))+np.array([.80,.98,1.14],'f4')*np.clip(L*1.6,0,1));x=np.clip(x,0,None)**1.13*1.08
    yy,xx=np.mgrid[:1920,:1080].astype('f4');x*=(1-.62*np.clip(1-yy/640,0,1)**1.2-.45*np.clip((yy-1350)/570,0,1)**1.3)[...,None];x*=(1-.30*np.clip(np.abs(xx/1080-.5)*2,0,1)**2.4)[...,None]
    x=np.where(x>.86,.86+.14*(1-np.exp(-(x-.86)/.14)),x)+np.random.default_rng(f).normal(0,.010,(1920,1080,1)).astype('f4');img=(np.clip(x,0,1)*min(1,(f+1)/10)*min(1,(N-f)/8)*255).astype('u1')
    r=frame(img[...,::-1],t,None,None);cv2.imwrite(f'{sys.argv[2]}/{f:05d}.jpg',img if r is None else r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    for q in WORDS:
        if q['w']>990: print('wide',q['s'],q['w'])
    with ProcessPoolExecutor(4) as p: list(p.map(one,[int(v) for v in sys.argv[3:]] or range(N)))
