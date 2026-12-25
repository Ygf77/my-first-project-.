"""Breakdown reel: the 3D above, the finished film below, same moment. python bts.py BTS3D FILM OUT f0 n"""
import sys,os,cv2,numpy as np,skia;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lyrics as L
D,G,O=sys.argv[1:4];a,n=int(sys.argv[4]),int(sys.argv[5]);os.makedirs(O,exist_ok=True);cv2.setNumThreads(1);w,h,gap=1440,810,12
SW=dict(stair=29.35,release=32.0,arm=36.9,eye=42.0,sky=46.55)   # when the mesh is covered by its render
SFC=skia.Surface(w,h);C=SFC.getCanvas()
def label(s,x,y,sz=25,al=.92):
    F=skia.Font(L.TF['C7'],sz);p=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,.95,.86,al));
    for ch in s: C.drawString(ch,x,y,F,p);x+=F.measureText(ch)+sz*.16
def over(img): r=np.asarray(SFC.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType),'f4')/255;return img*(1-r[...,3:])+r[...,:3]
for q in L.WORDS: q['L']=[(skia.Simplify(p),*r) for p,*r in q['L']]   # one clean outline per letter
rd=lambda p:cv2.imread(p)[...,::-1].astype('f4')/255
for f in range(a,a+n):
    op=f'{O}/{f:05d}.jpg'
    if os.path.exists(op): continue
    t=f/30;i=L.shot(t);nm=L.CUTS[i]['n'];k,P=L.move(i,t);M=np.array([[k,0,.75*(P[0]-960*k)],[0,k,.75*(P[1]-540*k)]],'f4');T=[cv2.warpAffine(rd(f'{D}/{q}/{f:05d}.jpg'),M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for q in('wire','raw')]
    e=L.IO((t-SW[nm]+.35)/.7);X=np.arange(w)[None,:,None];ed=e*(w+240)-120;m=np.clip((ed-X)/3,0,1);top=T[1]*m+T[0]*(1-m)
    if 0<e<1: top=top+(np.exp(-((X-ed)/3.)**2)+.35*np.exp(-np.abs(X-ed)/28))*np.array([1.,.82,.5])
    C.clear(0);C.save();C.scale(.75,.75)   # the words as bare outlines
    for q in L.WORDS:
        if not L.live(q,t): continue
        for v,(p,gx,gy,gh,ci,bx) in zip(L.letters(q,t),q['L']):
            if v['a']<=.01: continue
            C.save();C.concat(skia.Matrix.MakeAll(*L.H3(v).reshape(-1)));C.concat(skia.Matrix.Translate(-bx,-gy));sw=4.2/max(.12,(abs(v['sx'])+abs(v['sy']))/2);C.drawPath(p,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(.02,.03,.06,.55*v['a'])));C.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=sw,Color4f=skia.Color4f(1,.90,.62,v['a'])));C.restore()
    C.restore();top=over(np.clip(top,0,1).astype('f4'))
    C.clear(0);C.drawRect(skia.Rect.MakeWH(w,100),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,100)],[skia.Color(0,0,0,170),skia.Color(0,0,0,0)])));label('3D MESH' if e<.5 else '3D RENDER',36,56);top=over(top)
    C.clear(0);label('FINAL FILM',36,56);bot=over(cv2.resize(rd(f'{G}/{f:05d}.jpg'),(w,h),interpolation=cv2.INTER_AREA))
    fd=min(1,(1466-f)/9);cv=np.zeros((h*2+gap,w,3),'f4');cv[:h]=top;cv[h+gap:]=bot;cv[h+4:h+gap-4]=np.array([.62,.46,.24])
    cv2.imwrite(op,np.clip(cv*fd*255+.5,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
