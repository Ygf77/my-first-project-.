"""THE EDGE: cut, grade, words. python film.py RENDERS OUT en|ar [frame ...]   (frames of the film; `keys` = one still per shot)"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
P=os.path.dirname(os.path.abspath(__file__))+'/../../law-25/src';ME=os.path.dirname(os.path.abspath(__file__));s=open(P+'/lyrics.py').read()
CUTL=[('foot',2.8),('wide',3.8),('suit',2.6),('ring',2.4),('gtr',2.4),('two',5.6),('oldf',2.0),('floor',3.4),('creep',3.4),('look',2.6),('step',1.4),('black',1.2),('land',2.2),('bridge',5.5),('thaw',2.3),('foot2',2.0),('final',5.5),('card',2.6)]
LANG=sys.argv[3];SHORT=LANG.endswith('30');LANG=LANG[:2]   # en30 / ar30: the same film in under 30 seconds, every shot about twice as fast
SRC=dict(CUTL);S0={'wide':.8} if SHORT else {}
if SHORT: CUTL=[('foot',2.1),('wide',1.5),('suit',1.35),('ring',1.3),('gtr',1.3),('two',3.9),('oldf',.9),('floor',1.7),('creep',1.7),('look',1.3),('step',.7),('black',.6),('land',1.1),('bridge',2.75),('thaw',1.15),('foot2',1.0),('final',3.0),('card',1.6)];CUTL=[(n,round(d*24)/24) for n,d in CUTL]
TS=dict(foot=(.08,2.0,.34),suit=(.05,1.16,.17),ring=(.05,1.11,.17),gtr=(.05,1.14,.17),creep=(.15,1.62,.24),bridge=(.90,2.68,.28),final=(.40,2.92,.38),l1=(.15,1.22),l2=(1.40,2.18),l3=(2.55,3.80),card=(.10,1.42,.34)) if SHORT else {}
tm=lambda k,*v: TS.get(k,v)
AT={};t0=0.
for n,d in CUTL: AT[n]=t0;t0+=d
TOTAL=int(round(t0*24))
i=s.index("s_('THEY',300,.42");j=s.index("for q in WORDS:\n    F=skia.Font");k=s.index("for ks in ((");m=s.index("def live(")
EN='''def two(n,a,b,y,small,big,sz=250,dy=175,mat='gold',ssz=60,gap=.42,**k):
    o=AT[n];a,b,gap=tm(n,a,b,gap);s_(small,y,o+a,o+b,sz=ssz,mat=mat);G(big,'K',sz,y+dy,o+a+gap,o+b-.03,k.pop('kind','rise'),mat=mat,dust=1)
two('foot',.25,2.70,300,'HE WAS ABOUT TO START','next year',230,mat='white',ssz=46)
two('suit',.35,2.45,1500,'WHEN I HAVE','money',250,mat='white')
two('ring',.30,2.28,1500,"WHEN SHE'S",'ready',250,mat='white')
two('gtr',.30,2.28,1500,"WHEN I'M",'good enough',190,150,mat='white')
o=AT['two'];s_('WHAT ARE YOU WAITING FOR?',300,o+tm('l1',.45,2.05)[0],o+tm('l1',.45,2.05)[1],sz=40);s_('THE BRIDGE.',300,o+tm('l2',2.35,3.55)[0],o+tm('l2',2.35,3.55)[1],sz=62);s_('SINCE WHEN?',300,o+tm('l3',3.85,5.5)[0],o+tm('l3',3.85,5.5)[1],sz=62)
two('creep',.7,3.25,300,'MAYBE','tomorrow',240,mat='white')
two('bridge',1.75,5.35,250,'THE BRIDGE WAS NEVER','missing',260,ssz=46,gap=.55,kind='land')
two('final',1.0,5.4,250,'IT WAS WAITING FOR THE','first step',215,ssz=43,gap=.75,kind='light')
o=AT['card'];ca,cb,cg=tm('card',.25,2.3,.60);s_('LAW 28',840,o+ca,o+cb,sz=70,mat='gold');G('begin','K',330,1080,o+cg,o+cb,'rise',dust=1)
'''
# Arabic: same moments, its own words. Shaped by HarfBuzz; what arrives one by one is each joined piece of a word, so the script never breaks
# (digits are typed backwards: the shaper gets one right-to-left run)
AR='''def two(n,a,b,y,small,big,sz=250,dy=255,mat='gold',ssz=88,gap=.42,**k):
    o=AT[n];a,b,gap=tm(n,a,b,gap);s_(small,y,o+a,o+b,sz=ssz,mat=mat);G(big,'K',sz,y+dy,o+a+gap,o+b-.03,k.pop('kind','rise'),mat=mat,dust=1)
two('foot',.25,2.70,290,'كان هيبدأ','السنة الجاية',250,mat='white')
two('suit',.35,2.45,1400,'لما يبقى معايا','فلوس',290,275,mat='white')
two('ring',.30,2.28,1400,'لما هي تبقى','جاهزة',290,275,mat='white')
two('gtr',.30,2.28,1400,'لما أبقى','شاطر',290,275,mat='white')
o=AT['two'];s_('مستني إيه؟',300,o+tm('l1',.45,2.05)[0],o+tm('l1',.45,2.05)[1],sz=96);s_('الكوبري.',300,o+tm('l2',2.35,3.55)[0],o+tm('l2',2.35,3.55)[1],sz=100);s_('من إمتى؟',300,o+tm('l3',3.85,5.5)[0],o+tm('l3',3.85,5.5)[1],sz=100)
two('creep',.7,3.25,290,'يمكن','بكرة',290,mat='white')
two('bridge',1.75,5.35,205,'الكوبري ماكانش','غايب',290,235,gap=.55,kind='land')
two('final',1.0,5.4,250,'كان مستني','أول خطوة',270,gap=.75,kind='light')
o=AT['card'];ca,cb,cg=tm('card',.25,2.3,.60);s_('القانون ٨٢',745,o+ca,o+cb,sz=104,mat='gold');G('ابدأ','K',400,1150,o+cg,o+cb,'rise',dust=1)
'''
ARL='''import uharfbuzz as hb
class Pen:
    def __init__(z,x,y,k): z.p=skia.Path();z.x,z.y,z.k=x,y,k
    def m(z,a): return z.x+a[0]*z.k,z.y-a[1]*z.k
    def moveTo(z,a): z.p.moveTo(*z.m(a))
    def lineTo(z,a): z.p.lineTo(*z.m(a))
    def qCurveTo(z,a,b): z.p.quadTo(*z.m(a),*z.m(b))
    def curveTo(z,a,b,c): z.p.cubicTo(*z.m(a),*z.m(b),*z.m(c))
    def closePath(z): z.p.close()
    def endPath(z): pass
HF={}
for a_,f_ in(('K','ArefRuqaa-Bold'),('C7','ReemKufi-wght')):
    HF[a_]=hb.Font(hb.Face(hb.Blob.from_file_path(f'{ME}/../fonts/{f_}.ttf')))
    if a_=='C7': HF[a_].set_variations({'wght':600})
for q in WORDS:
    F=HF[q['f']];kk=q['sz']/F.face.upem;seg=[];n=0
    for i,ch in enumerate(q['s']): seg.append(n);n+=ch in ' اأإآدذرزوؤةىء'
    b_=hb.Buffer();b_.add_str(q['s']);b_.guess_segment_properties();b_.cluster_level=hb.BufferClusterLevel.MONOTONE_CHARACTERS;hb.shape(F,b_);x=0;PP={}
    for g,p_ in zip(b_.glyph_infos,b_.glyph_positions):
        pen=Pen(x+p_.x_offset*kk,-p_.y_offset*kk,kk);F.draw_glyph_with_pen(g.codepoint,pen);x+=p_.x_advance*kk
        if pen.p.isEmpty(): continue
        z_=seg[g.cluster];PP[z_]=skia.Op(PP[z_],pen.p,skia.PathOp.kUnion_PathOp) if z_ in PP else skia.Simplify(pen.p)
    L=[(PP[z_],PP[z_].computeTightBounds(),i) for i,z_ in enumerate(sorted(PP))];q['l']=min(b.left() for _,b,_ in L);q['r']=max(b.right() for _,b,_ in L);c=(q['l']+q['r'])/2
    q['L']=[(p,b.centerX()-c,b.centerY(),b.height(),i,b.centerX()) for p,b,i in L];q['w']=q['r']-q['l'];q['cap']=max(l[3] for l in q['L'])
[q.update(x=540) for q in WORDS]
'''
s=s[:i]+(AR+ARL if LANG=='ar' else EN+s[j:k])+s[m:];s=s.replace("STAR=[(0,540,900)","STAR=[(0,540,700)]\n_=[(0,540,900)",1).replace("if __name__=='__main__': main()","")
__file__=P+'/lyrics.py';exec(compile(s,__file__,'exec'));HITS[:]=[[AT[n]+(b-S0.get(n,0))/((SRC[n]-S0.get(n,0))/dict(CUTL)[n]),g] for n,b,g in(('step',.12,12),('land',.22,16),('bridge',.15,5),('bridge',1.2,5),('bridge',2.3,12),('thaw',.4,5),('foot2',.95,10))]
yy,xx=np.mgrid[:1920,:1080].astype('f4');VIG=((1-.40*np.clip(1-yy/560,0,1)**1.3-.42*np.clip((yy-1400)/520,0,1)**1.3)*(1-.26*np.clip(np.abs(xx/1080-.5)*2,0,1)**2.6))[...,None]
FL=None
def retimed(n,lf,d):   # between two drawn frames, the one in the middle is made by following the motion
    global FL
    u=(S0.get(n,0)+lf/24*(SRC[n]-S0.get(n,0))/d)*12;top=len(os.listdir(f'{sys.argv[1]}/{n}'))-1;i=min(int(u+1e-3),top);r=u-i;rd_=lambda k:cv2.imread(f'{sys.argv[1]}/{n}/{k*2:03d}.png');a=rd_(i)
    if r>.04 and i<top:
        b=rd_(i+1);FL=FL or cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);ga,gb=(cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in(a,b));fw=FL.calc(ga,gb,None);bw=FL.calc(gb,ga,None);Y,X=np.mgrid[:a.shape[0],:a.shape[1]].astype('f4')
        A=cv2.remap(a,X-fw[...,0]*r,Y-fw[...,1]*r,1,borderMode=1).astype('f4');B=cv2.remap(b,X-bw[...,0]*(1-r),Y-bw[...,1]*(1-r),1,borderMode=1).astype('f4');a=A*(1-r)+B*r
    x=cv2.resize(a.astype('f4')/255,(1080,1920),interpolation=cv2.INTER_LANCZOS4);return np.clip(x,0,1)
def picture(f):
    t=f/24;n=[a for a,_ in CUTL if AT[a]<=t+1e-4][-1];d=dict(CUTL)[n];lf=f-int(round(AT[n]*24))
    if n in('black','card'): return np.zeros((1920,1080,3),'f4'),n,lf,d
    if SHORT: return retimed(n,lf,d),n,lf,d
    src=lf//2*2;p=f'{sys.argv[1]}/{n}/{src:03d}.png'
    while not os.path.exists(p) and src>0: src-=2;p=f'{sys.argv[1]}/{n}/{src:03d}.png'
    x=cv2.imread(p).astype('f4')/255;x=cv2.resize(x,(1080,1920),interpolation=cv2.INTER_LANCZOS4);return np.clip(x,0,1),n,lf,d
def grade(x,f,n,lf,d):
    x=np.clip(x+.35*(x-cv2.GaussianBlur(x,(0,0),2.2)),0,1);q=shake(f/24);z=1.012
    x=cv2.warpAffine(x,np.float32([[z,0,540*(1-z)+q[0]*.5],[0,z,960*(1-z)+q[1]*.5]]),(1080,1920),borderMode=cv2.BORDER_REFLECT)
    l=np.clip(x-.72,0,1);x=x+cv2.GaussianBlur(l,(0,0),12)*.7+cv2.resize(cv2.GaussianBlur(cv2.resize(l,(270,480)),(0,0),30),(1080,1920))*np.array([.45,.95,1.5],'f4')*1.2
    L=x.mean(2,keepdims=True);u=np.clip(L*1.6,0,1);x=x*(np.array([1.10,.98,.90],'f4')*(1-u)+np.array([.84,.99,1.12],'f4')*u);x=np.clip(x,0,None)**1.16*1.08*VIG;return np.where(x>.86,.86+.14*(1-np.exp(-(x-.86)/.14)),x)
def one(f):
    cv2.setNumThreads(1);x,n,lf,d=picture(f);t=f/24
    if n not in('black','card'):
        x=grade(x,f,n,lf,d);nf=int(round(d*24));nx={'wide':1,'two':1,'floor':0,'creep':1}
        mx=3 if SHORT else 7
        if n in nx and lf<mx:   # the picture before melts into this one
            g=max(0,f-lf-1);y,pn,pl,pd=picture(g);y=grade(y,g,pn,pl,pd);a=(lf+1)/(mx+1);x=x*a+y*(1-a)
        if n=='creep': x=x*(1-.62*np.exp(-((yy-400)/235)**2-((xx-540)/520)**4)*np.clip((lf-(1 if SHORT else 10))/(5 if SHORT else 14),0,1)*np.clip((nf-lf)/6,0,1))[...,None]   # a shade for the words over the pale legs
        if n=='foot': x*=min(1,(lf+3)/8)
        if n=='step' and lf>=nf-5: x*=(nf-lf)/6*.8
        if n=='final' and lf>nf-14: x*=max(0,(nf-lf)/14)
        if n in('thaw','bridge') and lf<4: x=x+np.array([.10,.28,.5],'f4')*(1-lf/4)*.5
    x=x+np.random.default_rng(f).normal(0,.010,(1920,1080,1)).astype('f4')*(0 if n=='black' else 1);img=(np.clip(x,0,1)*255).astype('u1');r=None if n=='black' else frame(img[...,::-1],t,None,None);r=img if r is None else r[...,::-1]
    if n=='card' and lf>int(d*24)-10: r=(r*((int(d*24)-lf)/10)).astype('u1')
    cv2.imwrite(f'{sys.argv[2]}/{f:05d}.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    for q in WORDS:
        if q['w']>980: print('wide',q['s'],int(q['w']))
    F=[int(v) for v in sys.argv[4:]] or range(TOTAL);print('film',TOTAL/24,'s')
    with ProcessPoolExecutor(int(os.environ.get('N',4))) as p: list(p.map(one,F))
