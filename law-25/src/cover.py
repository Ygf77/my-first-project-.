"""Covers: the painted smile breaks off the face she carved. cover.py RENDERS -> cover-9x16.jpg, cover-16x9.jpg"""
import sys,os,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/..';R=sys.argv[1];r=np.random.default_rng(3);rd=lambda p:cv2.imread(p,-1).astype('f4')/255
P=rd(R+'/cover/000.png');T=rd(R+'/title/070.png');bg=rd(H+'/art/bench.jpg')[...,:3];G=lambda a,s:cv2.GaussianBlur(a,(0,0),s);GOLD=np.array([.22,.62,1.],'f4')
ys=np.where(T[...,3].max(1)>.05)[0];cut=np.split(ys,np.where(np.diff(ys)>4)[0]+1);print([(c[0],c[-1]) for c in cut])
def line(k):
    q=T[max(0,cut[k][0]-3):cut[k][-1]+4];x=np.where(q[...,3].max(0)>.05)[0];return q[:,x[0]:x[-1]+1]
def lay(o,p,cx,cy,w,gain=1.,sh=.8):
    z=w/p.shape[1];q=p.copy();q[...,:3]*=q[...,3:];q=cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC);q=np.clip(q,0,1);h,w=q.shape[:2];F=np.zeros((*o.shape[:2],4),'f4');x,y=int(cx-w/2),int(cy-h/2);X0,Y0,X1,Y1=max(0,x),max(0,y),min(o.shape[1],x+w),min(o.shape[0],y+h);F[Y0:Y1,X0:X1]=q[Y0-y:Y1-y,X0-x:X1-x]
    if sh: o*=(1-sh*np.clip(G(F[...,3],14)*1.5,0,1))[...,None]
    o[:]=o*(1-F[...,3:])+F[...,:3]*gain;return F[...,3]
def back(W_,H_,cx,cy):
    z=max(W_/bg.shape[1],H_/bg.shape[0])*1.15;b=cv2.resize(bg,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);y,x=(b.shape[0]-H_)//2,(b.shape[1]-W_)//2;b=G(b[y:y+H_,x:x+W_],W_/60 if W_<H_ else 26)*.42
    yy,xx=np.mgrid[:H_,:W_].astype('f4');d=np.exp(-(((xx-cx)/430)**2+((yy-cy)/620)**2));b+=d[...,None]*np.array([.03,.15,.36],'f4');b[...,0]+=.035*(1-xx/W_)
    for _ in range(90): X,Y,q=r.uniform(0,W_),r.uniform(0,H_),r.uniform(1,3.4);cv2.circle(b,(int(X),int(Y)),int(q),(GOLD*r.uniform(.25,.9)).tolist(),-1,cv2.LINE_AA)
    return b
def finish(o,name):
    h,w=o.shape[:2];yy,xx=np.mgrid[:h,:w].astype('f4');o=o+G(np.clip(o-.72,0,1),28)*.9*GOLD+G(np.clip(o-.8,0,1),8)*.35;o*=(1-.42*np.clip(((xx/w-.5)*1.5)**2+((yy/h-.47)*1.25)**2,0,1))[...,None];o=np.where(o>.84,.84+.16*(1-np.exp(-(o-.84)/.16)),o)+G(r.normal(0,1,(h,w)).astype('f4'),.7)[...,None]*.016
    cv2.imwrite(f'{H}/{name}',(np.clip(o,0,1)*255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95])
def title(o,cx,y,w,g=1.22):
    a,b=line(0),line(1);hb=w*.36;wb=b.shape[1]*hb/b.shape[0];ha=hb*.62;wa=a.shape[1]*ha/a.shape[0];gap=w*.05;t=wa+wb+gap;k=w*.94/t if t>w*.94 else 1;wa,wb,gap,hb,ha=[v*k for v in(wa,wb,gap,hb,ha)];x=cx-(wa+gap+wb)/2;lay(o,a,x+wa/2,y+(hb-ha)/2,wa,g);lay(o,b,x+wa+gap+wb/2,y,wb,g)
    c,d=line(2),line(3);n=c.shape[1]+d.shape[1]+60;z=w/n;yy=y+hb/2+w*.075;x=cx-w/2;lay(o,c,x+c.shape[1]*z/2,yy,c.shape[1]*z,g+.1);lay(o,d,cx+w/2-d.shape[1]*z/2,yy,d.shape[1]*z,g+.1)
o=back(1080,1920,560,760);lay(o,P,540,960-30,1080,1.0,.55);Y=np.arange(1920,dtype='f4')[:,None,None];o*=1-.80*np.clip((Y-1270)/260,0,1);title(o,540,1450,900);finish(o,'cover-9x16.jpg')
o=back(1920,1080,1440,480);lay(o,P,1440,800,960,1.0,.55);X=np.arange(1920,dtype='f4')[None,:,None];title(o,540,520,860);finish(o,'cover-16x9.jpg')
