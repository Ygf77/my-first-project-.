"""The words of the opening. python hook.py FRAMES OUT"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
P=os.path.dirname(os.path.abspath(__file__));s=open(P+'/lyrics.py').read()
i=s.index("s_('THEY',300,.42");j=s.index("for q in WORDS:\n    F=skia.Font");k=s.index("for ks in ((");m=s.index("def live(")
NEW='''G('NEVER','C9',205,300,-.60,2.58,'land',tr=.05);s_('LIVE A',455,-.30,2.60,sz=70,mat='gold');G('role','K',290,470,1.20,2.58,'land',dust=1);s_("YOU DIDN'T",1420,1.56,2.60,sz=74,mat='gold');G('write','K',360,1660,2.02,2.56,'land',dust=1)
'''
s=s[:i]+NEW+s[j:k]+'row(540,46,("LIVE A",0),("role",0))\n'+s[m:]
s=s.replace("STAR=[(0,540,900)","STAR=[(0,620,300)]\n_=[(0,540,900)",1).replace("if __name__=='__main__': main()","")
exec(compile(s,P+'/lyrics.py','exec'));HITS[:]=[[1.25,12],[2.18,10]]
def one(f):
    o=f'{sys.argv[2]}/{f:05d}.jpg';img=cv2.imread(f'{sys.argv[1]}/{f:05d}.png');cv2.setNumThreads(1);r=frame(img[...,::-1],f/FPS,None,None)
    cv2.imwrite(o,img if r is None else r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: list(p.map(one,range(66)))
