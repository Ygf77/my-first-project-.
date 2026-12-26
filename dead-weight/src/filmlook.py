"""One light coat over the whole film: fine 35 mm grain, a breath of glow round the lights, a soft fall-off to the corners. Colours stay as they are.
filmlook.py IN OUT first count"""
import sys,os,cv2,numpy as np
I,O=sys.argv[1:3];a,n=int(sys.argv[3]),int(sys.argv[4]);os.makedirs(O,exist_ok=True);cv2.setNumThreads(1);W,H=1920,1080
y,x=np.mgrid[0:H,0:W].astype('f4');v=np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2))/1.4142;V=(1-.13*np.clip((v-.45)/.55,0,1)**2)[...,None]
R=np.random.default_rng(35);G=[]
for k in range(10):   # ten sheets of grain, each used at any offset and turned over
    g=cv2.GaussianBlur(R.normal(0,1,(H+64,W+64)).astype('f4'),(0,0),.75)*1.9+cv2.GaussianBlur(R.normal(0,1,(H+64,W+64)).astype('f4'),(0,0),1.6)*1.6;G.append(g/g.std())
for f in range(a,a+n):
    p=f'{I}/{f:05d}.jpg'
    if not os.path.exists(p): continue
    im=cv2.imread(p).astype('f4')/255;L=im@np.array([.0722,.7152,.2126],'f4');s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);h=np.clip((s.max(2,keepdims=True)-.72)/.28,0,1)*s;h=cv2.GaussianBlur(h,(0,0),7)*.6+cv2.GaussianBlur(h,(0,0),26)*.4;h=cv2.resize(h,(W,H),interpolation=cv2.INTER_LINEAR)
    o=1-(1-im)*(1-h*.13);o*=V;r=np.random.default_rng(f*7+1);g=G[r.integers(10)];i,j=r.integers(0,64,2);g=g[i:i+H,j:j+W];g=g[:,::-1] if r.random()<.5 else g
    o+=(g*(.0060+.0115*np.sqrt(np.clip(L*(1-L)*4,0,1)))*np.clip(L*14,0,1))[...,None];cv2.imwrite(f'{O}/{f:05d}.jpg',np.clip(o*255+.5,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
