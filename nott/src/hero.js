import * as T from 'three';
import {gVert,gFrag} from './shaders.js';
const white=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1); white.needsUpdate=true;
export const L={value:new T.Vector3(-.6,.7,.6)}, glyph={uGlyph:{value:0},uTex:{value:white}};
export function mat(col,id,o={}){ return new T.ShaderMaterial({glslVersion:T.GLSL3,vertexShader:gVert,fragmentShader:gFrag,side:o.side??T.DoubleSide,
  uniforms:{uCol:{value:new T.Vector3(...new T.Color().setStyle(col,T.LinearSRGBColorSpace).toArray())},uKind:{value:o.kind||0},uId:{value:id},uEm:{value:o.em||0},uTex:o.glyph?glyph.uTex:{value:o.tex||white},uGlyph:o.glyph?glyph.uGlyph:{value:0},uL:L}}); }
export function canvasTex(w,h,fn){ const c=document.createElement('canvas'); c.width=w;c.height=h; const x=c.getContext('2d'); fn(x,w,h); const t=new T.CanvasTexture(c); t.anisotropy=4; t.ctx=x; t.minFilter=T.LinearFilter; t.generateMipmaps=false; return t; }
const lathe=(p,s=28,a=0,b=Math.PI*2)=>new T.LatheGeometry(new T.SplineCurve(p.map(q=>new T.Vector2(...q))).getPoints(22).map(v=>new T.Vector2(Math.max(v.x,0),v.y)),s,a,b);
function cap(r0,r1,len){ const pts=[...Array(7)].map((_,i)=>{const a=i/6*Math.PI/2;return new T.Vector2(r0*Math.sin(a),r0*Math.cos(a));}).concat([...Array(7)].map((_,i)=>{const a=i/6*Math.PI/2;return new T.Vector2(r1*Math.cos(a),-len-r1*Math.sin(a));})); return new T.LatheGeometry(pts.reverse(),18); }
const m=(g,mt,p,r,s)=>{const o=new T.Mesh(g,mt); if(p)o.position.set(...p); if(r)o.rotation.set(...r); if(s)o.scale.set(...s); return o;};
const J=(par,x,y,z)=>{const g=new T.Group(); g.position.set(x,y,z); par.add(g); return g;};
export function makeHero(){
  const LIME='#c4ff12',PINK='#ff1f7d',DARK='#181130',PANT='#2b1f6b',CY='#12d6ff',OR='#ff6a13',W='#ffffff',GOLD='#ffc21a';
  const M={lime:mat(LIME,1),pink:mat(PINK,2),dark:mat(DARK,3),pant:mat(PANT,4),cy:mat(CY,5),or:mat(OR,6),w:mat(W,7),gold:mat(GOLD,8),scarf:mat(PINK,9),glove:mat(CY,10),lime2:mat('#a4e000',11),pant2:mat(PANT,12)};
  const root=new T.Group(), body=J(root,0,0,0), hips=J(body,0,0,0), j={root,body,hips};
  hips.add(m(lathe([[0,-.13],[.13,-.12],[.19,-.02],[.2,.1]]),M.pant,[0,0,0],null,[1,1,.8]));
  const sp=j.spine=J(hips,0,.06,0);
  sp.add(m(lathe([[.17,-.06],[.225,-.03],[.215,.02],[.27,.12],[.285,.27],[.265,.42],[.18,.52],[.07,.56]]),M.lime,null,null,[1,1,.78]));
  sp.add(m(lathe([[.2,-.075],[.232,-.05],[.222,.0]]),M.pink,null,null,[1.01,1,.8]));
  sp.add(m(new T.BoxGeometry(.27,.13,.04,1,1,1),M.lime2,[0,.1,.2],[-.12,0,0])); // pocket
  const em=canvasTex(256,256,(x)=>{x.font='190px Glyph';x.textAlign='center';x.textBaseline='middle';x.fillStyle=DARK;x.fillText('𓂀',128,128);});
  for(const a of [0,Math.PI]) sp.add(m(new T.LatheGeometry([[.292,.17],[.294,.26],[.283,.42]].map(q=>new T.Vector2(...q)),12,a-.55,1.1),mat(W,1,{kind:2,tex:em}),null,null,[1,1,.79]));
  const nk=j.neck=J(sp,0,.53,0); nk.add(m(cap(.075,.085,.08),M.dark,[0,.06,0]));
  nk.add(m(new T.TorusGeometry(.135,.062,10,24),M.scarf,[0,.02,.015],[1.45,0,0],[1,1,1.1])); nk.add(m(new T.TorusGeometry(.12,.05,10,24),M.scarf,[0,.075,.02],[1.7,.15,0]));
  const hd=j.head=J(nk,0,.1,.01); const H=[0,.2,.03];
  hd.add(m(new T.SphereGeometry(.205,32,24),M.dark,H,null,[.95,1.1,1]));
  const face=canvasTex(512,512,()=>{}); j.face=face; let fk=''; 
  j.setFace=(o,q)=>{ const k=o.toFixed(2)+q; if(k===fk)return; fk=k; const x=face.ctx; x.clearRect(0,0,512,512);
    for(const s of [-1,1]){ x.save(); x.translate(256+s*98,270); x.scale(s,1); const e=(g,c)=>{ x.fillStyle=c; x.beginPath(); const u=88*o+g,d=52*o+g; x.moveTo(-78-g,34+g*.6); x.bezierCurveTo(-62-g,-u*.4,-4,-u,86+g*1.4,-u*.95-10); x.bezierCurveTo(96+g,-6,60,d,-10,d+6); x.bezierCurveTo(-48,d+4,-70-g,46+g,-78-g,34+g*.6); x.fill(); };
      x.lineCap='round'; x.strokeStyle=GOLD; x.lineWidth=17; x.beginPath(); x.moveTo(-6,60*o+14); x.quadraticCurveTo(-8,130,-34,152); x.stroke(); x.beginPath(); x.moveTo(20,58*o+12); x.bezierCurveTo(40,120,84,150,96,118); x.bezierCurveTo(98,100,76,98,78,114); x.stroke();
      e(15,GOLD); e(0,W); if(q==='x'){x.strokeStyle=DARK;x.lineWidth=16;x.beginPath();x.moveTo(-30,-30);x.lineTo(36,30);x.moveTo(36,-30);x.lineTo(-30,30);x.stroke();} x.restore(); } face.needsUpdate=true; };
  hd.add(m(new T.SphereGeometry(.209,40,30,Math.PI/2-1.08,2.16,.72,1.62),mat(W,7,{kind:2,tex:face,em:.0}),H,null,[.95,1.1,1]));
  hd.add(m(lathe([[0,-.36],[.07,-.34],[.17,-.27],[.262,-.12],[.285,.03],[.262,.14],[.215,.205]]),M.lime,[0,.215,.02],[Math.PI/2-.1,0,0],[1,1,1.12]));
  hd.add(m(new T.TorusGeometry(.218,.024,10,36),M.pink,[0,.235,.222],[-.1,0,0],[1,1.12,1]));
  hd.add(m(cap(.075,.02,.2),M.lime2,[0,.31,-.27],[.85,0,0]));
  for(const s of[-1,1]){ hd.add(m(new T.CylinderGeometry(.1,.1,.07,24),M.or,[s*.292,.21,.03],[0,0,Math.PI/2])); hd.add(m(new T.CylinderGeometry(.06,.06,.085,24),M.w,[s*.297,.21,.03],[0,0,Math.PI/2])); }
  hd.add(m(new T.TorusGeometry(.305,.024,10,30,Math.PI),M.or,[0,.215,.03],null,[1,1.09,1]));
  for(const s of[-1,1]){ const k=s<0?'L':'R';
    const a=j['arm'+k]=J(sp,s*.25,.44,0); a.add(m(cap(.108,.095,.25),M.lime)); const f=j['fore'+k]=J(a,0,-.27,0); f.add(m(cap(.1,.088,.2),M.lime)); f.add(m(cap(.082,.08,.03),M.pink,[0,-.225,0]));
    f.add(m(new T.TorusGeometry(.098,.016,8,24),M.dark,[0,-.06,0],[Math.PI/2,0,0]));
    const h=j['hand'+k]=J(f,0,-.31,0); h.add(m(new T.SphereGeometry(.074,18,14),M.glove,[0,-.05,0],null,[1,1.15,.62])); j['fing'+k]=[];
    for(let i=0;i<4;i++){ const g=J(h,(i-1.5)*.036,-.105,0); g.rotation.z=(i-1.5)*.17; g.add(m(cap(.0225,.021,.05),M.glove)); const g2=J(g,0,-.058,0); g2.add(m(cap(.021,.019,.045),M.glove)); j['fing'+k].push([g,g2]); }
    const th=J(h,-s*.062,-.03,.02); th.rotation.z=-s*.85; th.add(m(cap(.026,.022,.075),M.glove)); 
    const t=j['leg'+k]=J(hips,s*.105,-.05,0); t.add(m(cap(.122,.092,.36),M.pant)); const c=j['shin'+k]=J(t,0,-.4,0); c.add(m(cap(.096,.105,.27),M.pant2)); c.add(m(new T.BoxGeometry(.012,.26,.07),M.cy,[s*.1,-.14,0])); c.add(m(cap(.07,.06,.07),M.dark,[0,-.33,0]));
    const ft=j['foot'+k]=J(c,0,-.42,0); ft.add(m(new T.SphereGeometry(.1,20,14),M.w,[0,-.015,.015],null,[.88,.92,1.05])); ft.add(m(new T.SphereGeometry(.1,20,14),M.or,[0,-.045,.14],null,[.94,.68,1.25])); ft.add(m(new T.BoxGeometry(.165,.05,.36,1,1,1),M.w,[0,-.1,.075])); ft.add(m(new T.BoxGeometry(.172,.018,.366),M.cy,[0,-.119,.075])); ft.add(m(new T.TorusGeometry(.075,.018,8,20),M.pink,[0,.055,0],[Math.PI/2,0,0])); for(let i=0;i<3;i++)ft.add(m(new T.BoxGeometry(.09,.012,.02),M.w,[0,.02-i*.016,.115+i*.035],[.5,0,0])); }
  // scarf tails: ribbons solved in world space, trailing against the wind
  const N=26, tails=[0,1].map(()=>{const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(new Float32Array((N+1)*2*3),3)); g.setAttribute('uv',new T.BufferAttribute(new Float32Array((N+1)*2*2),2)); g.setAttribute('normal',new T.BufferAttribute(new Float32Array((N+1)*2*3),3)); const ix=[]; for(let i=0;i<N;i++)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2); g.setIndex(ix); const o=new T.Mesh(g,M.scarf); o.frustumCulled=false; return o;});
  const v=(...a)=>new T.Vector3(...a);
  j.tails=tails; j.updateScarf=(t,wind,len=1.7,amp=1)=>{ root.updateMatrixWorld(true); const b=nk.localToWorld(v(0,.04,-.12)); const d=wind.clone().normalize(); let s=v().crossVectors(d,Math.abs(d.y)>.85?v(1,0,0):v(0,1,0)).normalize(), u=v().crossVectors(s,d).normalize();
    tails.forEach((o,k)=>{ const p=o.geometry.attributes.position; for(let i=0;i<=N;i++){ const f=i/N, ph=f*8.5-t*13+k*1.9; const c=b.clone().addScaledVector(d,f*len*(k?.78:1)).addScaledVector(s,(Math.sin(ph)*.17*f+(k?.12:-.1)*f)*amp*len).addScaledVector(u,(Math.cos(ph*.8+k)*.14*f+(k?-.05:.09)*f)*amp*len); const tw=Math.sin(ph*.7+k*2)*.9; const w=v().addScaledVector(s,Math.cos(tw)).addScaledVector(u,Math.sin(tw)).multiplyScalar(.055+.085*Math.min(1,f*2.2)); p.setXYZ(i*2,c.x+w.x,c.y+w.y,c.z+w.z); p.setXYZ(i*2+1,c.x-w.x,c.y-w.y,c.z-w.z);} p.needsUpdate=true; o.geometry.computeVertexNormals(); }); };
  return j; }
// ---- poses: [x,y,z] euler per joint
const F=(l,r)=>({fL:l,fR:r});
export const P={
 crouch:{root:[.12,0,0],y:-.44,spine:[.62,0,0],neck:[-.25,0,0],head:[-.3,.12,0],armL:[-.75,0,-.22],foreL:[-.15,0,0],armR:[-.95,0,.35],foreR:[-1.25,0,-.4],legL:[-2.05,0,-.42],shinL:[2.35,0,0],footL:[-.42,0,0],legR:[-1.75,0,.45],shinR:[2.3,0,0],footR:[-.65,0,0],...F(.2,.7)},
 ready:{root:[.25,0,0],y:-.3,spine:[.55,.2,0],neck:[-.3,0,0],head:[-.35,-.15,0],armL:[.9,0,-.5],foreL:[-.6,0,0],armR:[.9,0,.5],foreR:[-.6,0,0],legL:[-1.5,0,-.25],shinL:[1.9,0,0],footL:[-.4,0,0],legR:[-1.1,0,.25],shinR:[1.7,0,0],footR:[-.5,0,0],...F(.5,.5)},
 leap:{root:[.35,0,.1],y:0,spine:[-.3,.1,0],neck:[-.1,0,0],head:[-.2,0,0],armL:[-.5,0,-2.15],foreL:[-.35,0,0],armR:[-.4,0,2.0],foreR:[-.4,0,0],legL:[-1.5,0,-.35],shinL:[1.75,0,0],footL:[.5,0,0],legR:[.45,0,.3],shinR:[.9,0,0],footR:[.7,0,0],...F(.05,.05)},
 dive:{root:[2.75,0,0],y:0,spine:[-.25,.15,0],neck:[-.2,0,0],head:[-.35,0,0],armL:[-.3,0,-1.75],foreL:[-.45,0,0],armR:[-.2,0,1.6],foreR:[-.5,0,0],legL:[.15,0,-.15],shinL:[.35,0,0],footL:[.8,0,0],legR:[-.95,0,.2],shinR:[1.65,0,0],footR:[.7,0,0],...F(.1,.1)},
 star:{root:[1.45,0,0],y:0,spine:[-.35,0,0],neck:[-.25,0,0],head:[-.45,0,.1],armL:[-.35,0,-1.9],foreL:[-.5,0,0],armR:[-.35,0,1.95],foreR:[-.55,0,0],legL:[.2,0,-.55],shinL:[.85,0,0],footL:[.6,0,0],legR:[-.35,0,.6],shinR:[1.1,0,0],footR:[.6,0,0],...F(.05,.05)},
 reach:{root:[1.75,0,.15],y:0,spine:[-.2,.35,0],neck:[-.3,0,0],head:[-.55,-.2,0],armL:[.5,0,-1.1],foreL:[-.9,0,0],armR:[-2.75,0,.05],foreR:[-.08,0,0],legL:[.35,0,-.2],shinL:[1.0,0,0],footL:[.7,0,0],legR:[-.7,0,.2],shinR:[1.5,0,0],footR:[.6,0,0],...F(.6,-.05)},
 tuck:{root:[0,0,0],y:0,spine:[.75,0,0],neck:[.2,0,0],head:[.1,0,0],armL:[-1.2,0,-.35],foreL:[-1.0,0,0],armR:[-1.2,0,.35],foreR:[-1.0,0,0],legL:[-2.1,0,-.1],shinL:[2.2,0,0],footL:[.3,0,0],legR:[-2.1,0,.1],shinR:[2.2,0,0],footR:[.3,0,0],...F(1,1)},
 pharaoh:{root:[0,0,0],y:0,spine:[0,-1.25,0],neck:[0,.65,0],head:[0,.6,0],armL:[0,0,-1.57],foreL:[0,0,-1.5],armR:[0,0,1.45],foreR:[0,0,-1.55],legL:[-.95,0,0],shinL:[1.25,0,0],footL:[.1,0,0],legR:[.45,0,0],shinR:[.55,0,0],footR:[.2,0,0],...F(-.05,-.05)},
 kick:{root:[-.45,.5,.3],y:0,spine:[.25,.3,0],neck:[0,0,0],head:[-.1,0,0],armL:[.7,0,-.9],foreL:[-1.2,0,0],armR:[-.9,0,.9],foreR:[-1.3,0,0],legL:[-1.65,0,-.1],shinL:[.12,0,0],footL:[.5,0,0],legR:[-.6,0,.15],shinR:[2.0,0,0],footR:[.4,0,0],...F(1.3,1.3)},
 land:{root:[.35,0,0],y:-.46,spine:[.62,.18,.12],neck:[-.3,0,0],head:[-.38,.1,-.1],armR:[-1.02,0,.12],foreR:[-.1,0,0],armL:[.95,0,-1.3],foreL:[-.25,0,0],legR:[-.55,0,.5],shinR:[2.15,0,0],footR:[.55,0,0],legL:[-1.95,0,-.6],shinL:[1.75,0,0],footL:[-.15,0,0],...F(.1,.35)},
 landUp:{root:[.1,0,0],y:-.42,spine:[.35,.1,.05],neck:[-.25,0,0],head:[-.3,.1,-.05],armR:[-.75,0,.2],foreR:[-.5,0,0],armL:[.6,0,-.9],foreL:[-.5,0,0],legR:[-.5,0,.45],shinR:[2.1,0,0],footR:[.5,0,0],legL:[-1.85,0,-.55],shinL:[1.8,0,0],footL:[-.05,0,0],...F(.6,.6)}};
const K=['root','spine','neck','head','armL','foreL','armR','foreR','legL','shinL','footL','legR','shinR','footR'];
export function pose(j,a,b,k,wob=0,t=0){ const A=P[a],B=P[b||a]; K.forEach((n,i)=>{ const w=wob*Math.sin(t*9+i*1.7)*(n==='root'?.3:1); j[n==='root'?'body':n].rotation.set(...[0,1,2].map(q=>A[n][q]+(B[n][q]-A[n][q])*k+(q!==1?w:0))); }); j.hips.position.y=(A.y+(B.y-A.y)*k);
  for(const s of['L','R']){ const c=A['f'+s]+(B['f'+s]-A['f'+s])*k; j['fing'+s].forEach(([g,h])=>{g.rotation.x=-c;h.rotation.x=-c*1.1;}); } }
