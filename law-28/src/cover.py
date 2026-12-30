"""The covers: her stone face breaking into gold. python cover.py RENDERS OUT.jpg en|ar"""
import os,sys
s=open(os.path.dirname(os.path.abspath(__file__))+'/film.py').read();exec(compile(s[:s.rindex("if __name__=='__main__':")],__file__,'exec'))
W2=[q for q in WORDS if q['a']>AT['card']];WORDS[:]=W2;t=AT['card']+1.7
for q,y in zip(W2,(400,1560) if LANG=='en' else (400,1570)): q['y']=y
f=int(round((AT['look']+2.42)*24));x,n,lf,d=picture(f);x=grade(x,f,n,lf,d);x=x*(1-.62*np.exp(-((yy-1500)/210)**2))[...,None]
r=frame((np.clip(x,0,1)*255).astype('u1')[...,::-1],t,None,None)[...,::-1];cv2.imwrite(sys.argv[2],r,[cv2.IMWRITE_JPEG_QUALITY,95])
