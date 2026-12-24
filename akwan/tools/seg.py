import numpy as np,cv2,onnxruntime as ort,sys
A='/tmp/claude-0/s/007198221918/scratchpad/art/'; L='/tmp/claude-0/s/007198221918/scratchpad/lay/'
S=ort.InferenceSession('/tmp/claude-0/s/007198221918/scratchpad/cut/isnet.onnx',providers=['CPUExecutionProvider'])
def iss(im):
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255-.5
    m=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min()+1e-6)
    return cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
R={'wand_man':('wand',(700,880,1640,2250)),'wand_all':('wand',None),'nef':('nef',None),'zod':('zod',(150,330,1920,2150)),'star':('star',None),'wave':('wave',None),'dante':('dante',(330,650,520,900))}
tiles=[]
for k,(f,b) in R.items():
    im=cv2.imread(A+f+'.jpg'); x0,y0,x1,y1=b or (0,0,im.shape[1],im.shape[0]); m=np.zeros(im.shape[:2],'f4'); m[y0:y1,x0:x1]=iss(im[y0:y1,x0:x1]); cv2.imwrite(L+k+'_m.png',(m*255).astype('u1'))
    v=(im*m[...,None]+np.array([255,0,255])*(1-m[...,None])).astype('u1')[y0:y1,x0:x1]; s=560/max(v.shape[:2]); v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.zeros((570,570,3),'u1'); c[:v.shape[0],:v.shape[1]]=v; tiles.append(c)
tiles.append(np.zeros((570,570,3),'u1')); cv2.imwrite(L+'seg.jpg',np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])]))
