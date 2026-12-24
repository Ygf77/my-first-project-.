import numpy as np,cv2,onnxruntime as ort
S=ort.InferenceSession('cut/isnet.onnx',providers=['CPUExecutionProvider'])
def iss(im):
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255-.5
    m=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min()+1e-6)
    return cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
def sv(n,im,a): cv2.imwrite(f't2/{n}.png',np.dstack([im,(a.clip(0,1)*255).astype('u1')]))
def soft(m,s=1.2): return cv2.GaussianBlur(m.astype('f4'),(0,0),s)
def bg(im,m,d=25):  # painted-over plate behind a cutout
    k=cv2.dilate((m>.1).astype('u1'),np.ones((d,d)));s=.25;a=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);b=cv2.resize(k,a.shape[1::-1],interpolation=cv2.INTER_NEAREST)
    f=cv2.GaussianBlur(cv2.inpaint(a,b,9,cv2.INPAINT_TELEA),(0,0),3);f=cv2.resize(f,im.shape[1::-1],interpolation=cv2.INTER_CUBIC);w=soft(k*1.,6)[...,None];return (im*(1-w)+f*w).astype('u1')
im=cv2.imread('art2/moon.jpg');H,W=im.shape[:2];y,x=np.mgrid[:H,:W]
g=im.max(2)>28;ys,xs=np.where(cv2.morphologyEx(g.astype('u1'),cv2.MORPH_OPEN,np.ones((9,9))));cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;r=(xs.max()-xs.min()+ys.max()-ys.min())/4-2
a=soft(np.hypot(x-cx,y-cy)<r);v=im.astype('f4')/255;v=(v**.55)*np.array([.80,.93,1.0])*255;R=int(r+4);c=(slice(int(cy)-R,int(cy)+R),slice(int(cx)-R,int(cx)+R));sv('moon',v.clip(0,255).astype('u1')[c],a[c])
im=cv2.imread('art2/coin.jpg');m=iss(im);sv('coin',im,soft(m>.5))
im=cv2.imread('art2/hat.jpg');m=iss(im);sv('monet',im,m);cv2.imwrite('t2/monet_bg.jpg',bg(im,m))
im=cv2.imread('art2/stairs.jpg');m=iss(im);sv('stairs',im,m);cv2.imwrite('t2/stairs_bg.jpg',bg(im,m))
im=cv2.imread('art2/twomen.jpg');l=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),1.0).astype('f4');loc=cv2.GaussianBlur(l,(0,0),30)
m=1-np.clip((l-62)/45,0,1);sv('two_fg',im,m);print(im.shape)
t=[]
for n in('moon','coin','monet','stairs','two_fg'):
    q=cv2.imread(f't2/{n}.png',-1);al=q[...,3:]/255.;v=(q[...,:3]*al+np.array([255,0,255])*(1-al)).astype('u1');t.append(cv2.resize(v,(int(v.shape[1]*600/v.shape[0]),600)))
for n in('monet_bg','stairs_bg'): v=cv2.imread(f't2/{n}.jpg');t.append(cv2.resize(v,(int(v.shape[1]*600/v.shape[0]),600)))
cv2.imwrite('t2/sheet.jpg',np.hstack(t))
