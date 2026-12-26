"""The words of the teaser. python tease.py FRAMES OUT"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
P=os.path.dirname(os.path.abspath(__file__));s=open(P+'/lyrics.py').read()
i=s.index("s_('THEY',300,.42");j=s.index("for q in WORDS:\n    F=skia.Font");k=s.index("for ks in ((");m=s.index("def live(")
NEW='''O=-18.54
s_('WHO IS HOLDING',310,-.60,1.52,sz=68);Wh('your strings?','K',172,500,-.45,1.50,'rise',fall=1)
s_('THEN WHO IS HOLDING',1340,20.42+O,21.92+O,sz=52);Wh('mine?','K',250,1540,21.14+O,21.92+O,'cup')
s_('LOOK',1330,22.14+O,22.90+O,sz=84);Wh('up','K',340,1560,22.26+O,22.84+O,'climb')
s_('THEY GAVE YOU THE',820,23.14+O,24.95+O,sz=60);G('mask','K',360,1080,24.20+O,24.95+O,'hold',mat='white',dust=1)
G('tomorrow','K',210,375,9.30,12.5,'rise',dust=1)
'''
s=s[:i]+NEW+s[j:k]+s[m:];s=s.replace("STAR=[(0,540,900)","STAR=[(0,300,900),(1.75,540,80),(7.9,540,900)]\n_=[(0,540,900)",1).replace("if __name__=='__main__': main()","")
exec(compile(s,P+'/lyrics.py','exec'));HITS[:]=[[8.29,16]]
def one(f):
    img=cv2.imread(f'{sys.argv[1]}/{f:05d}.png');cv2.setNumThreads(1);r=frame(img[...,::-1],f/FPS,None,None)
    cv2.imwrite(f'{sys.argv[2]}/{f:05d}.jpg',img if r is None else r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__':
    for q in WORDS:
        if q['w']>990: print('wide',q['s'],q['w'])
    F=[int(x) for x in sys.argv[3:]] or range(274)
    with ProcessPoolExecutor(4) as p: list(p.map(one,F))
