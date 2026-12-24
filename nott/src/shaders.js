// G-buffer pass: every object writes albedo+light and normal+depth+id. The look is made later.
export const gVert = `
out vec3 vN; out vec3 vW; out vec3 vV; out vec2 vUv; out vec3 vWN;
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vWN=normalize(mat3(modelMatrix)*normal);
 vN=normalize(normalMatrix*normal); vec4 v=viewMatrix*w; vV=v.xyz; gl_Position=projectionMatrix*v; }`;
export const gFrag = `
precision highp float;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
in vec3 vN; in vec3 vW; in vec3 vV; in vec2 vUv; in vec3 vWN;
uniform vec3 uCol; uniform float uKind,uId,uEm,uGlyph; uniform sampler2D uTex; uniform vec3 uL;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
void main(){
 vec3 n=normalize(vN), wn=normalize(vWN); if(!gl_FrontFacing){ n=-n; wn=-wn; }
 vec3 c=uCol; float em=uEm, id=uId;
 if(uKind>.5&&uKind<1.5){                       // building facade
  vec2 p=abs(wn.x)>.5?vW.zy:vW.xy;
  if(abs(wn.y)<.5){
   vec2 cs=vec2(1.7,2.3), q=p/cs, i=floor(q), f=fract(q); float r=h(i+uId*3.1);
   if(uGlyph>.5){ vec2 g=vec2(fract(i.x/8.+f.x/8.),fract(i.y/8.+f.y/8.)); float t=texture(uTex,g).r; c=mix(c,vec3(.16,.08,.05),t*.9);
     if(f.x<.035) c*=.45; }
   else {
    float wi=step(.2,f.x)*step(f.x,.8)*step(.22,f.y)*step(f.y,.82);
    float bar=step(abs(f.x-.5),.03)+step(abs(f.y-.55),.025);
    if(wi>.5){ if(r>.58){ c=r>.86?vec3(.1,.95,.95):r>.72?vec3(1.,.82,.25):vec3(1.,.35,.55); em=1.; if(bar>.5){c*=.2;em=0.;} }
      else c*=.32; }
    else if(f.y<.14){ c*=1.35; } else if(f.y<.2) c*=.4;
    if(r>.5&&r<.6&&f.y>.02&&f.y<.42&&f.x>.1&&f.x<.9){ c=uCol*1.5; if(fract(f.x*9.)<.35) c*=.25; em=0.; }
   } } else c*=.6;
 } else if(uKind<2.5&&uKind>1.5){ vec4 t=texture(uTex,vUv); if(t.a<.5) discard; c=t.rgb; em=max(uEm,0.); }
 else if(uKind<3.5&&uKind>2.5){                 // lattice (Cairo Tower)
  float a=atan(vW.x,vW.z)*8./3.14159*1.5, y=vW.y*.55; float l=min(abs(fract(a+y)-.5),abs(fract(a-y)-.5));
  if(l>.3) { c*=.25; } else if(l<.05) c*=1.25; }
 else if(uKind>3.5){                            // street seen from above
  vec2 p=vW.xz; float lane=step(abs(p.x),7.); c=mix(vec3(.13,.1,.25),vec3(.07,.05,.13),lane);
  if(lane>.5&&abs(p.x)<.18&&fract(p.y/4.)<.5) {c=vec3(1.,.85,.2);} 
  vec2 k=vec2(floor(p.x/2.4),floor(p.y/5.)); float r=h(k+3.); vec2 f=vec2(fract(p.x/2.4),fract(p.y/5.));
  if(lane>.5&&r>.45&&length(p)>17.&&f.x>.2&&f.x<.8&&f.y>.15&&f.y<.8){ c=r>.8?vec3(1.,.75,.05):r>.6?vec3(.95,.95,1.):vec3(.9,.15,.3); if(f.y>.35&&f.y<.55)c*=.2; if(f.y>.74){c=vec3(1.,1.,.7);em=1.;} }
  float q=length(p); if(q<6.){ float an=atan(p.y,p.x)*11./6.2832+sin(q*3.1)*.22+sin(q*7.7)*.1; float w=(.10-.017*q)*(.6+h(vec2(floor(an+.5),2.)))/max(q*.35,.25); float cr=step(abs(fract(an+.5)-.5),w); float rg=step(abs(fract(q*.62+sin(an*2.)*.12)-.5),.035)*step(q,4.2)*step(.35,h(vec2(floor(an),floor(q*.62)+7.)));
   c=mix(c,vec3(.30,.16,.50),step(q,1.7+.35*sin(an*3.))); if(cr+rg>.5){ c=q<2.6?vec3(.1,.95,1.):vec3(.03,.0,.08); em=q<2.6?1.:0.; } } }
 float li=dot(wn,normalize(uL))*.5+.5;
 float rim=pow(1.-max(dot(n,normalize(-vV)),0.),3.);
 o0=vec4(c,clamp(li*.86+rim*.25,0.,1.)); o1=vec4(n.xy,-vV.z,id+clamp(em,0.,1.)*.5);
}`;
export const cVert=`out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
export const cFrag=`
precision highp float; in vec2 vUv; out vec4 O;
uniform sampler2D t0,t1; uniform vec2 R; uniform float uT,uA,uB,uG,uAb,uSpeed,uFlash,uSeed; uniform vec2 uFocus; uniform mat4 uInv; uniform vec3 uMoon; uniform float uMoonR,uDown;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n2(p); p=p*2.03+7.1; a*=.5; } return s; }
mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float lum(vec3 c){ return dot(c,vec3(.3,.59,.11)); }
bool sky(vec2 u){ return texture(t1,u).z<.001; }
float dot_(vec2 px,float cell,float ang,float amt){ vec2 g=rot(ang)*px/cell; vec2 f=fract(g)-.5; return smoothstep(.06,-.06,length(f)-amt*.72); }
float edge(vec2 u,float w,float colW){ // ink lines from depth / id / normal / colour breaks
 vec2 e=w/R; vec4 a=texture(t1,u); vec3 ca=texture(t0,u).rgb; float s=0.;
 for(int i=0;i<4;i++){ vec2 o=i==0?vec2(1,0):i==1?vec2(-1,0):i==2?vec2(0,1):vec2(0,-1);
  vec4 b=texture(t1,u+o*e); float da=a.z<.001?400.:a.z, db=b.z<.001?400.:b.z;
  s=max(s,step(.09,abs(da-db)/min(da,db))); s=max(s,step(.5,abs(floor(a.w)-floor(b.w)))*.9);
  s=max(s,smoothstep(.55,.85,length(a.xy-b.xy))*.85); s=max(s,smoothstep(.25,.5,length(ca-texture(t0,u+o*e*.8).rgb))*colW); }
 return clamp(s,0.,1.); }
vec3 dirOf(vec2 u){ vec4 p=uInv*vec4(u*2.-1.,1.,1.); return normalize(p.xyz/p.w); }

vec3 comicSky(vec2 u,vec2 px){ vec3 d=dirOf(u); float y=d.y;
 vec3 c=mix(vec3(1.,.22,.5),vec3(.30,.08,.62),smoothstep(-.12,.28,y)); c=mix(c,vec3(.07,.04,.28),smoothstep(.2,.75,y)); c=mix(c,vec3(1.,.5,.25),smoothstep(.02,-.2,y));
 float cl=fbm(vec2(atan(d.x,d.z)*3.,y*7.)+uSeed); float band=smoothstep(.5,.54,cl); c=mix(c,c*1.5+vec3(.12,.02,.1),band*.65);
 float am=clamp(.55-y*.8,.05,.62); c=mix(c,mix(c,vec3(.1,.85,1.),.55),dot_(px,15.,.5,am*.75)*.6);
 float md=acos(clamp(dot(d,normalize(uMoon)),-1.,1.)); if(uMoonR>0.){ float m=smoothstep(uMoonR,uMoonR-.004,md);
  vec3 mc=vec3(1.,.95,.72); float cr=fbm(d.xy*9.+3.); mc=mix(mc,vec3(1.,.72,.35),smoothstep(.5,.55,cr)*.7); mc=mix(mc,vec3(1.,.45,.5),dot_(px,12.,.8,smoothstep(.0,1.,md/uMoonR)*.5));
  c=mix(c,vec3(1.,.55,.75),smoothstep(uMoonR*1.7,uMoonR,md)*.55*step(.35,fract(md*40.))); c=mix(c,mc,m); }
 vec2 sg=floor(px/26.); float st=h(sg+9.); if(st>.965&&y>.12) c=mix(c,vec3(1.),smoothstep(3.,1.5,length(fract(px/26.)*26.-13.))); return c; }
vec3 shade0(vec2 u,vec2 px){ // printed comic
 vec2 u0=u; float t12=floor(uT*12.); u+=(vec2(n2(px*.02+t12),n2(px*.02+40.+t12))-.5)*2.2/R;
 vec4 g=texture(t1,u); float z=g.z<.001?300.:g.z; float ab=uAb*(1.+smoothstep(14.,90.,z)*2.2); vec2 o=vec2(ab,ab*.35)/R;
 vec3 base; float li;
 if(sky(u)) { base=comicSky(u,px); base.r=mix(base.r,comicSky(u+o,px).r,.6); O=vec4(0); 
   base=mix(base,vec3(.04,.01,.12),edge(u,2.4,0.)); return base; }
 vec4 a=texture(t0,u); vec4 r=texture(t0,u+o), b=texture(t0,u-o); vec3 c=vec3(r.r,a.g,b.b); li=a.a; float em=fract(g.w)*2.;
 vec3 sh=c*vec3(.42,.28,.78)+vec3(.05,.0,.13); vec3 mid=c*vec3(.95,.86,1.02);
 float lit=smoothstep(.54,.57,li); float half_=smoothstep(.30,.56,li);
 float fg=1.-smoothstep(12.,30.,z); float cell=mix(15.,9.,fg);
 float d=dot_(px,cell,.45,half_*.85); vec3 col=mix(sh,mid,max(lit,d));
 float hi=smoothstep(.83,.86,li); col=mix(col,min(c*1.25+.16,1.),hi);
 float hat=step(.62,fract(dot(px,vec2(.7,.72))/11.+n2(px*.05)*.35))*smoothstep(.33,.16,li); col=mix(col,vec3(.05,.01,.14),hat*.75*fg);
 if(em>.4){ col=c*1.18+.06; col=mix(col,vec3(1.),dot_(px,10.,.45,.35)*.4); }
 float haze=smoothstep(25.,170.,z); vec3 hz=uDown>.5?vec3(1.,.25,.55):vec3(.62,.13,.62); col=mix(col,hz,haze*.72); col=mix(col,vec3(.15,.8,1.),dot_(px,13.,.5,haze*.42)*.55);
 float e=edge(u,mix(1.5,3.1,fg),mix(.35,.9,fg)); col=mix(col,vec3(.035,.01,.10),e*mix(1.,.5,haze));
 return col; }
vec3 shade1(vec2 u,vec2 px){ // living papyrus
 float t8=floor(uT*8.); u+=(vec2(fbm(px*.012+t8),fbm(px*.012+9.+t8))-.5)*7./R;
 float fib=fbm(vec2(px.x*.006,px.y*.11))*.5+fbm(vec2(px.x*.12,px.y*.007))*.5; vec3 pap=mix(vec3(.93,.77,.46),vec3(.72,.50,.23),smoothstep(.3,.72,fib)); pap*=.9+.18*n2(px*.6);
 vec3 c; vec4 g=texture(t1,u);
 if(sky(u)){ vec3 d=dirOf(u); float m=acos(clamp(dot(d,normalize(uMoon)),-1.,1.)); c=pap; float q=uMoonR>0.?uMoonR*1.15:.34; float ry=fract(atan(u.y-.62,(u.x-.5)*R.x/R.y)*14./6.2832+.0); float rr=length(vec2((u.x-.5)*R.x/R.y,u.y-.62));
   if(rr<.15) c=mix(pap,vec3(.80,.16,.06),.9); else if(rr<.162) c=vec3(.12,.06,.04); else if(rr<.175) c=vec3(.95,.72,.18); else if(ry<.36&&rr<.8&&fract(rr*22.-uT*2.)<.62) c=mix(pap,vec3(.82,.30,.08),.62);
   float st=step(.93,h(floor(px/70.)+2.)); if(u.y>.86) c=mix(vec3(.07,.24,.42),vec3(.98,.8,.3),st*smoothstep(12.,9.,abs(fract(px.x/70.)*70.-35.)+abs(fract(px.y/70.)*70.-35.))); }
 else { vec4 a=texture(t0,u); float l=lum(a.rgb); vec3 k=a.rgb; float mx=max(k.r,max(k.g,k.b)),mn=min(k.r,min(k.g,k.b)); vec3 q;
   if(mx-mn<.18) q=l>.5?vec3(.97,.90,.70):vec3(.17,.09,.06); else if(k.g>k.r&&k.g>=k.b) q=vec3(.05,.55,.50); else if(k.b>k.r) q=vec3(.08,.30,.55); else if(k.g>.55*k.r) q=vec3(.93,.64,.10); else q=vec3(.74,.17,.07);
   float z=g.z; if(floor(g.w)>=20.) q=mix(vec3(.86,.62,.30),q,l>.12&&l<.2?1.:.25)*(l<.2?.35:1.); q*=mix(.72,1.,smoothstep(.38,.42,a.a)); 
   c=q*(pap*.5+.55); float wear=smoothstep(.60,.70,fbm(px*.03)); c=mix(c,pap,wear*.55); c=mix(c,pap*.92,smoothstep(20.,120.,z)*.75); }
 c=mix(c,vec3(.10,.045,.03),edge(u,3.6,.8)*.92); return c; }
vec3 shade2(vec2 u,vec2 px){ // brush ink, one colour allowed
 float t8=floor(uT*8.); u+=(vec2(fbm(px*.03+t8*3.),fbm(px*.03+9.+t8*3.))-.5)*11./R;
 float grain=n2(px*.9); vec3 pap=vec3(.965,.955,.93)-grain*.035; float k=0.; vec4 g=texture(t1,u); vec2 p=px-uFocus*R; float an=atan(p.y,p.x),ra=length(p)/R.y;
 float sp=n2(vec2(cos(an),sin(an))*34.+t8*5.); 
 if(sky(u)){ k=smoothstep(.66,.74,sp)*smoothstep(.12,.45,ra); }
 else { vec4 a=texture(t0,u); float l=a.a*.75+lum(a.rgb)*.4; float z=g.z; float far=smoothstep(16.,120.,z);
  float s1=step(.5,fract(dot(px,vec2(.62,.78))/9.+fbm(px*.02)*1.2)), s2=step(.55,fract(dot(px,vec2(-.7,.7))/9.+fbm(px*.02+5.)*1.2));
  k=max(k,step(l,.36)); k=max(k,s1*step(l,.58)); k=max(k,s2*step(l,.46)); k*=1.-far*.75; k=max(k,smoothstep(.70,.78,sp)*smoothstep(.2,.55,ra)*far); }
 k=max(k,edge(u,4.2,.8)*step(.22,fbm(px*.045+t8))); vec3 c=mix(pap,vec3(.045,.04,.05),k);
 float id=floor(g.w); if(id==9.) c=mix(vec3(.93,.05,.13),vec3(.25,0.,.04),k*.75);
 float sp2=smoothstep(.80,.82,n2(px*.018+t8*7.))*smoothstep(.62,.7,n2(px*.11+t8)); c=mix(c,vec3(.045,.04,.05),sp2); return c; }
vec3 shade3(vec2 u,vec2 px){ // 8-bit
 float P=10.; vec2 q=(floor(px/P)+.5)*P; u=q/R; vec4 g=texture(t1,u); vec2 bi=mod(floor(px/P),4.); 
 float b=mod(bi.x*2.+bi.y*3.+mod(bi.x+bi.y,2.)*8.,16.)/16.-.47; vec3 c;
 if(sky(u)){ float y=dirOf(u).y+b*.12; c=y>.42?vec3(.05,.03,.2):y>.18?vec3(.16,.08,.42):y>.0?vec3(.42,.12,.58):vec3(.95,.3,.5); if(h(floor(px/P)+3.)>.991)c=vec3(1.); }
 else { vec4 a=texture(t0,u); float em=fract(g.w)*2.; c=a.rgb*(em>.4?1.15:mix(.45,1.2,smoothstep(.25,.75,a.a))); float z=g.z; c=mix(c,vec3(.36,.1,.55),smoothstep(25.,150.,z)*.7); c=floor((c+b*.22)*4.+.5)/4.;
   vec2 e=vec2(P)/R; float id=floor(g.w); if(id<20.){ float d=0.; for(int i=0;i<4;i++){ vec2 o=i==0?vec2(1,0):i==1?vec2(-1,0):i==2?vec2(0,1):vec2(0,-1); vec4 n=texture(t1,u+o*e); float m=floor(n.w); if(n.z<.001||m>=20.)d=1.; } if(d>.5)c=vec3(0.02,0.,.08); } }
 vec2 f=fract(px/P); c*=.86+.14*step(.12,f.x)*step(.12,f.y); c*=.93+.07*sin(px.y*1.57); return c; }
vec3 look(float s,vec2 u,vec2 px){ return s<.5?shade0(u,px):s<1.5?shade1(u,px):s<2.5?shade2(u,px):shade3(u,px); }
void main(){
 vec2 u=vUv; float tk=floor(uT*24.); float s=uA;
 if(uG>.001){ float by=floor(u.y*(7.+floor(h(vec2(tk,1.))*22.))), bx=floor(u.x*(2.+floor(h(vec2(tk,2.))*5.))); float r=h(vec2(by+tk*.37,bx*1.7+tk)); 
  if(r<uG){ s=uB; u.x+=(h(vec2(by,tk))-.5)*.28*uG; } else if(r<uG*1.6) u.x+=(h(vec2(by,tk+5.))-.5)*.12; u.x=clamp(u.x,0.002,.998); }
 vec2 px=u*R; vec3 c=look(s,u,px);
 if(uSpeed>.01&&s<.5){ vec2 p=px-uFocus*R; float an=atan(p.y,p.x),ra=length(p)/R.y; float l=smoothstep(.80,.84,n2(vec2(cos(an),sin(an))*28.+floor(uT*12.)*4.))*smoothstep(.27,.62,ra); c=mix(c,vec3(1.,.97,.9),l*uSpeed); }
 c=mix(c,vec3(1.),uFlash); O=vec4(c,1.); }`;
