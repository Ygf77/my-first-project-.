# splits each still into depth layers with the hidden parts filled in -> footage/<shot>_L<k>.png (RGBA), _z<k>.npy, _flow.png
import cv2,numpy as np,sys
def fill(im,hole):   # push-pull: smooth, no streaks
    w=(~hole).astype('f4');P=[(im.astype('f4')*w[...,None],w)]
    while min(P[-1][1].shape)>2:
        a,b=P[-1];P.append((cv2.pyrDown(a).reshape(-(-a.shape[0]//2),-(-a.shape[1]//2),-1),cv2.pyrDown(b)))
    c=P[-1][0]/np.maximum(P[-1][1],1e-4)[...,None]
    for a,b in P[-2::-1]:
        u=cv2.resize(c,b.shape[::-1],interpolation=cv2.INTER_LINEAR).reshape(*b.shape,-1);k=np.clip(b*1.5,0,1)[...,None];c=a/np.maximum(b,1e-4)[...,None]*k+u*(1-k)
    o=im.astype('f4').copy();o[hole]=c[hole];return o
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
Y=lambda d:np.mgrid[0:d.shape[0],0:d.shape[1]][0]/d.shape[0];X=lambda d:np.mgrid[0:d.shape[0],0:d.shape[1]][1]/d.shape[1]
# shot: (still, [layers near->far: (mask f(d,im), depth f(d) or None, flatness 0 = flat card .. 1 = full relief)], flow f(d))
B=lambda d,u0,v0,u1,v1:(X(d)>u0)&(X(d)<u1)&(Y(d)>v0)&(Y(d)<v1)
r_=lambda im:im[...,2];g_=lambda im:im[...,1];b_=lambda im:im[...,0]
S=dict(
 salt=('g00',[],lambda d:sm(.44,.47,Y(d))*sm(.52,.49,Y(d))*.6),
 hands=('g13',[(lambda d,im:d>.15,None,.6)],None),
 face=('g12',[(lambda d,im:d>.28,None,.55)],None),
 forest=('g24',[(lambda d,im:d>.30,None,.8)] if 0 else [],lambda d:sm(.60,.66,Y(d))*.45),
 giants=('g27',[(lambda d,im:(d>.30)&(Y(d)<.93),None,.8)],lambda d:sm(.84,.90,Y(d))*.35),
 whale=('g07',[(lambda d,im:(d>.5)&(Y(d)<.56),None,.35),(lambda d,im:(d>.2)&(Y(d)>=.56),.40,0)],lambda d:sm(.18,.08,d)),
 stair=('g29',[(lambda d,im:(im.sum(2)>70+150*sm(.95,.1,Y(d)))&(np.abs(X(d)-.5)<.025+.37*np.clip((Y(d)-.10)/.9,0,1)**1.35)&(Y(d)>.105),None,1)],lambda d:np.ones(d.shape)*sm(.12,.2,np.abs(X(d)-.5))),
 release=('g09',[(lambda d,im:(d>.55)&(Y(d)>.285),.86,0)],lambda d:sm(.55,.6,Y(d))*.8),
 eye=('g19',[],None),
 sky=('g17',[],lambda d:sm(.53,.56,Y(d))*.25))
WIPE=dict(salt=[(.476,.40,.524,.76)],giants=[(.42,.755,.475,.905)],sky=[(.488,.40,.548,.66)])
for n,(g,ms,fl) in S.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    im=cv2.imread(f'img/{g}.png').astype('f4');d=cv2.imread(f'img/{g}_d.png',-1).astype('f4')/65535
    if n=='face':   # stray red stick at the left of the frame
        m=np.zeros(d.shape,'u1');cv2.line(m,(20,90),(640,1150),1,52);m=(m>0)&(X(d)<.36);keep=(d<.28)|(X(d)<.12);im=np.where(((m&(X(d)<.215)))[...,None],fill(im,m),im)
    if n in WIPE:
        h=np.zeros(d.shape,bool)
        for b in WIPE[n]: h|=B(d,*b)
        if n=='stair': h&=d>.055
        im=fill(im,h);e=cv2.dilate(h.astype('u1'),np.ones((3,3)),iterations=26)>0
        if n=='stair': e=h
        d=fill(d[...,None],e)[...,0]
        if n in('salt','stair','sky'):   # keep horizontal structure (horizon, steps, shore) running through the gap
            u0,_,u1,_=WIPE[n][0];a0,a1=int(u0*2048),int(u1*2048);t=np.linspace(0,1,a1-a0)[None,:,None];o=im.copy();o[:,a0:a1]=im[:,a0-12:a0].mean(1,keepdims=True)*(1-t)+im[:,a1:a1+12].mean(1,keepdims=True)*t;im=np.where(h[...,None],o*.75+im*.25,im)
            im=np.where(h[...,None],im+np.random.default_rng(1).normal(0,1.6,d.shape)[...,None],im)
    im0=im.copy()
    if n=='release':   # her star is taken out of the still: it is rendered as real light and flies away
        r=np.hypot((X(d)-.505)/.26,(Y(d)-.10)/.34);im=im*sm(.72,1.05,r)[...,None]+np.array([3,2,2.])*(1-sm(.72,1.05,r))[...,None]
    if n in('whale','release'):   # rounded black corners
        h=np.zeros(d.shape,bool);h[:14]=h[-34:]=h[:,:26]=h[:,-26:]=1;im=fill(im,h)
    flow=np.zeros(d.shape,'f4') if fl is None else fl(d).astype('f4')
    cur,cd=im,d
    for k,(f,dep,flat) in enumerate(ms):
        m=f(d,im).astype('u1');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE if flat==0 else cv2.MORPH_OPEN,np.ones((7,7) if flat==0 else (3,3)));nn,lab,st,_=cv2.connectedComponentsWithStats(m);
        for j in range(1,nn):
            if st[j,4]<(120 if flat==0 else 900): m[lab==j]=0
        if n=='stair':   # one clean silhouette: solid between its two edges, edges smoothed down the flight
            ys=np.where(m.any(1))[0];lo=np.array([np.percentile(np.where(m[y])[0],1) for y in ys]);hi=np.array([np.percentile(np.where(m[y])[0],99) for y in ys]);half=np.maximum(1024-lo,hi-1024);half=np.maximum.accumulate(half);m[:]=0
            for y,q in zip(ys,half): m[y,max(0,int(1024-q)):int(1024+q)]=1
        a=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype('f4'),(0,0),1.3)
        far=cv2.dilate(m,np.ones((3,3)),iterations=18 if n=='release' else 6)>0
        mid=np.median(d[m>0]) if dep is None else dep;z=fill((mid+(np.clip(cd,*np.percentile(cd[m>0],[6,99.5]))-mid)*flat)[...,None],m==0)[...,0]
        col=fill(im0 if n=='release' else cur,cv2.erode(m,np.ones((3,3)),iterations=2)==0) # colour runs past the edge: no fringe
        cv2.imwrite(f'footage/{n}_L{k}.png',np.dstack([col,a*255]).clip(0,255).astype('u1'));np.save(f'footage/{n}_z{k}.npy',cv2.resize(cv2.GaussianBlur(z,(0,0),3),(480,270),interpolation=cv2.INTER_AREA))
        cur=fill(cur,far);cd=fill(cd[...,None],far)[...,0]
    if n=='release':   # what she hid: carried across from both sides, row by row
        a0,a1=int(.375*2048),int(.575*2048);t=sm(0,1,np.linspace(0,1,a1-a0))[None,:,None];o=cur.copy();L=im[:,a0-(a1-a0):a0][:,::-1];R_=im[:,a1:a1+(a1-a0)][:,::-1]
        o[:,a0:a1]=L*(1-t)+R_*t;w=(sm(a0-1,a0+30,X(d)*2048)*sm(a1+1,a1-30,X(d)*2048)*sm(.36,.44,Y(d)))[...,None];cur=cur*(1-w)+o*w;cur=np.where((Y(d)<.47)[...,None],cur*.0+np.array([3,2,2.])*(1-sm(.36,.47,Y(d)))[...,None]+cur*sm(.36,.47,Y(d))[...,None],cur);cd=np.where(Y(d)<.5,cd.min(),cd)
    k=len(ms);cv2.imwrite(f'footage/{n}_L{k}.png',np.dstack([cur,np.full(d.shape,255)]).clip(0,255).astype('u1'));np.save(f'footage/{n}_z{k}.npy',cv2.resize(cv2.GaussianBlur(cd,(0,0),3),(480,270),interpolation=cv2.INTER_AREA))
    red=cv2.GaussianBlur(sm(25,90,im[...,2]-np.maximum(im[...,0],im[...,1])),(0,0),9)
    if n not in('release','face','forest','whale','stair'): red=red*0
    cv2.imwrite(f'footage/{n}_flow.png',np.dstack([flow*0,red*255,flow*255]).clip(0,255).astype('u1'))
    b=im.astype('f4').sum(2);b=cv2.GaussianBlur(b,(0,0),6);yy,xx=np.unravel_index(b.argmax(),b.shape);print(n,len(ms)+1,'brightest',round(xx/2048,3),round(yy/1152,3),'d',round(float(d[yy,xx]),2))

# the figure: cut from its plain background, warmed to crimson, lit by the star from in front (gold edge)
for g,o,tone in(('g22','girl',(.50,.62,.92)),('g23','girl_up',(.42,.75,1.5))):
    im=cv2.imread(f'img/{g}.png').astype('f4');bg=np.median(im[:40].reshape(-1,3),0);dif=np.abs(im-bg).max(2);m=(dif>46).astype('u1')
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=cv2.contourArea);m=cv2.drawContours(np.zeros_like(m),[c],-1,1,-1)
    m=cv2.erode(m,np.ones((3,3)),iterations=5 if g=='g20' else 3);a=cv2.GaussianBlur(m.astype('f4'),(0,0),1.6);dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    col=im*np.array(tone)[None,None];H_=im.shape[0];side=.35+.65*sm(.3,.8,(np.mgrid[0:H_,0:im.shape[1]][1]-np.where(m>0)[1].min())/np.ptp(np.where(m>0)[1])) if 0 else 1;v_=0;rim=np.exp(-dt/9.)*.34+np.exp(-dt/45.)*.30;v=np.mgrid[0:H_,0:im.shape[1]][0]/H_
    col=col*.62+np.array([52,150,255.])*(rim*(1-.93*sm(.05,.62,v)))[...,None]
    x,y,w,h=cv2.boundingRect(m);p=40;y0,y1,x0,x1=max(0,y-p),y+h,max(0,x-p),min(im.shape[1],x+w+p)
    out=np.dstack([fill(col,m==0),a*255])[y0:y1,x0:x1].clip(0,255).astype('u1');cv2.imwrite(f'footage/{o}.png',out);q=np.zeros(out.shape[:2]+(3,),'u1');q[...,1]=(np.linspace(0,1,out.shape[0])[:,None]**1.6*255);cv2.imwrite(f'footage/{o}_flow.png',q);print(o,out.shape)
