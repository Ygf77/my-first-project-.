# lay the machine of the sky (src/arm.py with OPEN=1) over the opening: python opening.py VOID_DIR MACHINE_DIR OUT [step]
import sys,os,cv2,numpy as np
V,M,out=sys.argv[1:4];step=int(sys.argv[4]) if len(sys.argv)>4 else 1;os.makedirs(out,exist_ok=True);w,h=1920,1080;ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))));cv2.setNumThreads(2);Y,X=np.mgrid[0:h,0:w].astype('f4');G=np.exp(-(((X-960)/150)**2+((Y-470)/110)**2))[...,None]
for n in sorted(os.listdir(V))[::step]:
    f=int(n[:5]);op=f'{out}/{n}'
    if os.path.exists(op): continue
    v=cv2.imread(f'{V}/{n}').astype('f4')/255;p=f'{M}/{f:05d}.png'
    if os.path.exists(p):
        m=cv2.resize(cv2.imread(p,-1),(w,h),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255;a=np.clip(m[...,3:],0,1);c=np.clip(m[...,:3],0,1);k=1-ss(3.55,3.95,f/30)   # gone with the last lamp
        c=c+.35*(c-cv2.GaussianBlur(c,(0,0),1.6));L=np.clip(c,0,1)**2.2*a;B=np.maximum(L-.45,0);b=0
        for q,g in((4,.5),(12,.35),(32,.25)): s=cv2.resize(B,(w//q,h//q),interpolation=cv2.INTER_AREA);b=b+g*cv2.resize(cv2.GaussianBlur(s,(0,0),2.2),(w,h),interpolation=cv2.INTER_CUBIC)
        lv=v**2.2;o=lv*(1-a*k)+L*1.12*k+b*.9*k
        o+=lv*G*a*k*.6   # her star glows through the frame
        v=np.clip(np.where(o>.62,.62+.38*(1-np.exp(-(o-.62)/.38*.8)),o),0,1)**(1/2.2)
    cv2.imwrite(op,np.clip(v*255+np.random.default_rng(f).uniform(-.5,.5,(h,w,1)),0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
