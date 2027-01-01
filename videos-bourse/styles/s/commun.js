import * as T from 'three';import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {T,RoundedBoxGeometry as RB};
export const W=1080,H=1920,NUIT='#050B1A',VERT='#12D68A',BL='#F4F8FF';
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,ph=(t,a,d=.5)=>cl((t-a)/d);
export const ex=x=>{x=cl(x);return 1-Math.pow(1-x,4)},io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},inn=x=>{x=cl(x);return x*x*x},res=x=>{x=cl(x);return x===0||x===1?x:Math.pow(2,-9*x)*Math.sin((x*9-.75)*2.094)+1};
export const E=(t,a,d=.5)=>ex(ph(t,a,d)),IO=(t,a,d=.5)=>io(ph(t,a,d)),R=(t,a,d=.7)=>res(ph(t,a,d));
export const al=n=>{const s=Math.sin(n*127.1+31.7)*43758.5453;return s-Math.floor(s)};
// instants où chaque mot est dit (voix « conteur »)
export const M={d24:.39,oct:.70,an:1.19,pan:2.27,panM:2.60,vn:3.35,seize:4.32,mill:4.54,act:4.88,chg:5.25,main:5.67,b:6.18,moins:6.28,trois:6.84,ans:7.09,la:7.58,bo:7.69,perd:7.95,q89:8.10,de:9.21,cent:9.71,dol:9.95,reste:10.58,onze:10.95,fin:12.6};
// Dow Jones, clôtures réelles, 3 septembre 1929 -> 8 juillet 1932
const D=[[0,381.17],[55,260.64],[56,230.07],[71,198.69],[226,294.07],[469,157.51],[539,194.36],[637,121.7],[762,86.48],[797,116.79],[854,71.24],[917,88.78],[1039,41.22]];
export const DOW=Array.from({length:181},(_,i)=>{const d=i/180*1039;let k=0;while(k<D.length-2&&D[k+1][0]<d)k++;const u=(d-D[k][0])/(D[k+1][0]-D[k][0]),b=Math.sin(Math.PI*u);return mix(D[k][1],D[k+1][1],u)*(1+b*(.05*(al(i)-.5)+.035*(al(Math.floor(i/4)+50)-.5)))});
export const dow=u=>{const x=cl(u)*180,i=Math.min(179,Math.floor(x));return mix(DOW[i],DOW[i+1],x-i)};
// --- 2D
export const txt=(c,s,x,y,z,o={})=>{c.save();c.font=`${o.i?'italic ':''}${o.w||800} ${z}px "${o.f||'Inter Display'}"`;c.letterSpacing=(o.ls??-z*.025)+'px';c.textAlign=o.al||'center';c.textBaseline=o.b||'alphabetic';c.globalAlpha*=o.a??1;if(o.omb){c.shadowColor=o.omb;c.shadowBlur=o.fl||40}
 if(o.t){c.strokeStyle=o.t;c.lineWidth=o.l||3;c.lineJoin='round';c.strokeText(s,x,y)}if(o.c!==null){c.fillStyle=o.c||BL;c.fillText(s,x,y)}c.restore()};
export const lar=(c,s,z,o={})=>{c.save();c.font=`${o.i?'italic ':''}${o.w||800} ${z}px "${o.f||'Inter Display'}"`;c.letterSpacing=(o.ls??-z*.025)+'px';const w=c.measureText(s).width;c.restore();return w};
// texte révélé derrière un cache, k de 0 à 1
export const monte=(c,s,x,y,z,k,o={})=>{if(k<=0)return;const l=lar(c,s,z,o)+z*.2,a=o.al==='left'?x-z*.1:x-l/2;c.save();c.beginPath();c.rect(a,y-z*1.05,l,z*1.36);c.clip();txt(c,s,x,y+(1-ex(k))*z*1.3,z,o);c.restore()};
export const rr=(c,x,y,w,h,r,f,s,l=2)=>{c.beginPath();c.roundRect(x,y,w,h,r);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=l;c.stroke()}};
export const en=(c,x,y,s,r,f)=>{c.save();c.translate(x,y);if(r)c.rotate(r);Array.isArray(s)?c.scale(...s):c.scale(s,s);f();c.restore()};
export const deg=(c,x0,y0,x1,y1,...S)=>{const g=c.createLinearGradient(x0,y0,x1,y1);S.forEach(s=>g.addColorStop(...s));return g};
export const rad=(c,x,y,r,...S)=>{const g=c.createRadialGradient(x,y,0,x,y,r);S.forEach(s=>g.addColorStop(...s));return g};
export const nb=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,'\u202f');
const mk=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h});export {mk};
// halo lumineux autour des zones claires
const b1=mk(270,480),B1=b1.getContext('2d'),b2=mk(270,480),B2=b2.getContext('2d');
export const bloom=(c,src,f=.6,ray=9,seuil=2.2)=>{B1.globalCompositeOperation='copy';B1.filter=`contrast(${seuil}) brightness(.75)`;B1.drawImage(src,0,0,270,480);B2.globalCompositeOperation='copy';B2.filter=`blur(${ray}px)`;B2.drawImage(b1,0,0);c.save();c.globalCompositeOperation='screen';c.globalAlpha=f;c.imageSmoothingQuality='high';c.drawImage(b2,0,0,W,H);c.restore()};
export const vign=(c,f=.6)=>{c.fillStyle=rad(c,540,900,1250,[0,'rgba(0,0,0,0)'],[.55,'rgba(0,0,0,0)'],[1,`rgba(0,0,0,${f})`]);c.fillRect(0,0,W,H)};
// grain de pellicule
const gr=mk(540,960);{const g=gr.getContext('2d'),I=g.createImageData(540,960);for(let i=0;i<I.data.length;i+=4){const v=al(i*.37)*255;I.data[i]=I.data[i+1]=I.data[i+2]=v;I.data[i+3]=255}g.putImageData(I,0,0)}
export const grain=(c,t,a=.08)=>{const k=Math.floor(t*24);c.save();c.globalCompositeOperation='overlay';c.globalAlpha=a;const x=-al(k)*400,y=-al(k+9)*400;c.drawImage(gr,x,y,1620,2880);c.restore()};
// --- 3D
let GL;export const gl=()=>{if(!GL){GL=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});GL.setSize(W,H,false);GL.shadowMap.enabled=true;GL.shadowMap.type=T.PCFShadowMap;GL.toneMapping=T.NeutralToneMapping}return GL};
let ENV;export const env=()=>ENV||(ENV=new T.PMREMGenerator(gl()).fromScene(new RoomEnvironment(),.04).texture);
export const monde=(o={})=>{const S=new T.Scene();if(o.fond)S.background=new T.Color(o.fond);if(o.brume)S.fog=new T.Fog(o.brume[0],o.brume[1],o.brume[2]);S.environment=env();S.environmentIntensity=o.env??.5;const cam=o.ortho?new T.OrthographicCamera(-o.ortho*W/H,o.ortho*W/H,o.ortho,-o.ortho,-60,200):new T.PerspectiveCamera(o.fov||35,W/H,.1,300);
 if(o.soleil){const l=new T.DirectionalLight(o.soleil[0],o.soleil[1]);l.position.set(...o.soleil[2]);l.castShadow=true;l.shadow.mapSize.set(2048,2048);const q=o.ombre||12;Object.assign(l.shadow.camera,{left:-q,right:q,top:q,bottom:-q,near:.1,far:120});l.shadow.bias=-.0006;l.shadow.normalBias=.03;l.shadow.radius=3;S.add(l,l.target);S.userData.sol=l}
 return{S,cam,rend:(c,x=1)=>{const g=gl();g.toneMappingExposure=o.expo||1;g.setClearAlpha(o.fond?1:0);g.render(S,cam);c.drawImage(g.domElement,0,0);if(o.bloom)bloom(c,g.domElement,o.bloom*x,o.ray||9,o.seuil||2.2)}}};
export const mat=(col,o={})=>new T.MeshStandardMaterial({color:col,roughness:.6,metalness:0,...o});
export const boite=(w,h,d,m,r=.05)=>{const b=new T.Mesh(r?new RoundedBoxGeometry(w,h,d,3,Math.min(r,w/2.01,h/2.01,d/2.01)):new T.BoxGeometry(w,h,d),m);b.castShadow=b.receiveShadow=true;return b};
export const proj=(cam,v)=>{cam.updateMatrixWorld();const p=v.clone().project(cam);return[(p.x+1)*W/2,(1-p.y)*H/2,p.z]};
const Q=new T.Object3D();export const pose=(I,i,x,y,z,s=1,rx=0,ry=0,rz=0)=>{Q.position.set(x,y,z);Q.rotation.set(rx,ry,rz);Array.isArray(s)?Q.scale.set(...s):Q.scale.setScalar(s);Q.updateMatrix();I.setMatrixAt(i,Q.matrix);I.instanceMatrix.needsUpdate=true};
export const inst=(g,m,n)=>{const I=new T.InstancedMesh(g,m,n);I.castShadow=I.receiveShadow=true;I.frustumCulled=false;return I};
export const tex=(w,h,f)=>{const k=mk(w,h);f(k.getContext('2d'),w,h);const x=new T.CanvasTexture(k);x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;return x};
export const img=u=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=u});
