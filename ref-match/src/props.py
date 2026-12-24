import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=np.random.default_rng(3);SS=2
def noise(h,w,s,sx=None): n=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),sigmaX=sx or s,sigmaY=s);return n/n.std()
def sv(n,rgb,a=None):
    rgb=np.clip(rgb,0,255).astype('u1');cv2.imwrite(f't2/{n}.png',rgb[...,::-1] if a is None else np.dstack([rgb[...,::-1],(np.clip(a,0,1)*255).astype('u1')]))
def rr(w,h,rad): im=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(im).rounded_rectangle((2,2,w*2-3,h*2-3),rad*2,fill=255);return np.asarray(im.resize((w,h),1),'f4')/255
F='/usr/share/fonts/truetype';import glob
serif=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Serif' in f and 'Bold' in f and 'Italic' not in f][0];print(serif)
W,H=700,980
def paper(c=(238,229,208)):
    n=noise(H,W,1.2)*3+noise(H,W,40)*5+noise(H,W,9)*2;y,x=np.mgrid[:H,:W];e=np.minimum.reduce([x,y,W-1-x,H-1-y]);n-=22*np.exp(-e/22.)
    return np.array(c,'f4')+n[...,None]
def heart(d,cx,cy,s,f):
    t=np.linspace(0,2*np.pi,90);d.polygon([(cx+s*16*np.sin(a)**3/17,cy-s*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/17) for a in t],fill=f)
# face: the couple on a double-ended court card
art=cv2.imread('art2/stairs.jpg')[...,::-1];h,w=art.shape[:2];crop=art[int(.07*h):int(.475*h),int(.09*w):int(.93*w)]
iw,ih=520,402;crop=cv2.resize(crop[:int(crop.shape[1]*ih/iw)],(iw,ih),interpolation=cv2.INTER_AREA)
c=paper();x0=(W-iw)//2;y0=H//2-ih
c[y0:y0+ih,x0:x0+iw]=crop*.93+c[y0:y0+ih,x0:x0+iw]*.07;c[H//2:H//2+ih,x0:x0+iw]=c[y0:y0+ih,x0:x0+iw][::-1,::-1]
im=Image.fromarray(np.clip(c,0,255).astype('u1'));d=ImageDraw.Draw(im);d.rectangle((x0-5,y0-5,x0+iw+4,H//2+ih+4),outline=(60,34,24),width=4);d.line((x0,H//2,x0+iw,H//2),fill=(60,34,24),width=4)
red=(158,28,34);f=ImageFont.truetype(serif,86);lay=Image.new('RGBA',(W,H));q=ImageDraw.Draw(lay);q.text((45,62),'Q',font=f,fill=red,anchor='mm');heart(q,45,134,28,red);lay=Image.alpha_composite(lay,lay.rotate(180));im.paste(lay,(0,0),lay)
A=rr(W,H,42);sv('card_face',np.asarray(im,'f4'),A)
# back: guilloche in deep red
b=paper((232,220,196));y,x=np.mgrid[:H,:W].astype('f4');u=(x-W/2)/46;v=(y-H/2)/46
p=np.sin(u*np.pi)*np.sin(v*np.pi);ln=np.exp(-(np.abs(np.sin((p*5+np.hypot(u,v)*.5)*np.pi))/.34)**2);ros=np.hypot(u,v);an=np.arctan2(v,u);ros2=np.exp(-(np.abs(np.sin((ros+.6*np.cos(an*12))*np.pi*1.2))/.3)**2);g=np.where(ros<4.4,ros2,ln)
ins=(x>46)&(x<W-46)&(y>46)&(y<H-46);col=np.array([112,16,26])*(1-g[...,None])+np.array([214,172,120])*g[...,None];b=np.where(ins[...,None],col+noise(H,W,2)[...,None]*4,b);fr=((x>38)&(x<W-38)&(y>38)&(y<H-38))&~ins;b[fr]=(90,14,22);sv('card_back',b,A)
# brass dial
N=1400;y,x=np.mgrid[:N,:N].astype('f4');cx=N/2;dx,dy=x-cx,y-cx;R=np.hypot(dx,dy)/(N/2);th=np.arctan2(dy,dx)
ani=.5+.5*np.cos(2*(th+.75));base=np.array([196,150,78])*(.55+.55*ani[...,None]);base+=(noise(N,N,.8)*5+noise(N,N,30)*9)[...,None]
iv=np.array([226,212,178])+(noise(N,N,25)*8+noise(N,N,2)*2.5)[...,None];iv-=np.clip(noise(N,N,55),0,3)[...,None]*np.array([12,18,26])
ring=(R>.50)&(R<.90);dial=np.where(ring[...,None],iv,base)
for r0,w0 in((.50,.010),(.90,.012),(.97,.02),(.30,.006)): k=np.exp(-((R-r0)/w0)**2);sh=np.sin(th-.8);dial=dial*(1-k[...,None]*.65)+k[...,None]*.65*(np.array([150,110,52])+sh[...,None]*80)
eng=np.sin(R*90+6*np.sin(th*12))*(R<.48)*np.clip((R-.05)*8,0,1);dial+=eng[...,None]*13
im=Image.fromarray(np.clip(dial,0,255).astype('u1')).convert('RGBA');f=ImageFont.truetype(serif,150)
for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
    l=Image.new('RGBA',(N,N));q=ImageDraw.Draw(l);tl=Image.new('RGBA',(520,220));ImageDraw.Draw(tl).text((260,110),t,font=f,fill=(34,22,16,240),anchor='mm');tl=tl.resize((int(520*.62),220),1);l.paste(tl,(N//2-tl.width//2,int(N*.15)-110));im=Image.alpha_composite(im,l.rotate(-30*i,resample=3))
q=ImageDraw.Draw(im)
for i in range(60):
    a=i*np.pi/30;r1,r2=(.915,.955);q.line([(cx+cx*r1*np.sin(a),cx-cx*r1*np.cos(a)),(cx+cx*r2*np.sin(a),cx-cx*r2*np.cos(a))],fill=(40,26,16,255),width=9 if i%5==0 else 4)
o=np.asarray(im,'f4')[...,:3]*(1-.30*np.clip((R-.6)/.4,0,1)**2)[...,None];sv('dial',o,np.clip((1-R)*N/2/1.5,0,1))
# hands
def hand(n,L,wd):
    im=Image.new('RGBA',(200*2,1400*2));q=ImageDraw.Draw(im);C=(200,1400);c=(26,18,16,255)
    q.polygon([(200-wd,1400),(200-wd*.5,1400-L*1.1),(200,1400-2*L),(200+wd*.5,1400-L*1.1),(200+wd,1400)],fill=c);q.ellipse((200-3.4*wd,1400-L*1.25-3.4*wd,200+3.4*wd,1400-L*1.25+3.4*wd),outline=c,width=int(wd));q.rectangle((200-wd,1400,200+wd,1400+180),fill=c);q.ellipse((160,1360,240,1440),fill=(150,110,50,255));im.resize((200,1400),1).save(f't2/{n}.png')
hand('hand_m',590,13);hand('hand_h',395,17)
# frame, wood, wall
fw,fh=900,1200;y,x=np.mgrid[:fh,:fw].astype('f4');e=np.minimum.reduce([x,y,fw-1-x,fh-1-y]);B=92;side=np.argmin(np.stack([y,x,fh-1-y,fw-1-x]),0);lit=np.choose(side,[1.25,1.0,.55,.7])
prof=.7+.45*np.sin(np.clip(e/B,0,1)*np.pi)+.35*np.exp(-((e-12)/5)**2)+.4*np.exp(-((e-B+10)/5)**2);grain=noise(fh,fw,1,24)*3
o=np.array([54,30,22])*(lit*prof)[...,None]+grain[...,None];sv('frame',o,(e<B)*1.)
W2,H2=2400,1600;n=noise(H2,W2,3,260)*.5+noise(H2,W2,1,90)*.35+noise(H2,W2,30,600)*.6;rg=np.sin((np.mgrid[:H2,:W2][0]/46+noise(H2,W2,40,500)*1.6));o=np.array([112,70,44])+(n*9+rg*7)[...,None]*np.array([1,.8,.6]);
for k in range(1,4): o[int(H2*k/4)-3:int(H2*k/4)+3]*=.35
sv('wood',o)
# parchment + smoke
P1=noise(900,1400,60)*.6+noise(900,1400,22)*.35+noise(900,1400,5)*.12;sv('parch',np.array([186,152,98])+P1[...,None]*np.array([26,25,22]))
# petals
for i in range(3):
    im=Image.new('RGBA',(240,240));q=ImageDraw.Draw(im);t=np.linspace(0,np.pi,60);a=[(120+(60+10*i)*np.sin(s)*(1+.25*np.cos(s)),25+190*s/np.pi) for s in t];bb=[(120-(48-6*i)*np.sin(s)*(1-.2*np.cos(s)),25+190*s/np.pi) for s in t[::-1]];q.polygon(a+bb,fill=(236,170+8*i,190,255));z=np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)),'f4');yy,xx=np.mgrid[:240,:240];sh=(.72+.4*yy/240+.10*np.cos((xx-120)/9))[...,None];sv(f'petal{i}',z[...,:3]*sh,z[...,3]/255)
s=[]
for n in('card_face','card_back','dial','frame','wood','parch','petal0','hand_m'):
    q=cv2.imread(f't2/{n}.png',-1);q=q if q.shape[2]==4 else np.dstack([q,np.full(q.shape[:2],255,'u1')]);al=q[...,3:]/255.;v=(q[...,:3]*al+np.array([90,90,90])*(1-al)).astype('u1');s.append(cv2.resize(v,(int(v.shape[1]*560/v.shape[0]),560),interpolation=cv2.INTER_AREA))
cv2.imwrite('t2/props.jpg',np.hstack(s))
