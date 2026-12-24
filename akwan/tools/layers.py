import numpy as np,cv2,sys
from scipy import ndimage as ndi
R='/tmp/claude-0/s/007198221918/scratchpad/'
def rd(f,h=None):
    im=cv2.imread(R+'art/'+f+'.jpg'); 
    if h: s=h/im.shape[0]; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    return im
def sv(n,im,a=None):
    if a is None: cv2.imwrite(R+'tex/'+n+'.jpg',im,[1,93]); return
    a=np.clip(a,0,1); m=a>.02 # bleed edge colours outwards so filtering never shows a fringe
    idx=ndi.distance_transform_edt(a<.9,return_distances=False,return_indices=True); b=im[idx[0],idx[1]]; im=np.where((a>.9)[...,None],im,b)
    cv2.imwrite(R+'tex/'+n+'.webp',np.dstack([im,(a*255).astype('u1')]),[cv2.IMWRITE_WEBP_QUALITY,92])
def poly(sh,P,sx=1,sy=1,ox=0,oy=0):
    m=np.zeros(sh[:2],'u1'); cv2.fillPoly(m,[np.array([[(x-ox)/sx*sh[1],(y-oy)/sy*sh[0]] for x,y in P],'i4')],1); return m
def refine(im,m,band=12,it=4,h=1000):
    s=h/im.shape[0]; a=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); k=cv2.resize(m,a.shape[1::-1],interpolation=cv2.INTER_NEAREST)
    e=np.ones((band*2+1,)*2,'u1'); g=np.where(k>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype('u1'); g[cv2.erode(k,e)>0]=1; g[cv2.dilate(k,e)==0]=0
    cv2.grabCut(a,g,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); f=((g==1)|(g==3)).astype('u1'); f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),'u1')); f=cv2.medianBlur(f*255,5)
    return soft(cv2.resize(f,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype('f4')/255)
soft=lambda f,r=1.6:np.clip((cv2.GaussianBlur(f.astype('f4'),(0,0),r)-.35)/.5,0,1)
def fill(im,m,grow=9): # push-pull hole fill + a little source grain
    m=cv2.dilate((m>.05).astype('u1'),np.ones((grow,grow),'u1')).astype('f4'); w=1-m; x=im.astype('f4')*w[...,None]; st=[(x,w)]
    while min(st[-1][1].shape)>4: st.append(tuple(cv2.resize(q,(max(1,q.shape[1]//2),max(1,q.shape[0]//2)),interpolation=cv2.INTER_AREA) for q in st[-1]))
    c=st[-1][0]/np.maximum(st[-1][1],1e-4)[...,None]
    for x,w in st[-2::-1]: u=cv2.resize(c,w.shape[::-1],interpolation=cv2.INTER_LINEAR); u=cv2.GaussianBlur(u,(0,0),1.2); c=np.where((w>.999)[...,None],x,x+u*(1-w)[...,None])
    c2=cv2.GaussianBlur(c.astype('f4'),(0,0),22); dd=np.clip(cv2.distanceTransform((m>.5).astype('u1'),cv2.DIST_L2,5)/45,0,1)[...,None]; c=c*(1-dd)+c2*dd
    rg=np.random.default_rng(1); g=cv2.GaussianBlur(rg.standard_normal(im.shape[:2]).astype('f4'),(0,0),1.4)*22+cv2.GaussianBlur(rg.standard_normal(im.shape[:2]).astype('f4'),(0,0),7)*60; g=g[...,None]; a=cv2.GaussianBlur(m,(0,0),3)[...,None]; return np.clip(im*(1-a)+(c+g*.35*m[...,None])*a,0,255).astype('u1')
job=sys.argv[1]
if job=='wand':
    im=rd('wand'); H,W=im.shape[:2]; m=cv2.imread(R+'lay/wand_man_m.png',0).astype('f4')/255; yy,xx=np.mgrid[:H,:W]; 
    boots=poly(im.shape,[(.41,.60),(.448,.60),(.445,.64),(.44,.688),(.40,.69),(.385,.683),(.405,.67)])+poly(im.shape,[(.495,.60),(.545,.60),(.54,.66),(.525,.70),(.52,.745),(.49,.75),(.487,.71)]); m=np.maximum(np.where(yy>H*.80,0,m),soft(np.clip(boots,0,1)))
    LL=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)/255.; m=np.where((yy>H*.60)&(cv2.GaussianBlur(LL.astype('f4'),(0,0),1.5)>.27)&(xx<W*.56),0,m); m=cv2.GaussianBlur(m.astype('f4'),(0,0),1)
    x0,x1,y0,y1=int(.36*W),int(.68*W),int(.315*H),int(.77*H)
    man=im.copy().astype('f4')/255; L=man@np.array([.114,.587,.299],'f4'); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    coat=(m>.3)&(yy>H*.378)&(yy<H*.612)&(L<.42); coat&=~((xx>W*.565)&(yy>H*.515)&(yy<H*.535)); coat&=~((xx>W*.575)&(yy>H*.55)); c=cv2.GaussianBlur(coat.astype('f4'),(0,0),2.2)[...,None]
    l=np.clip((cv2.GaussianBlur(L,(0,0),1)-.05)*3.0,0,1); l=np.clip(l+.10*(1-np.clip((xx/W-.43)/.16,0,1)),0,1)[...,None]
    red=np.array([.10,.03,.30])*(1-l)+np.array([.24,.13,.93])*l; red=np.clip(red+np.clip(l-.6,0,1)*np.array([.4,.5,.3]),0,1)
    man=(np.clip(man*(1-c)+red*c,0,1)*255).astype('u1'); sv('hero',man[y0:y1,x0:x1],m[y0:y1,x0:x1])
    rock=poly(im.shape,[(0,.91),(.05,.85),(.12,.825),(.18,.83),(.25,.80),(.235,.70),(.25,.675),(.40,.665),(.46,.69),(.475,.63),(.55,.625),(.62,.665),(.67,.705),(.73,.79),(.83,.79),(.85,.83),(.88,.805),(.96,.83),(.965,.86),(1,.90),(1,1),(0,1)]); r=refine(im,rock,14)
    r=np.maximum(r,soft(cv2.erode(rock,np.ones((41,41),'u1')))); r=np.where((cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),2)>88)&(yy<H*.8),0,r).astype('f4'); r=cv2.GaussianBlur(r,(0,0),1.2); mm=cv2.dilate((m>.05).astype('u1'),np.ones((9,9),'u1')); rim=cv2.inpaint(cv2.resize(im,None,fx=.5,fy=.5),cv2.resize(mm,None,fx=.5,fy=.5,interpolation=0),5,cv2.INPAINT_TELEA); rim=np.where(mm[...,None]>0,cv2.resize(rim,(W,H)),im); s=1700/H
    sv('rock',cv2.resize(rim,None,fx=s,fy=s,interpolation=3),cv2.resize(r,None,fx=s,fy=s)); 
    bg=fill(im,np.maximum(m,r),25); mt=poly(im.shape,[(0,.62),(.07,.55),(.09,.46),(.13,.455),(.19,.51),(.22,.57),(.25,.54),(.33,.54),(.36,.60),(.42,.62),(.42,.72),(0,.75)]); sv('fogbg',cv2.resize(bg,None,fx=s,fy=s,interpolation=3))
if job=='star':
    im=rd('star',2000)[12:-20,40:-60]; H,W=im.shape[:2]; h0,w0=2000,2000*3840/3041
    P=lambda q:[((x/1100*w0-40)/W,(y/870*h0-12)/H) for x,y in q]
    cy=poly(im.shape,P([(212,45),(219,120),(212,220),(236,250),(247,300),(264,370),(276,480),(290,540),(303,600),(311,525),(321,500),(337,565),(400,620),(430,680),(470,690),(500,780),(512,880),(120,880),(155,790),(133,720),(165,650),(158,450),(175,335),(165,268),(182,320),(194,340),(195,270),(210,228),(203,120)])); c=refine(im,cy,9); dk=(cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),3)<75); c=np.maximum(c,soft((cy>0)&dk))
    la=poly(im.shape,P([(-50,655),(160,652),(400,642),(480,598),(540,612),(612,570),(622,542),(632,570),(700,545),(790,572),(850,562),(950,522),(1012,480),(1000,455),(1060,440),(1150,450),(1150,900),(-50,900)])); l=refine(im,la,9); l=np.maximum(l,soft(cv2.erode(la,np.ones((31,31),'u1'))))
    sv('cypress',im,c); lim=fill(im,c,15); s2=lim; sv('village',s2,l); sky=fill(im,np.maximum(c,l),17)
    g=cv2.cvtColor(sky,cv2.COLOR_BGR2GRAY).astype('f4'); gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1); B=lambda q:cv2.GaussianBlur(q,(0,0),16); a,b,d=B(gx*gx),B(gx*gy),B(gy*gy); th=.5*np.arctan2(2*b,a-d)+np.pi/2; vx,vy=np.cos(th),np.sin(th)
    yy,xx=np.mgrid[:H,:W].astype('f4'); gdx=np.full((H,W),.35,'f4'); gdy=np.zeros((H,W),'f4')
    for (x,y),r,sg in [((575,275),150,1),((740,415),80,1),((1000,155),110,1),((120,40),50,1),((385,38),40,1),((255,152),45,1),((670,75),50,1),((775,203),45,1),((358,285),32,1),((390,460),70,1),((50,395),28,1),((147,420),32,1),((450,60),32,1)]:
        px,py=x/1100*w0-40,y/870*h0-12; r=r/1100*w0; dx,dy=xx-px,yy-py; q=np.exp(-(dx*dx+dy*dy)/(r*r))*3/r; gdx+=-dy*q*sg; gdy+=dx*q*sg
    s=np.sign(vx*gdx+vy*gdy+1e-6); vx,vy=B(vx*s),B(vy*s); n=np.hypot(vx,vy)+1e-3; k=np.minimum(1,n*1.4)/n
    fl=np.dstack([np.full((H,W),128,'f4'),(vy*k*.5+.5)*255,(vx*k*.5+.5)*255]).astype('u1'); cv2.imwrite(R+'tex/starflow.png',cv2.resize(fl,(W//4,H//4),interpolation=3)); sv('starsky',sky)
if job=='wave':
    im=rd('wave',1900); H,W=im.shape[:2]; P=lambda q:[(x/1100,y/739) for x,y in q]
    sea=poly(im.shape,P([(0,256),(60,262),(110,240),(160,185),(240,120),(320,80),(390,64),(450,74),(500,92),(543,120),(552,170),(595,185),(630,215),(652,243),(638,300),(612,327),(560,295),(510,265),(470,250),(442,290),(438,340),(462,420),(510,490),(560,535),(640,532),(690,555),(790,522),(880,475),(950,415),(975,395),(1005,378),(1050,335),(1100,292),(1100,739),(0,739)])); s=refine(im,sea,8)
    s=np.maximum(s,soft(cv2.erode(sea,np.ones((61,61),'u1')))); fu=refine(im,poly(im.shape,P([(610,545),(645,520),(680,482),(700,477),(715,486),(765,535),(760,550)])),5)
    lab=poly(im.shape,P([(15,45),(102,45),(102,245),(15,245)])).astype('f4'); sv('wsky',fill(fill(im,np.maximum(np.maximum(s,fu),lab),33),0*s)); sv('fuji',im,np.where(s>.5,np.minimum(fu,1),fu)); sv('sea',im,s)
    fr=poly(im.shape,P([(0,572),(100,547),(215,548),(290,500),(335,445),(376,414),(420,430),(452,472),(500,505),(560,540),(640,562),(760,582),(860,572),(960,505),(1040,440),(1100,400),(1100,739),(0,739)])); sv('front',im,soft(fr,4))
if job=='nef':
    im=rd('nef',2100); H,W=im.shape[:2]
    p=[(.655,0),(.847,0),(.842,.32),(.832,.345),(.862,.36),(.866,.4),(.855,.42),(.94,.54),(.95,.70),(.86,.70),(.79,.80),(.80,.9),(.85,1),(.33,1),(.42,.9),(.50,.785),(.395,.765),(.39,.82),(.355,.83),(.25,.72),(.215,.64),(.2,.57),(.19,.515),(.215,.49),(.285,.53),(.28,.62),(.365,.735),(.45,.65),(.46,.62),(.42,.56),(.405,.52),(.41,.485),(.47,.51),(.485,.56),(.50,.60),(.515,.575),(.62,.555),(.625,.53),(.58,.527),(.568,.49),(.55,.46),(.57,.43),(.572,.39),(.52,.388),(.517,.372),(.56,.368),(.575,.345),(.57,.325),(.585,.27),(.597,.2)]
    m0=poly(im.shape,p); m=refine(im,m0,9); m=np.maximum(m,soft(cv2.erode(m0,np.ones((25,25),'u1')))); m*=soft(cv2.dilate(m0,np.ones((9,9),'u1'))); sv('nef',im,m); sv('nefbg',fill(im,m,21))
if job=='zod':
    im=rd('zod'); H,W=im.shape[:2]; P=lambda q:[((x-748)/817,y/1100) for x,y in q]
    w0=poly(im.shape,P([(1078,262),(1068,222),(1098,174),(1138,200),(1140,240),(1180,238),(1240,262),(1300,300),(1330,345),(1402,308),(1340,365),(1342,430),(1300,440),(1270,470),(1290,520),(1330,510),(1340,465),(1395,452),(1428,480),(1422,540),(1500,543),(1548,600),(1535,690),(1500,778),(1420,745),(1480,800),(1480,893),(990,893),(960,960),(800,935),(782,800),(830,700),(900,645),(1000,638),(1060,575),(1106,520),(1055,510),(1043,440),(1022,400),(1060,320)])); m=refine(im,w0,8); m=np.maximum(m,soft(cv2.erode(w0,np.ones((31,31),'u1')))); sv('mucha',im,m)
    cx,cy,ro,ri=.4957*W,.382*H,.374*W,.226*W; n=1500; yy,xx=np.mgrid[:n,:n].astype('f4'); X=(xx-n/2)/(n/2)*ro+cx; Y=(yy-n/2)/(n/2)*ro+cy; ang=np.arctan2(yy-n/2,xx-n/2); rr=np.hypot(xx-n/2,yy-n/2)/(n/2)
    bad=np.maximum(cv2.dilate((m>.05).astype('u1'),np.ones((13,13),'u1')),poly(im.shape,P([(1290,150),(1420,130),(1420,215),(1350,200)]))).astype('f4'); bad[int(.60*H):]=1; bad=np.maximum(bad,poly(im.shape,P([(860,150),(950,130),(945,215),(870,210)])).astype('f4')); acc=np.zeros((n,n,3),'f4'); done=np.zeros((n,n),'f4')
    for k in [0,1,-1,2,-2,3,-3,4,-4,5,-5,6]:
        a=ang+k*np.pi/6; mx,my=(cx+rr*ro*np.cos(a)).astype('f4'),(cy+rr*ro*np.sin(a)).astype('f4'); s=cv2.remap(im,mx,my,1).astype('f4'); g=cv2.GaussianBlur(1-cv2.remap(bad,mx,my,1),(0,0),2); g=(g>.97)*(1-done); acc+=s*g[...,None]; done+=g
    ring=np.where(done[...,None]>0,acc,120).astype('u1'); al=np.clip((1-rr)*n/2/2,0,1); inner=np.clip((ri/ro-rr)*n/8,0,1); dk=np.array([70,72,84])*(.8+.2*np.cos(ang*24)[...,None]); ring=(ring*(1-inner[...,None])+dk*inner[...,None]).astype('u1'); sv('ring',ring,al)
    yy,xx=np.mgrid[:H,:W]; hole=np.clip((np.hypot(xx-cx,yy-cy)-ro*.985)/3,0,1); sv('mframe',fill(im,m,13),hole.astype('f4'))
if job=='kand':
    im=rd('kand')[14:-22,14:-14]; H,W=im.shape[:2]; C=[(168,148,93),(47,80,16.5),(38,39,8.5),(281,69,14.5),(343,58,7),(320,90,8.5),(276,124,32),(348,203,7.5),(322,280,37),(281,265,12),(361,281,6),(194,302,8.5),(310,325,6),(300,348,8),(342,361,7),(74,324,11),(55,306,6),(49,337,6),(53,222,23.5),(94,250,33),(223,247,24)]
    yy,xx=np.mgrid[:H,:W]; al=np.zeros((H,W),'f4'); out=[]
    for i,(x,y,r) in enumerate(C):
        px,py,pr=x/390*1800-14,y/390*1800-14,r/390*1800*1.05; a=np.clip((pr-np.hypot(xx-px,yy-py))/(12 if i in(0,19) else 3),0,1).astype('f4'); al=np.maximum(al,a); q=int(pr+4); X0,Y0=int(px)-q,int(py)-q; c=np.zeros((2*q,2*q,3),'u1'); ca=np.zeros((2*q,2*q),'f4'); ys=slice(max(0,Y0),min(H,Y0+2*q)); xs=slice(max(0,X0),min(W,X0+2*q)); d=(slice(ys.start-Y0,ys.stop-Y0),slice(xs.start-X0,xs.stop-X0)); c[d]=im[ys,xs]; ca[d]=a[ys,xs]; sv(f'k{i}',c,ca); out.append([round(px/W-.5,4),round(.5-py/H,4),round(q/W,4)])
    sv('kbg',fill(im,al,75)); print('KC',out)
if job=='dore':
    im=rd('dante'); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.6,cv2.GaussianBlur(im,(0,0),2),-.6,0); H,W=im.shape[:2]
    fg=poly(im.shape,[(.445,.72),(.535,.72),(.545,.92),(.44,.92)]).astype('f4'); x0,x1,y0,y1=int(.425*W),int(.56*W),int(.70*H),int(.93*H); src=im[y0:y1,int(.60*W):int(.60*W)+x1-x0].copy(); ms=np.zeros(src.shape[:2],'f4'); ms[14:-14,14:-14]=1; ms=cv2.GaussianBlur(ms,(0,0),9)[...,None]; im[y0:y1,x0:x1]=(im[y0:y1,x0:x1]*(1-ms)+src*ms).astype('u1'); im=(255*(im/255.)**1.55).astype('u1'); sv('dore',im); rk=poly(im.shape,[(.0,.90),(.12,.87),(.27,.91),(.42,.895),(.56,.90),(.63,.93),(.72,.97),(1,.94),(1,1),(0,1)]); sv('dorerock',im,soft(rk.astype('f4'),8))
if job=='nemo':
    im=rd('nemo'); H,W=im.shape[:2]; f=lambda a,b,c,d:im[int(b/410*H):int(d/410*H),int(a/300*W):int(c/300*W)]
    for i,r in enumerate([(1,139,148,199),(152,139,297,199),(1,207,148,269),(152,207,297,269),(1,276,148,336),(152,276,297,336),(1,344,73,399),(76,344,146,399),(150,344,221,399)]): sv(f'n{i}',f(*r))
