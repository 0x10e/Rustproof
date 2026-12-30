/* Üç boyutlu hareket çizici (WebGL2). Android'deki Uc.kt aynı veriyi ve aynı gölgelendiricileri kullanır.
   uc-veri.js: window.UCV = {govde, sekil, hareket} (deflate + base64). Hepsi küçük uçlu; eksenler X sola, Y yukarı, Z öne, santimetre.
   govde:   int32 [nokta, üçgen, kas, el noktası, kemik]; int16 konum×100; int16 gevşek el, düz el konumları; u16 el noktası no; u16 üçgen; u8 kemik×4; u8 ağırlık×4; int8 kas uzaklığı×20; int8 normal; int8 gevşek, düz el normali; u8 renk (sRGB) + ten rengine karışma oranı
   sekil:   int32 adet; her biri int32 [nokta, üçgen], int16 konum×50, u16 üçgen, int8 normal, 4'e tamamlanır
   hareket: int32 adet, adet+1 başlangıç (int16 cinsinden); her biri int16 [kare, tür, süre, sol el, sağ el, yön×10, eğim×10, ana kas, yan kas, zemin, uç, parça, ana üst bitler, yan üst bitler (buraya kadar sol yan); sağ yanın ana, yan, ana üst, yan üst bitleri], uç noktalar×50,
            27 kemik × 7 kanal (dönüş×32767, konum×50; ilk değer + farklar), parçalar [tür, malzeme, kare, a, b] + kanallar:
            tür 0 çubuk: iki uç, a ve b yarıçap×50; 1 şekil: dönüş, konum, a şekil no; 2 kutu: dönüş, konum, yarı ölçü×50, a kenar yuvarlağı×50 */
(()=>{
const KEMIK=27;
const VS_ORTAK=`#version 300 es
precision highp float;
uniform mat4 uVP,uGolge;uniform vec3 uGoz;uniform float uKalin;
out vec3 vP,vN;out vec4 vG;out vec4 vK,vC;
`;
const VS_GOVDE=VS_ORTAK+`
layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;layout(location=2) in vec4 aB;layout(location=3) in vec4 aW;layout(location=4) in vec4 aK;layout(location=5) in vec4 aC;
uniform vec4 uQ[${KEMIK}];uniform vec4 uD[${KEMIK}];
vec3 don(vec4 q,vec3 v){return v+2.*cross(q.yzw,cross(q.yzw,v)+q.x*v);}
vec3 kay(vec4 q,vec4 d){return 2.*(q.x*d.yzw-d.x*q.yzw+cross(q.yzw,d.yzw));}
void main(){
 ivec4 b=ivec4(aB);vec4 q0=uQ[b.x],q=q0*aW.x,d=uD[b.x]*aW.x;
 float s=dot(q0,uQ[b.y])<0.?-aW.y:aW.y;q+=uQ[b.y]*s;d+=uD[b.y]*s;
 s=dot(q0,uQ[b.z])<0.?-aW.z:aW.z;q+=uQ[b.z]*s;d+=uD[b.z]*s;
 s=dot(q0,uQ[b.w])<0.?-aW.w:aW.w;q+=uQ[b.w]*s;d+=uD[b.w]*s;
 float l=length(q);q/=l;d/=l;
 vP=don(q,aP*.01)+kay(q,d);
 float g=0.,k=0.;vec3 y=vec3(0.);
 for(int i=0;i<4;i++){int j=b[i];if(j==2||j==5||j==16)g+=aW[i];else if(j==6||j==7||j==17||j==18)k+=aW[i];y+=aW[i]*(don(uQ[j],aP*.01)+kay(uQ[j],uD[j]));}
 vP=mix(vP,y,.9*smoothstep(0.,.14,g*k));vN=don(q,aN);if(uKalin>0.)vP+=normalize(vN)*uKalin*distance(uGoz,vP);vK=aK;vC=aC;vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);
}`;
const VS_PARCA=VS_ORTAK+`
layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;
uniform vec4 uR;uniform vec3 uT;uniform vec4 uA,uB;uniform int uTur;
vec3 don(vec4 q,vec3 v){return v+2.*cross(q.yzw,cross(q.yzw,v)+q.x*v);}
void main(){
 if(uTur==0){vec3 y=uB.xyz-uA.xyz;float L=length(y);y=L>1e-3?y/L:vec3(0,1,0);vec3 x=normalize(cross(abs(y.y)<.9?vec3(0,1,0):vec3(1,0,0),y)),z=cross(x,y);
  vec3 n=x*aN.x+y*aN.y+z*aN.z;vP=mix(uA.xyz,uB.xyz,aP.y)+n*mix(uA.w,uB.w,aP.y);vN=n;}
 else if(uTur==2){vP=don(uR,aP*(uA.xyz-uA.w)+aN*uA.w)+uT;vN=don(uR,aN);}
 else{vP=don(uR,aP*.02)+uT;vN=don(uR,aN);}
 if(uKalin>0.)vP+=normalize(vN)*uKalin*distance(uGoz,vP);vK=vec4(-1,-1,-1,0);vC=vec4(0);vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);
}`;
const FS=`#version 300 es
precision highp float;precision highp sampler2DShadow;
in vec3 vP,vN;in vec4 vG;in vec4 vK,vC;
uniform vec3 uGoz,uIsik,uRenk,uRenkDon,uSol;uniform float uParlak,uKenar,uSaydam,uKoyu;uniform int uGovde,uCizim;uniform vec3 uAna,uCizgi;uniform sampler2DShadow uDerin;
out vec4 c;
float golge(vec3 n){vec3 p=vG.xyz/vG.w*.5+.5;if(any(greaterThan(abs(p-.5),vec3(.5))))return 1.;p.z-=.0016+.0035*(1.-max(dot(n,uIsik),0.));float s=0.;vec2 t=1.6/vec2(textureSize(uDerin,0));
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)s+=texture(uDerin,vec3(p.xy+vec2(i,j)*t,p.z));return s/9.;}
float cizgi(float x){float w=max(fwidth(x),.012);return smoothstep(-w,w,x);}
float iz(float x,float k){return 1.-smoothstep(k-.6,k+.6,abs(x)/max(fwidth(x),1e-4));}
/* 2B görünüm. uCizim 2: şişirilmiş gövdenin arka yüzü, dış çizgi olur. 1: düz boya, kas ve şort sınırına ince çizgi, ışığın gelmediği yüze tek ton. */
vec3 duz(vec3 n,vec3 v){
 if(uCizim==2)return uGovde==1?uCizgi*(1.-.7*smoothstep(.5,.9,vC.a)):uCizgi;   // saç tutamları tek tek çevrelenmesin
 vec3 r=uRenk;float l=0.;
 if(uGovde==1){
  float a=cizgi(vK.x),y=cizgi(vK.y);r=mix(mix(mix(mix(r,vC.rgb,smoothstep(.5,.9,vC.a)),uRenkDon,cizgi(vK.z)),uSol,y),uAna,a);
  l=max(iz(vK.z,1.)*(1.-max(a,y)*.6),max(iz(vK.x,.7),iz(vK.y,.7)*(1.-a))*.8);
  r*=1.-uKoyu*.8*smoothstep(.36,.5,-vK.w);
 }
 return mix(r*(1.-uKoyu*(1.-smoothstep(-.02,.02,dot(n,uIsik)-.08))),uCizgi,l);
}
void main(){
 vec3 n=normalize(vN),v=normalize(uGoz-vP);if(dot(n,v)<0.&&uGovde==0)n=-n;
 if(uCizim>0){if(uCizim==2&&gl_FrontFacing)discard;c=vec4(duz(n,v)*uSaydam,uSaydam);return;}
 vec3 r=uRenk;float p=uParlak,kas=0.;
 if(uGovde==1){
  r=mix(r,vC.rgb*vC.rgb,vC.a);float don=cizgi(vK.z);r=mix(r,uRenkDon,don);p=mix(p,.06,don);
  float bel=cizgi(vK.z)*(1.-cizgi(vK.z-.055));r=mix(r,uRenkDon*2.4+.012,bel*.55);
  float y=cizgi(vK.y);r=mix(r,mix(r,uSol,.62),y);
  float a=cizgi(vK.x);kas=a;r=mix(r,uRenkDon*0.+vec3(.62,.020,.018),a);
  float kenar=max(a*(1.-smoothstep(0.,.05,vK.x)),y*(1.-a)*(1.-smoothstep(0.,.05,vK.y)));r*=1.-.32*kenar;
 }
 float nl=dot(n,uIsik),g=uSaydam<1.?1.:golge(n),k=max(nl,0.)*g;
 vec3 sag=normalize(cross(uIsik,vec3(0,1,0)));float dolgu=max(dot(n,normalize(-sag+vec3(0,.2,0)+v*.6)),0.);
 float gok=.5+.5*n.y,f=pow(1.-max(dot(n,v),0.),3.);
 vec3 h=normalize(uIsik+v);float par=pow(max(dot(n,h),0.),mix(18.,70.,uParlak))*p*g;
 float cuk=uGovde==1?clamp(1.+vK.w*1.5,.45,1.25):1.;
 vec3 o=r*(k*1.3*mix(1.,cuk,.55)+(dolgu*.2+mix(vec3(.09,.085,.08),vec3(.27,.28,.30),gok))*cuk)+par*vec3(1.)*cuk+f*uKenar*(.35+.65*gok);
 if(uGovde==1)o+=r*vec3(.10,.035,.02)*(1.-abs(nl))*g*.5;
 o=o/(1.+max(max(o.r,o.g),o.b)*.12);
 c=vec4(pow(o,vec3(1./2.2))*uSaydam,uSaydam);
}`;
const FS_DERIN=`#version 300 es
precision mediump float;in vec3 vP;void main(){}`;
const VS_YER=`#version 300 es
precision highp float;layout(location=0) in vec2 aP;uniform mat4 uVP,uGolge;uniform vec4 uYer;out vec4 vG;out vec2 vU;out vec3 vP;
void main(){vP=vec3(uYer.x+aP.x*uYer.z,-.15,uYer.y+aP.y*uYer.w);vU=aP;vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);}`;
const FS_YER=`#version 300 es
precision highp float;precision highp sampler2DShadow;in vec4 vG;in vec2 vU;in vec3 vP;uniform sampler2DShadow uDerin;uniform float uGuc;uniform vec3 uZemin;uniform float uZeminA;out vec4 c;
void main(){vec3 p=vG.xyz/vG.w*.5+.5;p.z-=.002;vec2 t=1./vec2(textureSize(uDerin,0));float s=0.;
 for(int i=0;i<28;i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)*2.1;s+=texture(uDerin,vec3(p.xy+vec2(cos(a),sin(a))*r*t,p.z));}
 float g=1.-s/28.;float k=1.-smoothstep(.35,1.,length(vU));float z=k*uZeminA;float a=g*uGuc*k;float A=a+z*(1.-a);c=vec4(uZemin*z*(1.-a),A);}`;
// ---- matris ----
const carp=(a,b)=>{const o=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+j]*b[i*4+k];o[i*4+j]=s}return o};
const bak=(g,m)=>{const n=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)},c=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const z=n([g[0]-m[0],g[1]-m[1],g[2]-m[2]]),x=n(c(Math.abs(z[1])>.99?[0,0,1]:[0,1,0],z)),y=c(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-d(x,g),-d(y,g),-d(z,g),1])};
const pers=(f,o,n,u)=>{const t=1/Math.tan(f/2);return new Float32Array([t/o,0,0,0,0,t,0,0,0,0,(u+n)/(n-u),-1,0,0,2*u*n/(n-u),0])};
const dik=(w,h,n,u)=>new Float32Array([1/w,0,0,0,0,1/h,0,0,0,0,-2/(u-n),0,0,0,-(u+n)/(u-n),1]);
// ---- veri ----
const coz=async s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0));return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()};
let V=null;
function govdeOku(b){
 const [n,t,k,e]=new Int32Array(b,0,5);let o=20;const al=(T,m)=>{const s=new T(b.slice(o,o+m*T.BYTES_PER_ELEMENT));o+=m*T.BYTES_PER_ELEMENT;return s};
 return{n,t,k,e,P:al(Int16Array,n*3),Pg:al(Int16Array,e*3),Pd:al(Int16Array,e*3),el:al(Uint16Array,e),T:al(Uint16Array,t*3),B:al(Uint8Array,n*4),W:al(Uint8Array,n*4),K:al(Int8Array,n*k),N:al(Int8Array,n*3),Ng:al(Int8Array,e*3),Nd:al(Int8Array,e*3),C:al(Uint8Array,n*4)}}
function sekilOku(b){const I=new DataView(b),n=I.getInt32(0,true),o=[];let p=4;for(let i=0;i<n;i++){const v=I.getInt32(p,true),t=I.getInt32(p+4,true);p+=8;const P=new Int16Array(b.slice(p,p+v*6));p+=v*6;const T=new Uint16Array(b.slice(p,p+t*6));p+=t*6;const N=new Int8Array(b.slice(p,p+v*3));p+=v*3;p+=(4-p%4)%4;o.push({P,T,N})}return o}
function hareketOku(b,i){
 const I=new Int32Array(b,0,1)[0],of=new Int32Array(b,4,I+1),S=new Int16Array(b,4+(I+1)*4);let p=of[i];const H=[...S.subarray(p,p+18)];p+=18;
 const m={n:H[0],tur:H[1],sure:H[2],el:[H[3],H[4]],yon:H[5]/10,egim:H[6]/10,ana:[H[7]&65535|H[12]<<16,H[14]&65535|H[16]<<16],yan:[H[8]&65535|H[13]<<16,H[15]&65535|H[17]<<16],zemin:H[9],uc:[],parca:[]};
 for(let j=0;j<H[10];j++,p+=3)m.uc.push([S[p]/50,S[p+1]/50,S[p+2]/50]);
 const kanal=(k,n)=>{const o=new Float32Array(k*n);for(let c=0;c<k;c++){let v=0;for(let f=0;f<n;f++){v=(v+S[p++])<<16>>16;o[f*k+c]=v}}return o};
 m.kemik=[];for(let j=0;j<KEMIK;j++)m.kemik.push(kanal(7,m.n));
 for(let j=0;j<H[11];j++){const[t,mal,n,a,c]=S.subarray(p,p+5);p+=5;m.parca.push({t,mal,n,a,c,k:kanal(KANAL[t],n)})}
 return m}
const KANAL=[6,7,10];
const ara=(k,ad,n,t)=>{const f=n<2?0:Math.min(t*(n-1),n-1.0001),i=Math.floor(f),u=f-i,o=new Array(ad);for(let c=0;c<ad;c++){const a=k[i*ad+c];o[c]=n<2?a:a+(k[(i+1)*ad+c]-a)*u}return o};
const birim4=q=>{const l=Math.hypot(q[0],q[1],q[2],q[3])||1;return[q[0]/l,q[1]/l,q[2]/l,q[3]/l]};
const RENK={acik:{ten:[.60,.415,.31],don:[.012,.012,.014],yan:[.70,.20,.16],metal:[.16,.165,.175],lastik:[.028,.029,.032],doseme:[.075,.077,.083],kablo:[.05,.05,.055],duvar:[.55,.55,.55],iskelet:[.42,.43,.45],agirlik:[.055,.057,.063],kenar:.05,golge:.34,zemin:[0,0,0],zeminA:0},
 koyu:{ten:[.60,.415,.31],don:[.018,.018,.021],yan:[.70,.20,.16],metal:[.50,.51,.53],lastik:[.10,.103,.11],doseme:[.17,.175,.185],kablo:[.42,.42,.44],duvar:[.25,.25,.26],iskelet:[.33,.34,.36],agirlik:[.13,.133,.14],kenar:.16,golge:.8,zemin:[.105,.105,.112],zeminA:1}};
// 2B: [ten, şort, ana kas, yan kas, çizgi, malzemeler, yer gölgesi]; uygulamanın renkleri, sRGB
const RENK2={acik:{ten:[1,1,1],don:[.80,.80,.785],ana:[.878,.251,.227],yan:[.965,.725,.70],cizgi:[.07,.07,.07],ton:.12,mal:[[.16,.16,.16],[.90,.90,.885],[.90,.90,.885],[.16,.16,.16],[.75,.75,.74],[.96,.96,.95],[.80,.80,.785]],golge:.13},
 koyu:{ten:[.17,.17,.175],don:[.31,.31,.32],ana:[.878,.251,.227],yan:[.47,.18,.165],cizgi:[.93,.93,.92],ton:.36,mal:[[.86,.86,.85],[.21,.21,.22],[.21,.21,.22],[.86,.86,.85],[.40,.40,.40],[.13,.13,.135],[.31,.31,.32]],golge:.55}};
class Sahne{
 constructor(tuval,ayar={}){
  this.c=tuval;const g=this.g=tuval.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:!!ayar.sakla});if(!g)throw Error('webgl2 yok');
  this.no=-1;this.kur();tuval.addEventListener('webglcontextlost',e=>{e.preventDefault();this.kayip=1});tuval.addEventListener('webglcontextrestored',()=>{this.kayip=0;this.no=-1;this.kur()})}
 prog(v,f){const g=this.g,p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(h));g.attachShader(p,h)}g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
  const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const a=g.getActiveUniform(p,i).name.replace('[0]','');u[a]=g.getUniformLocation(p,a)}return{p,u}}
 tampon(t,v,k){const g=this.g,b=g.createBuffer();g.bindBuffer(t,b);g.bufferData(t,v,k||g.STATIC_DRAW);return b}
 kur(){
  const g=this.g,G=V.G,A=g.ARRAY_BUFFER;this.pg=this.prog(VS_GOVDE,FS);this.pp=this.prog(VS_PARCA,FS);this.dg=this.prog(VS_GOVDE,FS_DERIN);this.dp=this.prog(VS_PARCA,FS_DERIN);this.py=this.prog(VS_YER,FS_YER);
  const oz=(i,n,t,norm,b,ad=0,of=0)=>{g.bindBuffer(A,b);g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,t,norm,ad,of)};
  this.vg=g.createVertexArray();g.bindVertexArray(this.vg);this.bP=this.tampon(A,G.P.byteLength,g.DYNAMIC_DRAW);oz(0,3,g.SHORT,false,this.bP);this.bN=this.tampon(A,G.n*4,g.DYNAMIC_DRAW);oz(1,3,g.BYTE,true,this.bN,4);
  oz(2,4,g.UNSIGNED_BYTE,false,this.tampon(A,G.B));oz(3,4,g.UNSIGNED_BYTE,true,this.tampon(A,G.W));this.bK=this.tampon(A,G.n*4,g.DYNAMIC_DRAW);oz(4,4,g.BYTE,true,this.bK,4);oz(5,4,g.UNSIGNED_BYTE,true,this.tampon(A,G.C));this.tampon(g.ELEMENT_ARRAY_BUFFER,G.T);
  this.sekil=V.S.map(s=>{const v=g.createVertexArray();g.bindVertexArray(v);oz(0,3,g.SHORT,false,this.tampon(A,s.P));const n=new Int8Array(s.N.length/3*4);for(let i=0;i<s.N.length/3;i++)n.set(s.N.subarray(i*3,i*3+3),i*4);oz(1,3,g.BYTE,true,this.tampon(A,n),4);this.tampon(g.ELEMENT_ARRAY_BUFFER,s.T);return{v,n:s.T.length}});
  const P=[],T=[],k=20,h=6;for(const y of[0,1])for(let i=0;i<=h;i++)for(let j=0;j<k;j++){const a=(y?i/h:(i/h-1))*Math.PI/2,b=j/k*2*Math.PI;P.push(0,y,0,Math.cos(a)*Math.cos(b),Math.sin(a),Math.cos(a)*Math.sin(b))}
  for(let i=0;i<2*h+1;i++)for(let j=0;j<k;j++){const a=i*k+j,b=i*k+(j+1)%k;T.push(a,a+k,b,b,a+k,b+k)}
  this.vc=g.createVertexArray();g.bindVertexArray(this.vc);const b=this.tampon(A,new Float32Array(P));oz(0,3,g.FLOAT,false,b,24,0);oz(1,3,g.FLOAT,false,b,24,12);this.tampon(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(T));this.nc=T.length;
  // köşeleri yuvarlak kutu: köşe işareti ve normal; ölçüsü çizilirken verilir
  const KP=[],KT=[],kk=3,sut=4*(kk+1);for(let i=0;i<2*(kk+1);i++)for(let j=0;j<sut;j++){const q=j/(kk+1)|0,a=((i>kk?i-kk-1:i-kk)/kk)*Math.PI/2,b=(q+(j%(kk+1))/kk)*Math.PI/2;KP.push(q===0||q===3?1:-1,i>kk?1:-1,q<2?1:-1,Math.cos(a)*Math.cos(b),Math.sin(a),Math.cos(a)*Math.sin(b))}
  for(let i=0;i<2*kk+1;i++)for(let j=0;j<sut;j++){const a=i*sut+j,b=i*sut+(j+1)%sut;KT.push(a,a+sut,b,b,a+sut,b+sut)}for(const o of[0,(2*kk+1)*sut]){const c=[0,1,2,3].map(q=>o+q*(kk+1)),z=o?[0,2,1,0,3,2]:[0,1,2,0,2,3];for(const q of z)KT.push(c[q])}
  this.vk=g.createVertexArray();g.bindVertexArray(this.vk);const kb=this.tampon(A,new Float32Array(KP));oz(0,3,g.FLOAT,false,kb,24,0);oz(1,3,g.FLOAT,false,kb,24,12);this.tampon(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(KT));this.nk=KT.length;
  this.vy=g.createVertexArray();g.bindVertexArray(this.vy);oz(0,2,g.FLOAT,false,this.tampon(A,new Float32Array([-1,-1,1,-1,-1,1,1,1])));g.bindVertexArray(null);
  const B=this.GB=1024;this.td=g.createTexture();g.bindTexture(g.TEXTURE_2D,this.td);g.texStorage2D(g.TEXTURE_2D,1,g.DEPTH_COMPONENT24,B,B);for(const[a,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE],[g.TEXTURE_COMPARE_FUNC,g.LEQUAL]])g.texParameteri(g.TEXTURE_2D,a,v);
  this.fd=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,this.fd);g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,this.td,0);g.drawBuffers([g.NONE]);g.bindFramebuffer(g.FRAMEBUFFER,null)}
 sec(i){ // hareket seç: el biçimleri ve kas boyaları tampona yazılır
  if(this.no===i)return this.m;this.no=i;const m=this.m=hareketOku(V.H,i),G=V.G,g=this.g,P=G.P.slice(),N=new Int8Array(G.n*4),K=new Int8Array(G.n*4),tek=m.ana[0]!==m.ana[1]||m.yan[0]!==m.yan[1];
  for(let j=0;j<G.n;j++){N[j*4]=G.N[j*3];N[j*4+1]=G.N[j*3+1];N[j*4+2]=G.N[j*3+2];let a=-127,b=-127;for(let q=0;q<=tek;q++){const x=tek?(q?-.2:.2)*P[j*3]:127;for(let k=0;k<G.k-2;k++){const s=Math.min(G.K[j*G.k+k],x);if(m.ana[q]>>k&1&&s>a)a=s;if(m.yan[q]>>k&1&&s>b)b=s}}K[j*4]=a;K[j*4+1]=b;K[j*4+2]=G.K[j*G.k+G.k-2];K[j*4+3]=G.K[j*G.k+G.k-1]}
  for(let e=0;e<G.e;e++){const j=G.el[e],s=m.el[P[j*3]>0?0:1];if(!s)continue;const Q=s===1?G.Pg:G.Pd,M=s===1?G.Ng:G.Nd;for(let k=0;k<3;k++){P[j*3+k]=Q[e*3+k];N[j*4+k]=M[e*3+k]}}
  for(const[b,v]of[[this.bP,P],[this.bN,N],[this.bK,K]]){g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferSubData(g.ARRAY_BUFFER,0,v)}return m}
 /* t 0..1 hareketin yeri; yon, egim derece; koyu tema mı; cizim: 2B görünüm, cizgi: çizgi kalınlığı (piksel) */
 ciz(i,t,o={}){
  if(this.kayip)return;const g=this.g,m=this.sec(i),R=o.koyu?RENK.koyu:RENK.acik,W=this.c.width,H=this.c.height,yon=(o.yon??m.yon)*Math.PI/180,eg=(o.egim??m.egim)*Math.PI/180;
  // göz yönü: solver'da x ileri olduğundan yön 0 yandan bakış
  const e=[Math.cos(yon)*Math.cos(eg),Math.sin(eg),-Math.sin(yon)*Math.cos(eg)],F=.42,sg=[e[2],0,-e[0]],l=Math.hypot(sg[0],sg[2]);sg[0]/=l;sg[2]/=l;const yu=[e[1]*sg[2]-e[2]*sg[1],e[2]*sg[0]-e[0]*sg[2],e[0]*sg[1]-e[1]*sg[0]];
  const nk=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];const U=m.uc.map(p=>[nk(p,sg),nk(p,yu),nk(p,e)]),or=W/H,pay=o.pay??1.06,T=Math.tan(F/2)/pay;let cx=0,cy=0,D=(o.enaz??58)/T,cz=(Math.min(...U.map(u=>u[2]))+Math.max(...U.map(u=>u[2])))/2;
  for(let k=0;k<4;k++){let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const u of U){const d=k?D+cz-u[2]:1;x0=Math.min(x0,(u[0]-cx)/d);x1=Math.max(x1,(u[0]-cx)/d);y0=Math.min(y0,(u[1]-cy)/d);y1=Math.max(y1,(u[1]-cy)/d)}cx+=(x0+x1)/2*(k?D:1);cy+=(y0+y1)/2*(k?D:1);D=(o.enaz??58)/T;for(const u of U)D=Math.max(D,u[2]-cz+Math.abs(u[0]-cx)/(T*or),u[2]-cz+Math.abs(u[1]-cy)/T)}
  const iki=!!o.cizim,R2=o.koyu?RENK2.koyu:RENK2.acik,kal=iki?(o.cizgi??Math.max(1.4,H*.0042))*2*Math.tan(F/2)/H:0;
  const M=[0,1,2].map(k=>sg[k]*cx+yu[k]*cy+e[k]*cz),goz=[0,1,2].map(k=>M[k]+e[k]*D);
  const VP=carp(pers(F,or,Math.max(20,D-420),D+420),bak(goz,M));
  let is=[e[0]*.55+sg[0]*-.55,.92,e[2]*.55+sg[2]*-.55];const il=Math.hypot(...is);is=is.map(x=>x/il);
  let rr=0;for(const p of m.uc)rr=Math.max(rr,Math.hypot(p[0]-M[0],p[1]-M[1],p[2]-M[2]));rr+=8;const GVP=carp(dik(rr,rr,1,rr*2+300),bak([0,1,2].map(k=>M[k]+is[k]*(rr+20)),M));
  const Q=new Float32Array(KEMIK*4),Du=new Float32Array(KEMIK*4);for(let k=0;k<KEMIK;k++){const a=ara(m.kemik[k],7,m.n,t),q=birim4(a),[w,x,y,z]=q,tx=a[4]/50,ty=a[5]/50,tz=a[6]/50;Q.set(q,k*4);Du.set([-.5*(tx*x+ty*y+tz*z),.5*(tx*w+ty*z-tz*y),.5*(ty*w+tz*x-tx*z),.5*(tz*w+tx*y-ty*x)],k*4)}
  const pr=m.parca.map(p=>({p,a:ara(p.k,KANAL[p.t],p.n,t)}));
  const govde=(P)=>{g.useProgram(P.p);g.uniform4fv(P.u.uQ,Q);g.uniform4fv(P.u.uD,Du);g.bindVertexArray(this.vg);g.drawElements(g.TRIANGLES,V.G.t*3,g.UNSIGNED_SHORT,0)};
  const parca=(P,{p,a})=>{g.uniform1i(P.u.uTur,p.t);if(p.t){g.uniform4fv(P.u.uR,birim4(a));g.uniform3f(P.u.uT,a[4]/50,a[5]/50,a[6]/50);const s=p.t>1?{v:this.vk,n:this.nk}:this.sekil[p.a];if(p.t>1)g.uniform4f(P.u.uA,a[7]/50,a[8]/50,a[9]/50,p.a/50);g.bindVertexArray(s.v);g.drawElements(g.TRIANGLES,s.n,g.UNSIGNED_SHORT,0)}else{g.uniform4f(P.u.uA,a[0]/50,a[1]/50,a[2]/50,p.a/50);g.uniform4f(P.u.uB,a[3]/50,a[4]/50,a[5]/50,p.c/50);g.bindVertexArray(this.vc);g.drawElements(g.TRIANGLES,this.nc,g.UNSIGNED_SHORT,0)}};
  g.enable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);
  g.bindFramebuffer(g.FRAMEBUFFER,this.fd);g.viewport(0,0,this.GB,this.GB);g.clear(g.DEPTH_BUFFER_BIT);g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(1.5,2);
  g.useProgram(this.dg.p);g.uniformMatrix4fv(this.dg.u.uVP,false,GVP);govde(this.dg);g.useProgram(this.dp.p);g.uniformMatrix4fv(this.dp.u.uVP,false,GVP);for(const q of pr)if(q.p.mal!==4)parca(this.dp,q);g.disable(g.POLYGON_OFFSET_FILL);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,this.td);
  const ortak=P=>{g.useProgram(P.p);const u=P.u;g.uniformMatrix4fv(u.uVP,false,VP);g.uniformMatrix4fv(u.uGolge,false,GVP);g.uniform3fv(u.uGoz,goz);g.uniform3fv(u.uIsik,is);g.uniform1f(u.uKenar,R.kenar);g.uniform1f(u.uSaydam,1);g.uniform1i(u.uDerin,0);g.uniform1f(u.uKalin,0);g.uniform1i(u.uCizim,iki?1:0);if(iki){g.uniform3fv(u.uCizgi,R2.cizgi);g.uniform1f(u.uKoyu,R2.ton)}};
  if(m.zemin){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.depthMask(false);g.useProgram(this.py.p);const u=this.py.u;g.uniformMatrix4fv(u.uVP,false,VP);g.uniformMatrix4fv(u.uGolge,false,GVP);let a0=1e9,a1=-1e9,b0=1e9,b1=-1e9;for(const p of m.uc){a0=Math.min(a0,p[0]);a1=Math.max(a1,p[0]);b0=Math.min(b0,p[2]);b1=Math.max(b1,p[2])}
   g.uniform4f(u.uYer,(a0+a1)/2,(b0+b1)/2,(a1-a0)*.72+26,(b1-b0)*.72+26);g.uniform1f(u.uGuc,iki?R2.golge:R.golge);g.uniform3fv(u.uZemin,R.zemin);g.uniform1f(u.uZeminA,iki?0:R.zeminA);g.uniform1i(u.uDerin,0);g.bindVertexArray(this.vy);g.drawArrays(g.TRIANGLE_STRIP,0,4);g.depthMask(true);g.disable(g.BLEND)}
  ortak(this.pg);const RG=iki?R2:R;g.uniform3fv(this.pg.u.uRenk,RG.ten);g.uniform3fv(this.pg.u.uRenkDon,RG.don);g.uniform3fv(this.pg.u.uSol,RG.yan);if(iki)g.uniform3fv(this.pg.u.uAna,R2.ana);g.uniform1f(this.pg.u.uParlak,.13);g.uniform1i(this.pg.u.uGovde,1);govde(this.pg);const hat=(u,f)=>{g.uniform1i(u.uCizim,2);g.uniform1f(u.uKalin,kal);f();g.uniform1f(u.uKalin,0);g.uniform1i(u.uCizim,1)};if(iki)hat(this.pg.u,()=>govde(this.pg));
  ortak(this.pp);const u=this.pp.u;g.uniform1i(u.uGovde,0);const MA=[[R.metal,.55],[R.lastik,.10],[R.doseme,.07],[R.kablo,.1],[R.duvar,0],[R.iskelet,.22],[R.agirlik,.3]];
  for(const q of pr)if(q.p.mal!==4){g.uniform3fv(u.uRenk,iki?R2.mal[q.p.mal]:MA[q.p.mal][0]);g.uniform1f(u.uParlak,MA[q.p.mal][1]);parca(this.pp,q)}
  if(iki)hat(u,()=>{for(const q of pr)if(q.p.mal===1||q.p.mal===2||q.p.mal>4)parca(this.pp,q)});
  const du=pr.filter(q=>q.p.mal===4);if(du.length){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.enable(g.CULL_FACE);g.uniform3fv(u.uRenk,iki?R2.mal[4]:R.duvar);g.uniform1f(u.uParlak,0);g.uniform1f(u.uSaydam,.22);for(const q of du)parca(this.pp,q);g.disable(g.CULL_FACE);g.disable(g.BLEND)}
  g.bindVertexArray(null)}
}
window.UC={hazir:()=>V?Promise.resolve(V):(UC.s||(UC.s=(async()=>{const[a,b,c]=await Promise.all([coz(UCV.govde),coz(UCV.sekil),coz(UCV.hareket)]);V={G:govdeOku(a),S:sekilOku(b),H:c};return V})())),Sahne,bilgi:i=>hareketOku(V.H,i)};
})();
