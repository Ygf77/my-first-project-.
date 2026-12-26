"""The words of the song, sung on screen. Every letter is its own object with perspective, motion blur and light from the scene, and can stand behind what is in the shot.
Built on the lettering of The Last Star. Also lays in the big words from iron.py and the sparks, glass and gold that drift between us and the picture.
python lyrics.py FRAMES OUT DEPTH IRON [first] [count] [step]"""
import sys,os,cv2,numpy as np,skia,json
HERE=os.path.dirname(os.path.abspath(__file__));w,h=1920,1080;FPS=24;LAST=1522
CUT=json.load(open(HERE+'/../comp/cuts.json'));HITS=json.load(open(HERE+'/../comp/hits.json'))
TF={k:skia.Typeface.MakeFromFile(f'{HERE}/../comp/fonts/{v}.ttf') for k,v in dict(K='KaushanScript-Regular',C5='Cinzel-500',C7='Cinzel-700',C9='Cinzel-900').items()}
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def E3(x): x=cl(x);return 1-(1-x)**3.2              # arrive softly
def EI(x): x=cl(x);return x**2.4                      # leave, gathering speed
def IO(x): x=cl(x);return x*x*x*(x*(6*x-15)+10)
def back_(x,k=1.4): x=cl(x)-1;return 1+(k+1)*x**3+k*x*x
# ---------------- the light of each scene, and the blows
STAR=[(0,560,300),(8.3,640,260),(9.3,960,420),(10.8,960,900),(11.8,1450,420),(13.3,1000,300),(14.8,1100,420),(16.3,900,980),(26.4,960,420),(27.9,1130,380),(28.9,960,470),(29.9,960,300),(32.4,560,560),(33.4,960,900),(34.4,820,400),(35.9,520,600),(36.9,1180,760),(40.3,960,640),(41.9,1250,480),(43.45,960,420),(43.95,1000,560),(44.45,1380,420),(44.95,1000,560),(45.4,820,400),(45.95,960,520),(46.4,1100,300),(48.4,960,500),(60.0,960,1000)]
def star(t): return np.array([q for q in STAR if q[0]<=max(t,0)][-1][1:],float)
def shake(t):
    x=y=0
    for i,(b,g) in enumerate(HITS):
        d=t-b
        if 0<=d<1.3: a=g*np.exp(-d*5);x+=a*np.sin(d*61+i);y+=a*np.cos(d*53+i*2)
    return np.array([x,y])*.8
# ---------------- the words: text, font, size, centre x, baseline y, in, out, how it moves, what it is made of
WORDS=[]
def say(s,f,sz,x,y,a,b,kind='rise',mat='white',**k): WORDS.append(dict(s=s,f=f,sz=sz,x=x,y=y,a=a-.09,b=b,kind=kind,mat=mat,id=len(WORDS),**k))
SM=lambda s,x,y,a,b,**k: say(s,'C7',k.pop('sz',46)*1.1,x,y,a,b,k.pop('kind','rise'),k.pop('mat','white'),tr=.22,**k)
# I dragged my heart through fire and rain
SM('I',215,330,8.78,9.58,sz=110,z=.62);say('dragged','K',215,560,345,9.12,9.58,'drag','white',z=.62)
SM('MY',520,640,9.64,10.44,sz=78);say('heart','K',330,960,850,10.18,10.52,'beat','rose',dust=1)
say('THROUGH','C7',170,960,520,10.72,10.94,'dive','white',tr=.10)
say('FIRE','C9',430,960,690,11.13,11.66,'blaze','fire',tr=.04,burn=11.13,dust=1)
SM('AND',900,330,11.86,12.62,sz=78);say('RAIN','C9',230,1480,560,12.04,12.56,'rain','night',tr=.08,fall=1)
SM('I',1190,430,12.66,13.26,sz=120,mat='night');say('wore','K',290,1500,560,12.94,13.26,'land','night')
# I wore my love just like a chain
SM('MY',980,300,13.62,14.72,sz=64);say('love','K',380,1390,470,14.02,14.70,'hold','rose',dust=1)
SM('JUST',760,330,14.76,16.22,sz=66);say('like a','K',190,1090,335,15.08,16.20,'rise','white')
# Let it go
say('let','K',300,390,480,26.76,27.86,'climb','white',z=.60);say('it','K',300,1530,470,27.30,27.86,'climb','white',z=.60)
say('go','K',470,1440,470,28.20,28.82,'fly','gold',to=(960,440),z=.72)
# Close your heart. Open your mind.   (her voice)
SM('CLOSE YOUR',1500,400,30.02,31.00,sz=64,mat='night');say('heart','K',300,1480,630,30.36,30.94,'shut','night')
SM('OPEN YOUR',1480,400,31.20,32.24,sz=64,mat='night');say('mind','K',330,1480,640,31.50,32.22,'open','night')
# Leave the weight of the year behind
say('leave','K',250,560,380,33.74,34.30,'rise','gold',dust=1,z=.72);SM('THE',960,372,34.10,34.36,sz=66)
SM('OF THE',700,236,34.86,35.84,sz=60);say('YEAR','C7',130,1010,240,35.26,35.84,'land','white',tr=.12)
say('behind','K',340,960,560,35.92,36.62,'away','white',to=(1130,330))
# From the chain that held me
SM('FROM THE',560,300,42.80,43.92,sz=66);say('CHAIN','C9',270,1010,330,43.30,43.94,'drop','steel',tr=.03,ext=12,fall=1)
SM('THAT',600,300,43.78,44.78,sz=70);say('HELD','C9',290,960,900,44.20,44.66,'hold','steel',tr=.05,ext=12)
say('me','K',440,960,620,44.80,45.22,'land','rose',dust=1)
# the name under the title
say('Tait','K',124,960,1004,61.47,62.77,'rise','gold',dust=1)
for q in WORDS:
    F=skia.Font(TF[q['f']],q['sz']);F.setSubpixel(True);x=0;L=[];tr=q.get('tr',.0)*q['sz']
    for i,ch in enumerate(q['s']):
        g=F.textToGlyphs(ch)[0];p=F.getPath(g);b=p.computeTightBounds() if p else None
        nx=F.textToGlyphs(q['s'][i+1])[0] if i+1<len(q['s']) else None;kn=0
        if nx is not None: a_=F.getTypeface().getKerningPairAdjustments([g,nx]);kn=(a_[0] if a_ else 0)*q['sz']/F.getTypeface().getUnitsPerEm()
        if p and ch!=' ': L.append((p,x+b.centerX(),b.centerY(),b.height(),i,b.centerX()));q.setdefault('l',x+b.left());q['r']=x+b.right()
        x+=F.getWidths([g])[0]+tr+kn
    c=(q['l']+q['r'])/2;q['L']=[(p,gx-c,gy,gh,i,bx) for p,gx,gy,gh,i,bx in L];q['w']=q['r']-q['l'];q['cap']=max(l[3] for l in L)
def row(cx,gap,*ks):   # words on one line, evenly spaced, centred on cx
    W=[[q for q in WORDS if q['s']==k][n] for k,n in ks];x=cx-(sum(q['w'] for q in W)+gap*(len(W)-1))/2
    for q in W: q['x']=x+q['w']/2;x+=q['w']+gap
row(560,52,('I',0),('dragged',0));row(1450,46,('I',1),('wore',0));row(1220,60,('MY',1),('love',0));row(960,58,('JUST',0),('like a',0));row(740,56,('leave',0),('THE',0));row(960,56,('OF THE',0),('YEAR',0));row(900,60,('FROM THE',0),('CHAIN',0))
WORDS=[q for q in WORDS if q['s']!='THAT']
def live(q,t): return q['a']-.05<=t<=q['b']+q.get('tail',.62)
def letters(q,t):
    """state of every letter: x,y (screen), sx,sy, rx,ry,rz (deg), alpha, blur, lit"""
    n=len(q['L']);sz=q['sz'];kd=q['kind'];out=[];S=star(t);tw=t-q['a'];small=q['f']=='C7' and q.get('tr')==.22
    st=min(.045,.20/n) if small else min(.055,.26/n);du=.40 if small else .46;push=1+.035*cl(tw/2.5)
    for j,(p,gx,gy,gh,ci,_) in enumerate(q['L']):
        u=(j-(n-1)/2)/max(1,(n-1)/2);v=dict(x=gx*push,y=gy,sx=1.,sy=1.,rx=0.,ry=0.,rz=0.,a=1.,b=0.,lit=1.);k=(tw-j*st)/du;e=E3(k)
        v['a']=cl(k*2.2);v['b']=(1-e)*sz*.10
        if kd=='rise': v['y']+=(1-e)*sz*(.55 if small else .32);v['rx']=(1-e)*(-60 if not small else 0);v['x']+=(1-e)*sz*.10
        elif kd=='drag': k=(tw-(n-1-j)*.05)/.42;e=E3(k);v['x']+=(1-e)*sz*2.2-tw*46;v['rz']=(1-e)*16;v['b']=(1-e)*sz*.10;v['a']=cl(k*2.4);v['y']+=np.sin(tw*13+j*.9)*sz*.012
        elif kd=='beat':
            e=E3((tw+.02)/.30);bt=sum(np.exp(-max(0,tw-c)*13)*(tw>=c) for c in(.14,.29,.62));s=(1+1.0*(1-e))*(1+.13*bt);v['sx']=v['sy']=s;v['x']*=s;v['y']-=(s-1)*sz*.12;v['a']=cl(tw/.10);v['b']=(1-e)*sz*.12;v['lit']=.9+1.0*bt
        elif kd=='dive': e=E3((tw-abs(u)*.03)/.26);s=1+1.6*(1-e);v['sx']=v['sy']=s;v['x']*=s;v['a']=cl(tw/.09);v['b']=(1-e)*sz*.2;v['y']+=tw*150
        elif kd=='blaze': e=E3((tw-abs(u)*.05)/.30);v['sy']=.25+.75*back_((tw-abs(u)*.05)/.34,2.0);v['y']=gy*v['sy'];v['a']=cl((tw-abs(u)*.05)/.07);v['b']=(1-e)*sz*.05;v['lit']=1+1.8*np.exp(-max(0,tw)*6)+.12*np.sin(t*31+j*2);v['x']*=1+.05*tw
        elif kd=='rain': k=(tw-[.0,.09,.04,.13][j%4])/.24;v['y']-=(1-cl(k)**2)*sz*3.4;v['a']=cl(k*3);v['sy']=1+.9*(1-cl(k));q_=max(0,k-1);v['y']+=np.exp(-q_*3)*np.sin(q_*9)*sz*.05
        elif kd=='shut': e=IO((tw)/.55);v['x']*=1.5-.5*e;v['a']=cl(tw/.12);v['ry']=u*50*(1-e);v['b']=(1-e)*sz*.06;v['sx']=v['sy']=1-.10*IO((tw-.40)/.3)
        elif kd=='away': e=E3(tw/.24);v['x']*=1+.4*(1-e);v['a']=cl(tw/.10);v['b']=(1-e)*sz*.10
        elif kd=='star':
            v['y']+=(1-e)*sz*.25;s=1+.35*(1-e);v['sx']=v['sy']=s;d=IO((t-q['dim']-j*.13)/.22);v['lit']=1.25*np.exp(-max(0,tw-j*st)*2.0)+1-.0*d;v['lit']=v['lit']*(1-d)+.10*d;v['lit']*=1-.5*(0<(t-q['dim']-j*.13)<.09)
        elif kd=='cold': e=E3((tw-j*.05)/.62);v['y']-=(1-e)*sz*.42;v['x']*=1+.30*(1-e);v['rz']=(1-e)*(8*(-1)**j);v['x']*=1-.03*cl(tw/.9);v['lit']=cl(tw/.5)
        elif kd=='land': e=E3(tw/.42);s=1+1.1*(1-e);v['sx']=v['sy']=s;v['x']*=s;v['a']=cl(tw/.16);v['b']=(1-e)*sz*.13;v['lit']=1+1.5*np.exp(-max(0,tw-.08)*4.5)
        elif kd=='cup': e=back_(k*.8,1.1);v['y']+=(1-e)*sz*.75-sz*.20*(u*u-.45);v['rz']=-u*7*min(e,1);v['b']=(1-E3(k))*sz*.10
        elif kd=='hold': e=IO((tw+.05)/.75);v['x']*=1+.75*(1-e);v['x']*=1-.035*np.sin(np.pi*cl((tw-.75)/.9));v['ry']=u*55*(1-e);v['a']=cl((tw-abs(u)*.02)/.22);v['b']=(1-e)*sz*.08;v['lit']=1+.5*np.sin(np.pi*cl((tw-.55)/.9))
        elif kd=='walk': k=(tw-j*.075)/.26;e=E3(k);sd=(-1)**j;v['a']=cl(k*2.5);v['y']+=-np.sin(np.pi*cl(k))*sz*.22+(1-e)*sz*.10;v['rz']=sd*13*(1-back_(k,2.2));v['x']-=(1-e)*sz*.22;v['b']=(1-e)*sz*.05
        elif kd=='grow': k=(tw-[.10,.0,.16,.05,.20,.08][j%6])/.75;e=back_(k,.9);v['sy']=max(.02,e);v['y']=-gh/2*v['sy']+(gy+gh/2);v['a']=cl(k*5);v['b']=(1-E3(k))*3
        elif kd=='drop': k=(tw+.02-j*.055)/.17;hitk=max(0,tw+.02-j*.055-.17);v['y']-=(1-cl(k)**2)*sz*2.2;v['a']=cl(k*2.4);v['b']=0;sq=.16*np.exp(-hitk*13)*np.cos(hitk*34) if k>=1 else -.12;v['sy']=1-sq;v['sx']=1+sq*.6;v['y']+=gh/2*sq;v['rz']=([2,-1.5,1,-2,1.5][j%5])*(k>=1)*(1-np.exp(-hitk*9))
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
        sk=shake(t);X,Y=q['x']+v['x']+sk[0],q['y']+v['y']+sk[1]
        # ---- leaving
        o=t-q['b']
        if o>0:
            r_=((j*7)%n)/n
            if kd=='away': g=EI(o/.55);T_=np.array(q['to']);X=X*(1-g)+T_[0]*g;Y=Y*(1-g)+T_[1]*g;v['sx']*=1-.97*g;v['sy']*=1-.97*g;v['a']*=1-cl((g-.8)/.2);v['rz']+=-12*g
            elif kd=='give': g=EI((o-j*.07)/.58);X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g-60*np.sin(np.pi*g);v['sx']*=1-.93*g;v['sy']*=1-.93*g;v['rz']+=50*g;v['lit']=1+2.2*g;v['a']*=1-cl((g-.86)/.14)
            elif q.get('through'): g=EI(o/.42);X=960+(X-960)*(1+1.6*g);Y=470+(Y-470)*(1+1.6*g);v['sx']*=1+1.6*g;v['sy']*=1+1.6*g;v['b']+=30*g;v['a']*=1-cl(o/.34)
            elif kd=='light': g=EI((o-abs(u)*.06)/.60);X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g;v['sx']*=1-.96*g;v['sy']*=1-.96*g;v['a']*=1-cl((g-.8)/.2);v['lit']+=2*g
            elif kd=='dark': v['a']*=1-IO((o-abs(u)*.05)/.16)
            elif kd=='loom': g=EI(o/.60);Y+=g*sz*.9;v['a']*=1-IO(o/.55)
            elif q.get('fall'): g=cl((o-r_*.14)/.44);Y+=g*g*sz*.35;v['rz']+=(-1)**j*10*g;v['a']*=1-IO(g);v['b']+=g*sz*.03
            else: g=cl((o-r_*(.05 if small else .16))/(.28 if small else .40));Y-=g*g*sz*.12;v['a']*=1-IO(g);v['b']+=g*sz*.07
        if kd=='fly':
            S=np.array(q.get('to',S),float);k=E3((tw)/.36);z=2.4+(1.0-2.4)*k;z*=1-.10*cl((tw-.3)/.7);g=EI((t-q['b']+.25-(n-1-j)*.05)/.72);X,Y=960+(gx)*z,q['y']-.32*sz+(gy+.32*sz)*z;X=X*(1-g)+S[0]*g;Y=Y*(1-g)+S[1]*g;z*=1-.97*g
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
        CV.clear(0);t_=t+((s+.5)/sub-.5)*.5/FPS;V=letters(q,t_);S=star(t_)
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
    elif m=='rose': k=np.clip(v,0,1);col=(c3(.95+.10*k,np.array([1.,.86,.88],'f4'))*k[...,None]**.6+c3(1.0-.35*k,np.array([1.,.10,.30],'f4'))*(1-k[...,None]**.6))*np.minimum(yes,1.5);em=c3(np.maximum(lit-.2,0)*.42,np.array([1.,.10,.28],'f4'))+c3(rim*far*.6,WARM)
    elif m=='night':   # deep violet ink with a lit edge, for the bright scenes
        ed=np.clip(A*(1-cv2.GaussianBlur(A,(0,0),max(1.2,sz*.014)))*2.4,0,1);col=c3(.028+.05*(1-np.clip(v,0,1)),np.array([.55,.10,1.],'f4'))+c3(ed*.9+rim*.7,np.array([1.,.55,.92],'f4'));em=c3(ed*.05,np.array([1.,.4,.9],'f4'))
    elif m=='steel':
        n_=noise(11,40)[y0:y1,x0:x1];br=np.clip(.55+.45*np.sin(v*7.5+n_*.35+X*.002),0,1);col=c3((.16+.85*br**2)*(.8+.12*n_),np.array([.86,.92,1.],'f4'))*(1-side[...,None])+c3(side*(.05+.05*br),np.array([.9,.5,.35],'f4'));em=c3(rim*far*1.2*(1-side),np.array([1.,.55,.25],'f4'))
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
    if q.get('tr')==.22: em=em*.6
    return col,em
def dust(q):   # what the word turns into: grains that go home to the star, or fall
    if 'D' in q: return q['D']
    r=np.random.default_rng(100+q['id']);a,_,sd=ink(q,min(q['b'],q['b']-.01),1);a=a*(sd<.5);ys,xs=np.where(a>.5);N=min(520,int(q['w']*.75)) if len(ys) else 0;i=r.integers(0,max(1,len(ys)),N);P=np.stack([xs[i],ys[i]],1).astype(float) if N else np.zeros((0,2));fr=(P[:,0]-P[:,0].min())/max(1,np.ptp(P[:,0])) if N else np.zeros(0)
    q['D']=(P,q['b']-.02+.10*fr+r.uniform(0,.26,N),r.uniform(.65,1.25,N),r.normal(0,1,(N,2)),r.pareto(2.6,N)*.5+.55,r.uniform(0,6.28,N));return q['D']
def grains(q,t,buf):
    if not(q.get('dust') or q.get('fall')) or not q['b']-.05<t<q['b']+1.6: return
    P,t0,lf,rv,s,ph=dust(q)
    for sub in range(3):
        tt=t+(sub/3-.33)*.5/FPS;u=(tt-t0)/lf;on=(u>0)&(u<1)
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
JOB=dict(weight=(824,866),chain=(390,419),down=(1084,1128),rise=(966,1016),hall=(1170,1224),title=(1440,1521),y26=(25,47),y26b=(582,632),y27=(1116,1168),lock=(1366,1414));TINT=dict(weight=(1.,.8,.5),chain=(1.,.2,.35),down=(1.,.9,.8),rise=(1.,.45,.1),hall=(1.,.8,.4),title=(.6,.7,1.));BEHIND=dict(y27=.55,y26b=.075)
def him(lin,f):   # the man in the golden hall: whatever is not gold, in the middle
    im=np.clip(lin,0,1)**(1/2.2);b=float(np.interp(f,(1173,1189,1204),(430,260,120)));k=((im[...,0]-im[...,2]<.30)&(np.abs(XX-960)<b)).astype('u1');e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));k=cv2.morphologyEx(cv2.morphologyEx(k,cv2.MORPH_OPEN,e(5)),cv2.MORPH_CLOSE,e(int(max(9,b*.09))|1));n,l,st,ce=cv2.connectedComponentsWithStats(k);m=np.zeros_like(k)
    for i in range(1,n):
        if st[i,4]>900 and abs(ce[i][0]-960)<b*.75: m[l==i]=1
    return cv2.GaussianBlur(m.astype('f4'),(0,0),1.3)
def big(lin,E_,t,D,IR):
    f=round(t*FPS)
    for j,(a,b) in JOB.items():
        p=f'{IR}/{j}/{f:05d}.png'
        if not a<=f<=b or not os.path.exists(p): continue
        r=cv2.imread(p,-1).astype('f4')/255;A=r[...,3]
        if A.max()<.004: continue
        c=(r[...,2::-1])**2.2;c=c**.80*1.45 if j=='title' else c;sk=shake(t) if j!='title' else np.array([0.,-92.]);Mx=np.float32([[1,0,sk[0]],[0,1,sk[1]]]);A=cv2.warpAffine(A,Mx,(w,h));c=cv2.warpAffine(c,Mx,(w,h));c=np.clip((c-.18)*1.28+.18,0,4) if j not in('rise','hall','y27') else c
        o=1.
        if j=='hall': o=1-him(lin,f)
        elif j in BEHIND and D is not None: o=1-np.clip((D-BEHIND[j])/(.07 if j=='y27' else .03),0,1)*(1 if j!='y26b' else 1-np.clip((f-599)/5,0,1))
        if j=='hall':   # the floor is a mirror
            ys=np.where(A.max(1)>.3)[0]
            if len(ys): yb=int(ys.max());n=min(yb,h-1-yb);m=np.zeros_like(A);m[yb+1:yb+1+n]=A[yb-n:yb][::-1];cc=np.zeros_like(c);cc[yb+1:yb+1+n]=c[yb-n:yb][::-1];m=cv2.GaussianBlur(m,(0,0),3)*np.clip(1-(YY-yb)/(.8*n+1),0,1)*.34*o;lin[:]=lin*(1-m[...,None])+cc*m[...,None]
        k=min(1,A.max());sh=cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,10],[0,1,22]]),(w,h)),(0,0),20)*.62*o;ol=cv2.GaussianBlur(cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),(0,0),1.1)*.88*o
        lin*=(1-sh)[...,None];lin[:]=lin*(1-ol[...,None])+np.array([.006,.002,.010],'f4')*ol[...,None]
        q=max([g*np.exp(-(t-b_)*9) for b_,g in HITS if 0<=t-b_<.4]+[0])*.55 if j!='title' else 0
        for ch,dx in enumerate((-q,0,q)):   # the print plates jump on a blow
            m=(A if abs(dx)<.6 else cv2.warpAffine(A,np.float32([[1,0,dx],[0,1,0]]),(w,h)))*o;x=c[...,ch] if abs(dx)<.6 else cv2.warpAffine(c[...,ch],np.float32([[1,0,dx],[0,1,0]]),(w,h));lin[...,ch]=lin[...,ch]*(1-m)+x*m
        E_+=np.maximum(c-(.75 if j not in('rise','y27') else .40),0)*(A*o)[...,None]*(.30 if j not in('rise','y27') else .50)
# (first frame, last, colour, how many, drift x y, towards us, brightness)
AIR=[(0,200,(.35,1.,.55),90,(8,-10),.10,.35),(201,224,(1.,.25,.55),160,(-60,-30),.7,.9),(225,320,(.35,1.,1.),200,(20,160),.8,1.),(321,416,(1.,.35,.50),220,(-30,-20),.7,.8),(635,694,(1.,.72,.30),170,(0,-10),1.6,.9),(695,778,(1.,.88,.40),190,(10,-16),.5,.7),(779,887,(1.,.80,.28),230,(6,-34),.35,1.1),(888,969,(1.,.42,.10),240,(16,-90),.25,1.1),(970,1006,(1.,.55,.15),420,(0,-160),1.6,1.6),(1007,1055,(1.,.45,.12),320,(-50,-120),.9,1.3),(1056,1067,(1.,.45,.12),320,(-50,-120),.9,1.3),(1118,1163,(1.,.50,.14),360,(-20,-150),1.0,1.4),(1164,1265,(1.,.90,.55),260,(4,-20),.30,.9),(1266,1366,(.60,1.,.50),200,(-8,-18),.30,.7),(1367,1391,(.45,1.,.55),160,(0,-10),.5,.8),(1392,1439,(1.,.74,.30),520,(0,0),2.4,1.7),(1444,1521,(.75,.85,1.),130,(6,10),.10,.35)]
def air(t,E_,lin):
    f=t*FPS
    for i,(a,b,c,n,dr,sp,g) in enumerate(AIR):
        if not a<=round(f)<=b: continue
        r=np.random.default_rng(900+i);P=r.uniform(-1,1,(n,2))*[2400,1500];z0=r.uniform(0,1,n);ph=r.uniform(0,6.28,(n,2));I0=r.pareto(2.2,n)*.35+.35;tt=(f-a)/FPS;B=[np.zeros((h,w,3),'f4') for _ in range(3)]
        for sub in range(3):
            q=tt+(sub/3-.33)*.5/FPS;z=.35+3.2*((z0-q*sp*.35)%1);xy=P+np.array(dr)*q*2.2+np.stack([np.sin(q*1.7+ph[:,0]),np.cos(q*1.3+ph[:,1])],1)*34;xy=(xy+[2400,1500])%[4800,3000]-[2400,1500];X=xy/z[:,None]+[960,540];fd=np.clip((3.55-z)/.5,0,1)*np.clip((z-.35)/.15,0,1);I=I0*fd*(.7+.3*np.sin(q*9+ph[:,0]))*g/3
            for l,(lo,hi,s_) in enumerate(((0,.75,60.),(.75,1.4,13.),(1.4,9,3.4))): on=(z>=lo)&(z<hi);on.any() and put(B[l],X[on],I[on]*s_,np.array(c,'f4'))
        G=cv2.GaussianBlur(B[2],(0,0),1.0)+cv2.GaussianBlur(B[1],(0,0),2.6)+cv2.resize(cv2.GaussianBlur(cv2.resize(B[0],(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),2.6),(w,h),interpolation=cv2.INTER_LINEAR);lin+=G;E_+=G*.5
def frame(img,t,D,IR):
    ws=[q for q in WORDS if live(q,t)];gr=[q for q in WORDS if (q.get('dust') or q.get('fall')) and q['b']-.05<t<q['b']+1.6];em_=False
    lin=(img.astype('f4')/255)**2.2;E_=np.zeros((h,w,3),'f4');S=star(t);rays=None;bars=1.
    big(lin,E_,t,D,IR);air(t,E_,lin)
    if t<40.7: k=104*(1-IO((t-40.29)/.33));bars=((YY>k)&(YY<h-k)).astype('f4')[...,None];lin*=bars;E_*=bars
    for q in ws:
        A,lit,side=ink(q,t,12 if q['kind'] in('drop','rain') and t<q['a']+.55 else 8 if t>q['b'] and q['kind'] in('give','fly','light','away') else 5);A=A.copy()
        if q['kind'] in('loom','loom2'): mv=max(1-E3((t-q['a'])/1.0),cl((t-q['b'])/.3));A*=np.clip((q['y']+12-YY)/(8+(190 if q['kind']=='loom' else 90)*mv),0,1)   # out of the mist
        mk=np.clip((D-q['z'])/.07,0,1) if q.get('z') and D is not None else None
        if mk is not None: A*=1-mk*q.get('mo',1.)
        ys,xs=np.where(A>.003)
        if not len(ys): continue
        pd=int(q['sz']*.2)+12;y0,y1,x0,x1=max(0,ys.min()-pd),min(h,ys.max()+pd),max(0,xs.min()-pd),min(w,xs.max()+pd);sl=(slice(y0,y1),slice(x0,x1));a=A[sl]
        col,em=shade(q,t,a,lit[sl],side[sl],S,y0,y1,x0,x1)
        sh=cv2.GaussianBlur(a,(0,0),max(5,q['sz']*.07));sh=np.clip(sh*1.5,0,1)*(.16 if q['mat']=='night' else .72 if q.get('burn') else .62)*(1-mk[sl] if mk is not None else 1)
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
    n=np.random.default_rng(int(t*FPS)).normal(0,1.6,(h,w,1)).astype('f4');ch=np.clip(np.abs(lin-(img/255.)**2.2).sum(2,keepdims=True)*12,0,1)
    return np.clip(np.clip(lin,0,1)**(1/2.2)*255+n*ch,0,255).astype('u1')
def main():
    F,O,MD,IR=sys.argv[1:5];a=int(sys.argv[5]) if len(sys.argv)>5 else 0;n=int(sys.argv[6]) if len(sys.argv)>6 else LAST;stp=int(sys.argv[7]) if len(sys.argv)>7 else 1;os.makedirs(O,exist_ok=True);cv2.setNumThreads(1)
    for f in range(a,min(LAST,a+n),stp):
        op=f'{O}/{f:05d}.jpg';src=f'{F}/{f:05d}.png'
        if os.path.exists(op) or not os.path.exists(src): continue
        img=cv2.imread(src);d=cv2.imread(f'{MD}/{f:05d}.png',0);r=frame(img[...,::-1],f/FPS,None if d is None else cv2.resize(d,(w,h),interpolation=cv2.INTER_LINEAR).astype('f4')/255,IR);cv2.imwrite(op,r[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__': main()
