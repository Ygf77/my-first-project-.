import * as T from 'three';
const LV=`out vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const NO=`float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n2(p); p=p*2.03+7.1; a*=.5; } return s; }`;
// modes: 0 plain 1 flow-advected 2 cloth 3 tunnel 4 fog 5 glow disc 6 water sway
const LF=`precision highp float; in vec2 vUv; out vec4 O; uniform sampler2D map,flow; uniform float uMode,uT,uBlur,uA,uAsp,uAmp,uLod,uSeed,uSat; uniform vec3 uTint,uAdd; ${NO}
vec4 tx(vec2 u){ if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec4(0.); vec4 c=uLod>.05?textureLod(map,u,uLod):texture(map,u); c.rgb*=c.a; return c; }
vec4 sm(vec2 u){ if(uBlur<.0006) return tx(u); vec4 s=tx(u); float a=h(gl_FragCoord.xy)*6.28; for(int i=0;i<11;i++){ float r=sqrt((float(i)+.7)/11.); a+=2.399963; s+=tx(u+vec2(cos(a),sin(a)*uAsp)*r*uBlur); } return s/12.; }
void main(){ vec2 u=vUv; vec4 c;
 if(uMode>.5&&uMode<1.5){ vec2 f=(texture(flow,u).rg*2.-1.)*vec2(1.,uAsp); f.y=-f.y; float p=uT*.42, a=fract(p), b=fract(p+.5); float w=abs(a*2.-1.); c=mix(sm(u-f*(a-.5)*uAmp),sm(u-f*(b-.5)*uAmp),w); }
 else if(uMode>1.5&&uMode<2.5){ float k=smoothstep(.62,.18,u.y)*smoothstep(.12,.3,u.y); float hr=smoothstep(.90,1.,u.y); u.x+=k*uAmp*(sin(u.y*16.+uT*7.)*.6+sin(u.y*9.-uT*4.3)*.5); u.x+=hr*uAmp*.8*sin(u.x*30.+uT*9.); u.x+=uAmp*.25*sin(uT*1.7)*u.y; c=sm(u); }
 else if(uMode>2.5&&uMode<3.5){ vec2 q=(u-vec2(.483,.557))*vec2(1.,uAsp); float r=length(q); float g=smoothstep(.04,.16,r)*smoothstep(.62,.40,r); float a=uAmp*g*(1.-r*.9); float cs=cos(a),sn=sin(a); q=mat2(cs,-sn,sn,cs)*q; q*=1.-.012*g*sin(r*30.-uT*5.); c=sm(q/vec2(1.,uAsp)+vec2(.483,.557)); c.rgb+=c.a*vec3(1.,.93,.78)*(.8*exp(-r*r*420.)+.10*exp(-r*r*26.))*uSat; }
 else if(uMode>3.5&&uMode<4.5){ vec2 q=u*vec2(3.,1.6); float f=fbm(q+vec2(uT*.16+uSeed,uSeed*2.)+fbm(q*1.7-uT*.07)*.9); float m=smoothstep(.38,.80,f)*smoothstep(0.,.35,u.y)*smoothstep(1.,.45,u.y)*smoothstep(0.,.15,u.x)*smoothstep(1.,.85,u.x); c=vec4(vec3(1.),1.)*m; }
 else if(uMode>4.5&&uMode<5.5){ float r=length(u-.5)*2.; float d=smoothstep(.42,.40,r); float g=pow(max(0.,1.-r),2.4)*.75; c=vec4(vec3(1.),1.)*clamp(d+g,0.,1.); }
 else if(uMode>5.5){ float k=uAmp; u+=vec2(sin(u.y*7.+uT*2.1)*.6+sin(u.y*15.-uT*3.)*.3,sin(u.x*8.+uT*1.7)*.7)*k*smoothstep(0.,.25,u.y); c=sm(u); }
 else c=sm(u);
 float l=dot(c.rgb,vec3(.3,.59,.11)); if(uMode<2.5||uMode>5.5) c.rgb=mix(vec3(l),c.rgb,uSat); c.rgb=c.rgb*uTint+uAdd*c.a; O=c*uA; }`;
const blank=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1); blank.needsUpdate=true;
const tl=new T.TextureLoader(); export const TX={};
export async function load(names){ await Promise.all(names.map(async n=>{ const t=await tl.loadAsync('tex/'+n); t.generateMipmaps=true; t.minFilter=T.LinearMipmapLinearFilter; t.anisotropy=4; t.premultiplyAlpha=false; TX[n.split('.')[0]]=t; })); }
const G=new T.PlaneGeometry(1,1);
export function layer(sc,tex,o={}){ const t=TX[tex]||blank, asp=o.asp||(t.image&&t!==blank?t.image.width/t.image.height:1);
  const m=new T.Mesh(G,new T.ShaderMaterial({glslVersion:T.GLSL3,vertexShader:LV,fragmentShader:LF,transparent:true,depthTest:false,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:o.add?T.OneFactor:T.OneMinusSrcAlphaFactor,uniforms:{map:{value:t},flow:{value:o.flow?TX[o.flow]:blank},uMode:{value:o.mode||0},uT:{value:0},uBlur:{value:0},uA:{value:o.a??1},uAsp:{value:asp},uAmp:{value:o.amp||0},uLod:{value:0},uSeed:{value:o.seed||0},uSat:{value:o.sat??1},uTint:{value:new T.Vector3(...(o.tint||[1,1,1]))},uAdd:{value:new T.Vector3(...(o.addc||[0,0,0]))}}}));
  m.H=o.h||10; m.asp=asp; m.position.set(o.x||0,o.y||0,o.z||0); m.scale.set(m.H*asp*(o.flip?-1:1),m.H,1); m.rotation.z=o.rot||0; m.focusable=o.dof??1; m.U=m.material.uniforms; m.base={x:o.x||0,y:o.y||0,z:o.z||0,h:m.H}; m.renderOrder=o.order??sc.children.length; sc.add(m); return m; }
export function put(m,o){ const b=m.base; const h=o.h??b.h; m.position.set(o.x??b.x,o.y??b.y,o.z??b.z); const s=Math.sign(m.scale.x)||1; m.scale.set(h*m.asp*s,h,1); if(o.rot!==undefined)m.rotation.z=o.rot; if(o.ry!==undefined)m.rotation.y=o.ry; if(o.rx!==undefined)m.rotation.x=o.rx; if(o.a!==undefined)m.U.uA.value=o.a; if(o.amp!==undefined)m.U.uAmp.value=o.amp; }
export function dust(sc,n,seed,box,col,size){ const p=new Float32Array(n*3),r=new Float32Array(n); let s=seed; const rn=()=>{s=(s*16807)%2147483647;return s/2147483647;}; for(let i=0;i<n;i++){p[i*3]=(rn()-.5)*box[0];p[i*3+1]=(rn()-.5)*box[1];p[i*3+2]=rn()*box[2]+box[3];r[i]=rn();}
  const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(p,3)); g.setAttribute('r',new T.BufferAttribute(r,1)); const m=new T.Points(g,new T.ShaderMaterial({glslVersion:T.GLSL3,transparent:true,depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,uniforms:{uT:{value:0},uC:{value:new T.Vector3(...col)},uS:{value:size},uF:{value:10}},
  vertexShader:`in float r; out float vA; uniform float uT,uS,uF; void main(){ vec3 p=position; p.x+=sin(uT*.5+r*40.)*.5; p.y+=mod(uT*(.12+r*.35)+r*9.,3.)-1.5+sin(uT*.8+r*17.)*.15; vec4 v=modelViewMatrix*vec4(p,1.); float d=-v.z; float bl=abs(1./max(d,.3)-1./uF)*18.; gl_PointSize=min(150.,uS*(.3+r)*(1.+bl)*14./max(d,.5)); vA=(.35+.65*sin(uT*2.+r*50.)*sin(uT*2.+r*50.))/(1.+bl*bl*.7)*smoothstep(.4,1.5,d); gl_Position=projectionMatrix*v; }`,
  fragmentShader:`precision highp float; in float vA; out vec4 O; uniform vec3 uC; void main(){ float d=length(gl_PointCoord-.5)*2.; O=vec4(uC*vA*smoothstep(1.,.55,d),0.); }`})); m.frustumCulled=false; m.renderOrder=900; sc.add(m); sc.dust=m; return m; }
export const QV=`out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
export function pass(R,frag,un){ const s=new T.Scene(), m=new T.ShaderMaterial({glslVersion:T.GLSL3,vertexShader:QV,fragmentShader:'precision highp float; in vec2 vUv; out vec4 O;'+NO+frag,uniforms:un,depthTest:false,depthWrite:false}); s.add(new T.Mesh(new T.PlaneGeometry(2,2),m)); const c=new T.Camera(); return {u:un,m,go(t){R.setRenderTarget(t||null);R.render(s,c);}}; }
