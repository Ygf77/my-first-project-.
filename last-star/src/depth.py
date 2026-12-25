# python depth.py IMG... -> IMG_d.png : 16-bit disparity (white = near), edges snapped to the picture
import sys,cv2,numpy as np,onnxruntime as ort,os
S=ort.InferenceSession(os.environ.get('DEPTH','/tmp/claude-0/s/007198221918/scratchpad/depth/vits.onnx'))
def run(im):
    x=cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA)[...,::-1]/255.
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');return S.run(None,{'l_x_':x})[0][0]
def guided(I,p,r,e):
    b=lambda a:cv2.boxFilter(a,-1,(r,r));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
for f in sys.argv[1:]:
    im=cv2.imread(f);g=np.clip((im/255.)**.5*255,0,255).astype('u1')   # lift the shadows first
    d=(run(g)+run(g[:,::-1])[:,::-1])/2;d=cv2.resize(d,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype('f4')
    d=(d-np.percentile(d,.5))/(np.percentile(d,99.5)-np.percentile(d,.5));I=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype('f4')/255
    d=np.clip(guided(I,d,17,2e-3),0,1);cv2.imwrite(f[:-4]+'_d.png',(d*65535).astype('u2'))
