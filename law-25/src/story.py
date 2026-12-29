"""Stories that send people to the reel. python story.py FRAMES OUT LAW|DEAD [frames]"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
P=os.path.dirname(os.path.abspath(__file__));s=open(P+'/lyrics.py').read()
i=s.index("s_('THEY',300,.42");j=s.index("for q in WORDS:\n    F=skia.Font");k=s.index("for ks in ((");m=s.index("def live(")
NEW={'LAW':"G('out now','K',220,385,7.05,12.5,'rise',dust=1);s_('WATCH THE FULL REEL',1690,7.75,12.5,sz=49,mat='gold')\n",'DEAD':"G('out now','K',240,520,6.75,12.5,'rise',dust=1);s_('WATCH THE FULL REEL',1440,7.35,12.5,sz=49,mat='gold')\n"}[sys.argv[3]]
s=s[:i]+NEW+s[j:k]+s[m:];s=s.replace("STAR=[(0,540,900)","STAR=[(0,540,900)]\n_=[(0,540,900)",1).replace("if __name__=='__main__': main()","")
exec(compile(s,P+'/lyrics.py','exec'));HITS[:]=[]
def one(n):
    o=f'{sys.argv[2]}/{n}.jpg';img=cv2.imread(f'{sys.argv[1]}/{n}.png');cv2.setNumThreads(1);r=frame(img[...,::-1],int(n)/FPS,None,None)
    cv2.imwrite(o,img if r is None else r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__':
    F=sys.argv[4:] or sorted(f[:-4] for f in os.listdir(sys.argv[1]))
    with ProcessPoolExecutor(4) as p: list(p.map(one,F))
