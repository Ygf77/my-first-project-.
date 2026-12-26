"""What stands in front: depth of the finished frames that carry words. depth.py FRAMES OUT ranges(a-b,...)"""
import sys,os,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2;S=ort.InferenceSession(os.environ.get('DEPTH','/tmp/claude-0/s/007198221918/scratchpad/depth/vits.onnx'),o)
F,O,R=sys.argv[1:4];os.makedirs(O,exist_ok=True)
def guided(I,p,r,e):
    b=lambda a:cv2.boxFilter(a,-1,(r,r));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
for q in R.split(','):
    a,b=map(int,q.split('-'))
    for f in range(a,b+1):
        if os.path.exists(f'{O}/{f:05d}.png'): continue
        im=cv2.imread(f'{F}/{f:05d}.png')
        if im is None: continue
        im=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA);x=cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA)[...,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
        d=cv2.resize(S.run(None,{'l_x_':x})[0][0],(960,540),interpolation=cv2.INTER_CUBIC).astype('f4');l,u=np.percentile(d,[1,99.5]);d=(d-l)/(u-l);d=guided(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f4')/255,d,9,1e-3);cv2.imwrite(f'{O}/{f:05d}.png',(np.clip(d,0,1)*255).astype('u1'))
