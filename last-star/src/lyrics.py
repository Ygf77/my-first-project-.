"""The words of the song, sung on screen. Every letter is its own object: perspective, motion blur, its edges lit by her star,
and it can stand behind trees, columns, stairs or her (mattes from gl.py). python lyrics.py FRAMES OUT MATTES [first] [count] [step]"""
import sys,os,cv2,numpy as np,skia
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from cams import *
import json,re
CUTS=json.loads(re.search(r'\[.*\]',open(HERE+'/../comp/cuts.jsx').read(),re.S).group(0));w,h=1920,1080
TF={k:skia.Typeface.MakeFromFile(f'{HERE}/../comp/fonts/{v}.ttf') for k,v in dict(K='KaushanScript-Regular',C5='Cinzel-500',C7='Cinzel-700',C9='Cinzel-900').items()}
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def E3(x): x=cl(x);return 1-(1-x)**3.2              # arrive softly
def EI(x): x=cl(x);return x**2.4                      # leave, gathering speed
def IO(x): x=cl(x);return x*x*x*(x*(6*x-15)+10)
def back_(x,k=1.4): x=cl(x)-1;return 1+(k+1)*x**3+k*x*x
# ---------------- where the picture is (same moves as the comp)
def bez(x,inf):   # After Effects ease, both influences = inf %
    x=cl(x);a=inf/100;lo,hi=0.,1.
    for _ in range(30):
        s=(lo+hi)/2;v=3*(1-s)**2*s*a+3*(1-s)*s*s*(1-a)+s**3
        if v<x: lo=s
        else: hi=s
    return 3*(1-s)*s*s+s**3
HIT=[(4.62,9),(16.62,10),(18.2,5),(12,3),(18,9),(21,7),(24,7),(33,7),(36,9),(39,30),(43.5,16),(46.5,8),(49.5,8)]
def shake(t):
    x=y=0
    for i,(b,g) in enumerate(HIT):
        d=t-b
        if 0<d<1.6: a=g*np.exp(-d*4.2);x+=a*np.sin(d*58+i);y+=a*np.cos(d*49+i*2)
    return np.array([x,y])
def at_(p,m,k): L=lambda v,r:max(-r,min(r,v));return np.array([960+L(m[0]-(p[0]-960)*k-960,(k-1)*950),540+L(m[1]-(p[1]-540)*k-540,(k-1)*534)])
def shot(t): return max(i for i,q in enumerate(CUTS) if q.get('ci',0)<=t)
def move(i,t):   # scale and position of a shot in the film
    q=CUTS[i];C=np.array([960.,540.]);k,P=1.,C
    if 'ci' in q and t<q['ci']+.62: k0=1.22 if q['n']=='eye' else 1.42;m=(np.array(CUTS[i-1]['po'])+q['pi'])/2;e=bez((t-q['ci']+.26)/.88,72);k=k0+(1-k0)*e;P=at_(q['pi'],m,k0)*(1-e)+C*e
    elif 'co' in q and t>q['co']-.62: m=(np.array(q['po'])+CUTS[i+1]['pi'])/2;e=bez((t-q['co']+.62)/.88,72);k=1+.5*e;P=C*(1-e)+at_(q['po'],m,1.5)*e
    return k*1.016,(P-C)*1.016+C+shake(t)
def star(t):
    i=shot(t);n=CUTS[i]['n']
    if n in('void','arm'): p=np.array([960.,465. if n=='void' else 540.])
    else: T=world(n,min(t,52.4));p=np.array(project(*cam(n,T),starpos(n,T))[:2],float)
    k,P=move(i,t);return (p-[960,540])*k+P
# ---------------- the words: text, font, size, centre x, baseline y, in, out, how it moves, what it is made of
WORDS=[]
def say(s,f,sz,x,y,a,b,kind='rise',mat='white',**k): WORDS.append(dict(s=s,f=f,sz=sz,x=x,y=y,a=a-.09,b=b,kind=kind,mat=mat,id=len(WORDS),**k))
SM=lambda s,x,y,a,b,**k: say(s,'C5',k.pop('sz',46),x,y,a,b,k.pop('kind','rise'),k.pop('mat','white'),tr=.22,**k)
# One night every star went cold
SM('ONE',735,805,3.38,4.15);say('night','K',190,985,815,3.72,4.18,'rise','gold',dust=1)
SM('EVERY',485,345,4.06,5.95);say('star','K',190,742,350,4.36,5.80,'star','gold',dim=4.80);SM('WENT',1030,345,4.76,5.95);say('cold','K',200,1290,350,5.04,5.80,'cold','ice',fall=1)
# all but one, for her hands to hold
SM('ALL',700,350,6.28,7.42,hush=6.78);SM('BUT',855,350,6.55,7.42,hush=6.78);say('one','K',250,1105,360,6.76,7.42,'land','gold',dust=1)
SM('FOR',395,212,7.72,10.05);SM('HER',530,212,7.98,10.05);say('hands','K',215,470,440,8.17,10.0,'cup','gold',dust=1);SM('TO',1440,212,8.72,10.05);say('hold','K',215,1440,440,8.96,10.0,'hold','gold',dust=1)
# She walked it through the forest of stone
SM('SHE',1500,455,12.47,13.36);say('walked','K',165,1600,580,12.69,13.34,'walk','white');SM('IT',1745,660,13.12,13.36)
SM('THROUGH',850,222,13.36,15.45);SM('THE',1105,222,13.85,15.45);say('FOREST','C7',205,960,395,14.01,15.35,'grow','wood',tr=.02,matte='forest',ext=7,mo=.62)
SM('OF',1180,640,14.62,16.05);say('STONE','C9',150,1480,660,14.79,15.95,'drop','stone',tr=.02,ext=9,fall=1)
# past the giants, all alone
SM('PAST',860,222,15.62,18.9);SM('THE',1040,222,16.20,18.9);say('GIANTS','C9',250,960,455,16.42,18.75,'loom','stone',tr=.0,matte='giants',ext=12,sy=1.25)
SM('ALL',1165,655,17.12,19.35,sz=34);say('alone','K',96,1330,662,17.77,19.3,'drift','white')
# Higher, higher, into the black
say('higher,','K',170,400,640,28.22,29.75,'climb','white',matte='stair');say('higher,','K',230,1480,470,29.22,29.84,'climb','gold',matte='stair',dust=1)
SM('INTO',1290,300,29.98,30.98);SM('THE',1440,300,30.40,30.98);say('BLACK','C9',215,1375,500,30.69,31.06,'loom2','black',tr=.03,matte='release',ext=8)
# she opened her hands and gave it back
SM('SHE',1170,316,31.05,32.48);say('opened','K',180,1445,322,31.49,32.48,'open','white');SM('HER',1200,560,32.02,32.5);say('hands','K',175,1450,566,32.17,32.52,'cup','gold',dust=1)
SM('AND',1165,425,32.66,33.70);say('gave','K',235,1420,435,32.97,33.30,'give','gold',dust=1)
SM('IT',960,842,34.0,34.24);say('back','K',300,960,820,34.37,35.35,'fly','gold')
# Now the last star burns again
say('now','K',330,960,500,45.82,46.20,'land','gold',through=1,matte='sky')
SM('THE',960,424,46.30,48.62,sz=58,matte='sky');say('last star','K',235,960,430,46.60,48.62,'title','fire',split=(5,47.0),burn=47.97,dust=1,matte='sky')
say('burns','K',150,640,590,47.97,48.60,'rise','fire',burn=47.97);SM('AGAIN',1270,584,48.37,48.62,sz=62,mat='gold')
# and the dark is filled with light again
SM('AND',880,262,48.87,50.50);SM('THE',1040,262,49.32,50.50);say('DARK','C9',260,960,470,49.48,50.80,'dark','dark',tr=.05,ext=10,fill=49.98,matte='sky')
SM('IS',740,588,49.90,50.24,sz=58);say('filled','K',140,1240,594,50.02,50.62,'rise','gold')
SM('WITH',725,590,50.52,51.7,sz=58);say('LIGHT','C9',300,960,480,50.87,52.35,'light','light',tr=.06,ext=10,matte='sky');say('again','K',130,960,640,52.12,53.0,'rise','gold',dust=1)
for q in WORDS:
    F=skia.Font(TF[q['f']],q['sz']);F.setSubpixel(True);x=0;L=[];tr=q.get('tr',.0)*q['sz']
    for i,ch in enumerate(q['s']):
        g=F.textToGlyphs(ch)[0];p=F.getPath(g);b=p.computeTightBounds() if p else None
        nx=F.textToGlyphs(q['s'][i+1])[0] if i+1<len(q['s']) else None;kn=0
        if nx is not None: a_=F.getTypeface().getKerningPairAdjustments([g,nx]);kn=(a_[0] if a_ else 0)*q['sz']/F.getTypeface().getUnitsPerEm()
        if p and ch!=' ': L.append((p,x+b.centerX(),b.centerY(),b.height(),i,b.centerX()));q.setdefault('l',x+b.left());q['r']=x+b.right()
        x+=F.getWidths([g])[0]+tr+kn
    c=(q['l']+q['r'])/2;q['L']=[(p,gx-c,gy,gh,i,bx) for p,gx,gy,gh,i,bx in L];q['w']=q['r']-q['l'];q['cap']=max(l[3] for l in L)
def row(cx,gap,*ks):   # words on one line, evenly spaced, centred on cx; ks = (text, which one)
    W=[[q for q in WORDS if q['s']==k][n] for k,n in ks];g=[gap*(.66 if a['f']!='C5' and b['f']=='C5' else .80 if a['f']==b['f']=='C5' else 1) for a,b in zip(W,W[1:])];x=cx-(sum(q['w'] for q in W)+sum(g))/2
    for q,d in zip(W,g+[0]): q['x']=x+q['w']/2;x+=q['w']+d
row(960,54,('ONE',0),('night',0));row(960,52,('EVERY',0),('star',0),('WENT',0),('cold',0));row(960,58,('ALL',0),('BUT',0),('one',0));row(455,50,('FOR',0),('HER',0));row(960,60,('THROUGH',0),('THE',0));row(960,60,('PAST',0),('THE',1));row(1410,46,('OF',0),('STONE',0));row(1330,40,('ALL',1),('alone',0))
row(1375,60,('INTO',0),('THE',2));row(1440,48,('SHE',1),('opened',0));row(1440,48,('HER',1),('hands',1));row(1450,54,('AND',0),('gave',0));row(960,56,('THE',3),('last star',0));row(960,60,('AND',1),('THE',4));pass
def live(q,t): return q['a']-.05<=t<=q['b']+q.get('tail',.62)
def letters(q,t):
    """state of every letter: x,y (screen), sx,sy, rx,ry,rz (deg), alpha, blur, lit"""
    n=len(q['L']);sz=q['sz'];kd=q['kind'];out=[];S=star(t);tw=t-q['a'];small=q['f']=='C5'
    st=min(.045,.20/n) if small else min(.055,.26/n);du=.40 if small else .46;push=1+.035*cl(tw/2.5)
    for j,(p,gx,gy,gh,ci,_) in enumerate(q['L']):
        u=(j-(n-1)/2)/max(1,(n-1)/2);v=dict(x=gx*push,y=gy,sx=1.,sy=1.,rx=0.,ry=0.,rz=0.,a=1.,b=0.,lit=1.);k=(tw-j*st)/du;e=E3(k)
        v['a']=cl(k*2.2);v['b']=(1-e)*sz*.10
        if kd=='rise': v['y']+=(1-e)*sz*(.55 if small else .32);v['rx']=(1-e)*(-60 if not small else 0);v['x']+=(1-e)*sz*.10
        elif kd=='star':
            v['y']+=(1-e)*sz*.25;s=1+.35*(1-e);v['sx']=v['sy']=s;d=IO((t-q['dim']-j*.13)/.22);v['lit']=1.25*np.exp(-max(0,tw-j*st)*2.0)+1-.0*d;v['lit']=v['lit']*(1-d)+.10*d;v['lit']*=1-.5*(0<(t-q['dim']-j*.13)<.09)
        elif kd=='cold': e=E3((tw-j*.05)/.62);v['y']-=(1-e)*sz*.42;v['x']*=1+.30*(1-e);v['rz']=(1-e)*(8*(-1)**j);v['x']*=1-.03*cl(tw/.9);v['lit']=cl(tw/.5)
        elif kd=='land': e=E3(tw/.42);s=1+1.1*(1-e);v['sx']=v['sy']=s;v['x']*=s;v['a']=cl(tw/.16);v['b']=(1-e)*sz*.13;v['lit']=1+1.5*np.exp(-max(0,tw-.08)*4.5)
        elif kd=='cup': e=back_(k*.8,1.1);v['y']+=(1-e)*sz*.75-sz*.20*(u*u-.45);v['rz']=-u*7*min(e,1);v['b']=(1-E3(k))*sz*.10
        elif kd=='hold': e=IO((tw+.05)/.75);v['x']*=1+.75*(1-e);v['x']*=1-.035*np.sin(np.pi*cl((tw-.75)/.9));v['ry']=u*55*(1-e);v['a']=cl((tw-abs(u)*.02)/.22);v['b']=(1-e)*sz*.08;v['lit']=1+.5*np.sin(np.pi*cl((tw-.55)/.9))
        elif kd=='walk': k=(tw-j*.075)/.26;e=E3(k);sd=(-1)**j;v['a']=cl(k*2.5);v['y']+=-np.sin(np.pi*cl(k))*sz*.22+(1-e)*sz*.10;v['rz']=sd*13*(1-back_(k,2.2));v['x']-=(1-e)*sz*.22;v['b']=(1-e)*sz*.05
        elif kd=='grow': k=(tw-[.10,.0,.16,.05,.20,.08][j%6])/.75;e=back_(k,.9);v['sy']=max(.02,e);v['y']=-gh/2*v['sy']+(gy+gh/2);v['a']=cl(k*5);v['b']=(1-E3(k))*3
        elif kd=='drop': k=(tw+.02-j*.055)/.17;hitk=max(0,tw+.02-j*.055-.17);v['y']-=(1-cl(k)**2)*sz*1.5;v['a']=cl(k*2.4);v['b']=0;sq=.16*np.exp(-hitk*13)*np.cos(hitk*34) if k>=1 else -.12;v['sy']=1-sq;v['sx']=1+sq*.6;v['y']+=gh/2*sq;v['rz']=([2,-1.5,1,-2,1.5][j%5])*(k>=1)*(1-np.exp(-hitk*9))
        elif kd=='loom': k=(tw+.12-abs(u)*.12)/1.05;e=E3(k);v['sy']=q['sy'];v['y']=gy*q['sy']+(1-e)*sz*1.15-8*cl((tw-1)/2);v['a']=cl(k*3);v['b']=0
        elif kd=='loom2': k=(tw+.02-j*.03)/.6;e=E3(k);v['y']+=(1-e)*sz*.9;v['a']=cl(k*3);v['b']=(1-e)*5;v['lit']=E3((tw-.05-j*.05)/.5)
        elif kd=='drift': v['y']+=(1-e)*sz*.2;v['x']*=1+.16*max(0,tw-.2);v['y']+=np.sin(tw*1.3+j*1.9)*3.5*cl(tw);v['rz']=np.sin(tw*.9+j*2.3)*5*cl(tw*.6);v['lit']=1
        elif kd=='climb': k=(tw-j*.075)/.32;e=back_(k,1.8);v['a']=cl(k*2.4);v['y']+=(1-e)*sz*.62-j*sz*.10-tw*24;v['b']=(1-E3(k))*sz*.07;v['rz']=-(1-E3(k))*12
        elif kd=='open': e=back_((tw+.04)/.72,1.5);v['x']*=.42+.58*e;v['ry']=u*(1-E3((tw+.04)/.72))*82;v['a']=cl(tw/.14);v['b']=(1-E3(tw/.5))*sz*.07
        elif kd=='give': v['y']+=(1-e)*sz*.35-6*tw;v['b']=(1-e)*sz*.1
        elif kd=='fly': pass
        elif kd=='title':
            a0=0 if ci<q['split'][0] else q['split'][1]-.09-q['a'];jj=j if a0==0 else j-4;k=(tw-a0-jj*.05)/.55;e=E3(k);s=1+.5*(1-e);v['sx']=v['sy']=s;v['a']=cl(k*2.4);v['b']=(1-e)*sz*.12;v['y']+=(1-e)*sz*.12;v['lit']=1+.9*np.exp(-max(0,tw-a0-jj*.05-.1)*4)*(k>0)
        elif kd=='dark': e=E3((tw-abs(u)*.05)/.6);s=1+.22*(1-e);v['sx']=v['sy']=s;v['x']*=s;v['b']=(1-e)*sz*.05;v['a']=cl((tw-abs(u)*.05)/.25)
        elif kd=='light': k=(tw-abs(u)*.12)/.5;e=E3(k);s=1+.28*(1-e);v['sx']=v['sy']=s;v['x']*=s;v['a']=cl(k*2.6);v['b']=(1-e)*sz*.07;v['lit']=1+1.9*np.exp(-max(0,tw-.12)*2.6)+.10*np.sin(t*21+j)
        if q.get('burn') and kd=='rise': v['lit']=1.4
        if 'hush' in q: v['lit']*=1-.72*IO((t-q['hush'])/.3)
        X,Y=q['x']+v['x'],q['y']+v['y']
        # ---- leaving
        o=t-q['b']
        if o>0:
            r_=((j*7)%n)/n
            if kd=='give': g=EI((o-j*.07)/.58);X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g-60*np.sin(np.pi*g);v['sx']*=1-.93*g;v['sy']*=1-.93*g;v['rz']+=50*g;v['lit']=1+2.2*g;v['a']*=1-cl((g-.86)/.14)
            elif q.get('through'): g=EI(o/.42);X=960+(X-960)*(1+1.6*g);Y=470+(Y-470)*(1+1.6*g);v['sx']*=1+1.6*g;v['sy']*=1+1.6*g;v['b']+=30*g;v['a']*=1-cl(o/.34)
            elif kd=='light': g=EI((o-abs(u)*.06)/.60);X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g;v['sx']*=1-.96*g;v['sy']*=1-.96*g;v['a']*=1-cl((g-.8)/.2);v['lit']+=2*g
            elif kd=='dark': v['a']*=1-IO((o-abs(u)*.05)/.16)
            elif kd=='loom': g=EI(o/.60);Y+=g*sz*.9;v['a']*=1-IO(o/.55)
            elif q.get('fall'): g=cl((o-r_*.14)/.44);Y+=g*g*sz*.35;v['rz']+=(-1)**j*10*g;v['a']*=1-IO(g);v['b']+=g*sz*.03
            else: g=cl((o-r_*(.05 if small else .16))/(.28 if small else .40));Y-=g*g*sz*.12;v['a']*=1-IO(g);v['b']+=g*sz*.07
        if kd=='fly':
            k=E3((tw)/.40);z=2.6+(1.12-2.6)*k;z*=1-.10*cl((tw-.3)/.7);g=EI((t-q['b']+.25-(3-j)*.05)/.72);X,Y=960+(gx)*z,q['y']-95+(gy+95)*z;X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g;z*=1-.97*g
            v.update(sx=z,sy=z,a=cl(tw/.18)*(1-cl((g-.88)/.12)),b=(1-k)*34,lit=1+2.4*g+.8*np.exp(-max(0,tw)*3),ry=0,rz=-40*g)
        v['X'],v['Y']=X,Y;out.append(v)
    return out
SF=skia.Surface(w,h);CV=SF.getCanvas()
def H3(v):   # letter plane -> screen, 1500 px lens
    a,b,c=np.radians([v['rx'],v['ry'],v['rz']]);Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Ry=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Rz=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    R=Rx@Ry@Rz@np.diag([v['sx'],v['sy'],1]);P=np.array([[1,0,0],[0,1,0],[0,0,1/1500.]]);M=(P@R)[:,:2];M=np.column_stack([M,[0,0,1.]]);return np.array([[1,0,v['X']],[0,1,v['Y']],[0,0,1.]])@M
def ink(q,t,sub=4):
    """coverage, lit, side of one word, with motion blur"""
    acc=np.zeros((h,w,4),'f4')
    for s in range(sub):
        CV.clear(0);t_=t+((s+.5)/sub-.5)*.5/30;V=letters(q,t_);S=star(t_)
        for pas in ((1,0) if q.get('ext') else (0,)):
            for v,(p,gx,gy,gh,ci,bx) in zip(V,q['L']):
                if v['a']<=.004: continue
                pc=skia.Path(p);M=H3(v);m0=skia.Matrix.Translate(-bx,-gy);pt=skia.Paint(AntiAlias=True)
                lt=cl(v['lit']/4)
                if v['b']>.5: pt.setImageFilter(skia.ImageFilters.Blur(v['b']/max(v['sx'],.05),v['b']/max(v['sy'],.05)))
                rng=range(q['ext'],0,-1) if pas else (0,)
                for d in rng:
                    f=1-.0042*d;vp=np.array([960.,620.]);D=np.array([[f,0,vp[0]*(1-f)],[0,f,vp[1]*(1-f)],[0,0,1]])@M
                    pt.setColor4f(skia.Color4f(lt,1. if pas else 0.,1.,v['a'] if not pas else v['a']**2));CV.save();CV.concat(skia.Matrix.MakeAll(*D.reshape(-1)));CV.concat(m0);CV.drawPath(pc,pt);CV.restore()
        a=np.asarray(SF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType),'f4')/255   # unpremultiplied
        acc[...,0]+=a[...,3];acc[...,1]+=a[...,0]*4*a[...,3];acc[...,2]+=a[...,1]*a[...,3]
    acc/=sub;A=np.maximum(acc[...,0],1e-4);return acc[...,0],acc[...,1]/A,acc[...,2]/A
YY,XX=np.mgrid[0:h,0:w].astype('f4')
def fbm(seed,base,oc=5):
    r=np.random.default_rng(seed);o=np.zeros((h,w),'f4')
    for k in range(oc): o+=cv2.resize(r.random((int(base*2**k*9/16)+2,base*2**k+2)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)/2**k
    return (o-o.mean())/o.std()
NZ={}
def noise(seed,base):
    if (seed,base) not in NZ: NZ[seed,base]=fbm(seed,base)
    return NZ[seed,base]
def flow(seed,base,dx,dy): return np.roll(noise(seed,base),(int(dy)%h,int(dx)%w),(0,1))
WARM=np.array([1.,.965,.90],'f4');GOLD=np.array([1.,.70,.32],'f4');ICE=np.array([.62,.84,1.],'f4')
def shade(q,t,A,lit,side,S,y0,y1,x0,x1):
    """colour of the letters and what they give off (linear light)"""
    X,Y=XX[y0:y1,x0:x1],YY[y0:y1,x0:x1];sz=q['sz'];m=q['mat'];tw=t-q['a'];cap=q['cap'];sg=max(1.1,sz*.012)
    g=cv2.GaussianBlur(A,(0,0),sg);gx=cv2.Sobel(g,cv2.CV_32F,1,0)/8*sg*2.2;gy=cv2.Sobel(g,cv2.CV_32F,0,1)/8*sg*2.2;dx,dy=S[0]-X,S[1]-Y;d=np.sqrt(dx*dx+dy*dy)+1;rim=np.clip(-(gx*dx+gy*dy)/d,0,1)*1.6;far=1/(1+(d/620)**2);top=np.clip(-gy*1.4,0,1)
    v=np.clip((q['y']-Y)/max(cap,1),-.3,1.3);c3=lambda k,c:k[...,None]*c;yes=lit[...,None]
    if m=='white': col=c3(.72+.20*v,WARM)*yes;em=col*.10+c3(rim*far*.9,GOLD)
    elif m=='gold': k=np.clip(v,0,1);col=(c3(.80+.10*k,WARM)*(.45+.55*k[...,None])+c3(.70*(1-k)+.12,GOLD))*np.minimum(yes,1.35)*np.where(yes<1,yes*.6+.4*yes**2,1);em=c3(np.maximum(lit-.15,0)*.42,GOLD)+c3(rim*far*.8,GOLD)
    elif m=='ice':
        f=np.clip(noise(7,24)[y0:y1,x0:x1]*.5+.5,0,1.6);fr=cl(tw/.7);edge=np.clip(A*(1-cv2.GaussianBlur(A,(0,0),sz*.03))*3,0,1);col=c3(.42+.22*v+.20*f*fr+.55*edge*fr,ICE*fr+WARM*(1-fr));sp=np.clip(noise(8,220)[y0:y1,x0:x1]-2.3+.5*np.sin(X*.05+t*7),0,2)*fr;col+=c3(sp*1.6,np.array([.9,.97,1.],'f4'));em=c3(.10+edge*.18+sp*.6,ICE)
    elif m=='wood': n_=np.clip(.5+.22*flow(5,60,0,0)[y0:y1,x0:x1],0,1.4);col=c3((.50+.42*v)*(.72+.5*n_),np.array([.72,.98,.93],'f4'));col=col*(1-side[...,None])+c3(side*(.05+.06*v),np.array([.3,.8,.85],'f4'));em=c3(.05+top*.10,np.array([.35,.9,1.],'f4'))+c3(rim*far*1.0,GOLD)
    elif m=='stone': n_=noise(11,40)[y0:y1,x0:x1];cr=np.clip(1-np.abs(noise(12,14)[y0:y1,x0:x1])*16,0,1);col=c3(np.clip(.52+.24*v+.10*n_,.08,1.2)*(1-.65*cr),np.array([.93,.96,.90],'f4'));col=col*(1-side[...,None])+c3(side*(.045+.03*n_.clip(0,2)),np.array([.5,.8,.8],'f4'));em=c3(rim*far*1.3+top*.10,GOLD*.7+WARM*.3)
    elif m=='black':
        sg2=sz*.02;edge=np.clip(A*(1-cv2.GaussianBlur(A,(0,0),sg2))*2.4,0,1)*(1-side);st=np.clip(noise(14,420)[y0:y1,x0:x1]-2.1,0,3)*A*(1-side);col=c3(.004+0*A,ICE);em=c3((edge*(.34+1.5*far)+rim*1.7*(1-side)+.05)*lit,GOLD*.55+WARM*.45)+c3(st*.9*lit,np.array([.85,.92,1.],'f4'));col=col+em*.9;em=em*.9
    elif m=='fire':
        b=IO((t-q['burn'])/.35);n_=flow(21,26,0,-t*520)[y0:y1,x0:x1]*.5+flow(22,60,30*np.sin(t),-t*860)[y0:y1,x0:x1]*.35;k=np.clip(1.05-v*.85+n_*.42,0,1.6);base=c3(.80+.12*v,WARM)*np.minimum(yes,1.5);fl=np.stack([np.clip(k*2.6,0,1.9),np.clip(k*1.35-.18,0,1.45),np.clip(k*.95-.62,0,.9)],-1)+c3(.42*np.clip(v,0,1),np.array([1,.45,.12],'f4'));col=base*(1-b)+fl*b;em=c3((lit*.10)*(1-b)+0*A,GOLD)+fl*b*.62+c3(rim*far*.4,GOLD)
    elif m=='dark':
        ed=np.clip(A*(1-cv2.GaussianBlur(A,(0,0),sz*.018))*2.4,0,1)*(1-side);lv=IO((t-q['fill']+.05)/.62)*1.18-.08;sur=lv+.035*np.sin(X*.021+t*9)+.02*np.sin(X*.047-t*13);inn=np.clip((sur-v)*22,0,1)*(1-side);line=np.exp(-((sur-v)/.022)**2)*(1-side)*(0<lv<1.05)
        neb=np.clip(.42+.25*flow(31,18,t*40,-t*90)[y0:y1,x0:x1],0,1.4);st=np.clip(flow(32,420,0,-t*60)[y0:y1,x0:x1]-1.9,0,3);f=c3(neb*.75,np.array([1.,.66,.36],'f4'))+c3(np.clip(1.2-neb,0,1)*.45,np.array([.62,.46,1.],'f4'))+c3(st*1.4,WARM)
        col=c3(.006+0*A,ICE)+c3(ed*(.35+.4*far),WARM)+f*inn[...,None]+c3(line*1.7,WARM);em=c3(ed*.07,GOLD)+f*(inn*.30)[...,None]+c3(line*1.0,GOLD)
    elif m=='light': col=c3((1.05+.25*v)*np.minimum(lit,2.),np.array([1.,.94,.80],'f4'))*(1-side[...,None])+c3(side*.55,GOLD);em=c3(lit*.62,np.array([1.,.76,.42],'f4'))
    if q['f']=='C5': em=em*.7
    return col,em
def dust(q):   # what the word turns into: grains that go home to the star, or fall
    if 'D' in q: return q['D']
    r=np.random.default_rng(100+q['id']);a,_,sd=ink(q,min(q['b'],q['b']-.01),1);a=a*(sd<.5);ys,xs=np.where(a>.5);N=min(520,int(q['w']*.75)) if len(ys) else 0;i=r.integers(0,max(1,len(ys)),N);P=np.stack([xs[i],ys[i]],1).astype(float) if N else np.zeros((0,2));fr=(P[:,0]-P[:,0].min())/max(1,np.ptp(P[:,0])) if N else np.zeros(0)
    q['D']=(P,q['b']-.02+.10*fr+r.uniform(0,.26,N),r.uniform(.65,1.25,N),r.normal(0,1,(N,2)),r.pareto(2.6,N)*.5+.55,r.uniform(0,6.28,N));return q['D']
def grains(q,t,buf):
    if not(q.get('dust') or q.get('fall')) or not q['b']-.05<t<q['b']+1.6: return
    P,t0,lf,rv,s,ph=dust(q)
    for sub in range(3):
        tt=t+(sub/3-.33)*.5/30;u=(tt-t0)/lf;on=(u>0)&(u<1)
        if not on.any(): continue
        p,k,v,z,f=P[on],u[on],rv[on],s[on],ph[on];S=star(tt)
        if q.get('fall'): X=p+v*[26,14]*k[:,None]+np.stack([10*np.sin(f+tt*3),190*k**2],1);I=(1-k)**1.5;c=ICE if q['mat']=='ice' else np.array([.75,.80,.74],'f4')*.5
        else: e=(k**2.3)[:,None];X=p*(1-e)+S*e+v*[46,34]*np.sin(np.pi*k)[:,None]+np.stack([22*np.sin(k*7+f),22*np.cos(k*6+f)-30*np.sin(np.pi*k)],1);I=np.minimum(1,k*7)*(1-k**6);c=GOLD
        I=I*z*(.65+.35*np.sin(tt*26+f))/3*2.6;put(buf,X,I,c)
def put(buf,X,I,c):
    x,y=X[:,0]-.5,X[:,1]-.5;xi,yi=np.floor(x).astype(int),np.floor(y).astype(int);fx,fy=x-xi,y-yi
    for a in(0,1):
        for b in(0,1): xx,yy=xi+a,yi+b;ok=(xx>=0)&(xx<w)&(yy>=0)&(yy<h);np.add.at(buf,(yy[ok],xx[ok]),(I*(fx if a else 1-fx)*(fy if b else 1-fy))[ok,None]*c)
EMB=np.random.default_rng(77)
E_t=EMB.uniform(47.95,49.0,520);E_x=EMB.uniform(-1,1,520);E_v=EMB.normal(0,1,(520,2));E_s=EMB.pareto(2.4,520)*.5+.5;E_l=EMB.uniform(.5,1.2,520)
def embers(t,buf):   # off the burning title
    q=next(z for z in WORDS if z['kind']=='title');u=(t-E_t)/E_l;on=(u>0)&(u<1)
    if on.any(): k=u[on];put(buf,np.stack([q['x']+E_x[on]*q['w']*.5+E_v[on,0]*24*k+14*np.sin(k*9+E_x[on]*40),q['y']-60+E_v[on,1]*40-250*k**1.2],1),E_s[on]*np.minimum(1,k*8)*(1-k)**1.2*2.6*(.7+.3*np.sin(t*40+E_x[on]*90)),np.array([1.,.52,.16],'f4'))
def bloom(x,ks):
    o=0
    for k,g in ks: s=cv2.resize(x,(w//k,h//k),interpolation=cv2.INTER_AREA);o=o+g*cv2.resize(cv2.GaussianBlur(s,(0,0),2.4),(w,h),interpolation=cv2.INTER_CUBIC)
    return o
def frame(img,t,M):
    ws=[q for q in WORDS if live(q,t)];gr=[q for q in WORDS if (q.get('dust') or q.get('fall')) and q['b']-.05<t<q['b']+1.6];em_=47.9<t<50.3
    if not(ws or gr or em_): return None
    lin=(img.astype('f4')/255)**2.2;E_=np.zeros((h,w,3),'f4');S=star(t);rays=None;bars=1.
    if t<45.1: k=1-bez((t-43.65)/1.45,70);bars=((YY>138*k)&(YY<h-138*k)).astype('f4')[...,None]
    for q in ws:
        A,lit,side=ink(q,t,12 if q['kind']=='drop' and t<q['a']+.55 else 8 if t>q['b'] and q['kind'] in('give','fly','light') else 5);A=A.copy()
        if q['kind'] in('loom','loom2'): mv=max(1-E3((t-q['a'])/1.0),cl((t-q['b'])/.3));A*=np.clip((q['y']+12-YY)/(8+(190 if q['kind']=='loom' else 90)*mv),0,1)   # out of the mist
        mk=M(q['matte'],t) if q.get('matte') else None
        if mk is not None: A*=1-mk*q.get('mo',1.)
        ys,xs=np.where(A>.003)
        if not len(ys): continue
        pd=int(q['sz']*.2)+12;y0,y1,x0,x1=max(0,ys.min()-pd),min(h,ys.max()+pd),max(0,xs.min()-pd),min(w,xs.max()+pd);sl=(slice(y0,y1),slice(x0,x1));a=A[sl]
        col,em=shade(q,t,a,lit[sl],side[sl],S,y0,y1,x0,x1)
        sh=cv2.GaussianBlur(a,(0,0),max(5,q['sz']*.07));sh=np.clip(sh*1.5,0,1)*(.15 if q['mat']=='light' else .72 if q.get('burn') else .50)*(1-mk[sl] if mk is not None else 1)
        L=lin[sl]*(1-sh[...,None]);lin[sl]=L*(1-a[...,None])+col*a[...,None];E_[sl]+=em*a[...,None]
        if q['mat']=='light': rays=(em*a[...,None],sl)
    G=np.zeros((h,w,3),'f4')
    for q in gr: grains(q,t,G)
    if em_: embers(t,G)
    if gr or em_: E_+=cv2.GaussianBlur(G,(0,0),.95)*3.2
    lin+=(cv2.GaussianBlur(G,(0,0),.95)*3.2 if gr or em_ else 0)*bars+bloom(E_,((2,.30),(6,.34),(18,.30),(48,.26)))*bars
    if rays is not None:   # light through the letters, away from the star
        r=np.zeros((h,w,3),'f4');r[rays[1]]=rays[0];s=cv2.resize(r,(480,270),interpolation=cv2.INTER_AREA);o=0;c=S/4
        for k in range(26): z=1+.030*k+.0022*k*k;o=o+cv2.warpAffine(s,np.array([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]],'f4'),(480,270))*.90**k*(1-k/26)*1.25
        lin+=cv2.resize(cv2.GaussianBlur(o,(0,0),1.6),(w,h),interpolation=cv2.INTER_CUBIC)*.060
    lin=np.where(lin>.80,.80+.20*(1-np.exp(-(lin-.80)/.20*.8)),lin)
    n=np.random.default_rng(int(t*30)).normal(0,1.6,(h,w,1)).astype('f4');ch=np.clip(np.abs(lin-(img/255.)**2.2).sum(2,keepdims=True)*12,0,1)
    return np.clip(np.clip(lin,0,1)**(1/2.2)*255+n*ch,0,255).astype('u1')
def main():
    F,O,MD=sys.argv[1:4];a=int(sys.argv[4]) if len(sys.argv)>4 else 0;n=int(sys.argv[5]) if len(sys.argv)>5 else 1720;stp=int(sys.argv[6]) if len(sys.argv)>6 else 1;os.makedirs(O,exist_ok=True);cv2.setNumThreads(1)
    def matte(k,t):
        f=round(t*30);p=f'{MD}/{k}/{f:05d}.jpg'
        if CUTS[shot(t)]['n']!=k or not os.path.exists(p): return None
        m=cv2.imread(p,0).astype('f4')/255;z,P=move(shot(t),t);return cv2.warpAffine(m,np.array([[z,0,P[0]-960*z],[0,z,P[1]-540*z]],'f4'),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for f in range(a,min(1720,a+n),stp):
        op=f'{O}/{f:05d}.jpg';src=f'{F}/{f:05d}.png'
        if os.path.exists(op) or not os.path.exists(src): continue
        img=cv2.imread(src);r=frame(img[...,::-1],f/30,matte);cv2.imwrite(op,img if r is None else r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__': main()
