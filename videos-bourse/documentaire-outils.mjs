// Boîte à outils du format « documentaire » : texte, 3D, personnages articulés, fiches de vocabulaire
import {createRequire} from 'module';import fs from 'fs';
const O=process.env.OUTILS||'/tmp/outils-video';export const {createCanvas,GlobalFonts}=createRequire(O+'/x.js')('@napi-rs/canvas');
for(const g of['Medium','SemiBold','Bold','ExtraBold']){const f='/usr/share/fonts/opentype/inter/InterDisplay-'+g+'.otf';if(!GlobalFonts.registerFromPath(f,'I'+g))throw new Error('police absente : '+f)}
export const W=1080,H=1920,FPS=30;
export const BL='#F5F8FC',GR='#93A6C4',VE='#2EE68F',N0='#04060C',N1='#0A1428',N2='#13234A',N3='#24407A',N4='#5B7FC4';
export let c=createCanvas(W,H).getContext('2d');export const dessiner=x=>{c=x};
// --- outils
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,ex=x=>{x=cl(x);return 1-Math.pow(1-x,4)},io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
export const res=x=>{x=cl(x);return x===0||x===1?x:Math.pow(2,-9*x)*Math.sin((x*9-.75)*2.094)+1}; // ressort
export const ph=(u,t,d=.5)=>cl((u-t)/d),alea=n=>{const s=Math.sin(n*127.1+31.7)*43758.5453;return s-Math.floor(s)};
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
export const teinte=(a,b,k)=>{const A=hx(a),B=hx(b);k=cl(k);return'#'+A.map((v,i)=>Math.round(v+(B[i]-v)*k).toString(16).padStart(2,'0')).join('')};
export const rgba=(h,a)=>{const[r,g,b]=hx(h);return`rgba(${r},${g},${b},${a})`};
export const nb=t=>String(t).replace(/ (?=[?!:;%€$»])/g,'\u00a0').replace(/« /g,'«\u00a0').replace(/(\d) (?=\d{3}(?!\d))/g,'$1\u00a0');
export const police=(z,g='Bold',e=0)=>{c.font=`${z}px I${g}`;c.letterSpacing=e+'px'};
export const larg=t=>c.measureText(nb(t)).width;
export const avec=(a,f)=>{if(a<=.003)return;c.save();c.globalAlpha*=cl(a);f();c.restore()};
export const en=(x,y,s,r,f)=>{c.save();c.translate(x,y);if(r)c.rotate(r);if(Array.isArray(s))c.scale(s[0],s[1]);else if(s!==1)c.scale(s,s);f();c.restore()};
export const txt=(t,x,y,z,o={})=>{police(z,o.g||'Bold',o.e??-z*.015);t=nb(t);if(o.max){const l=larg(t);if(l>o.max)police(z*o.max/l,o.g||'Bold',(o.e??-z*.015)*o.max/l)}c.textAlign=o.al||'center';c.textBaseline='alphabetic';c.fillStyle=o.c||BL;c.fillText(t,x,y)};
// texte qui monte mot à mot derrière un cache
export const monte=(t,x,y,z,u,o={})=>{police(z,o.g||'Bold',o.e??-z*.02);const M=nb(t).split(' ');let l=larg(t)+(M.length-1)*z*.07,k=o.max&&l>o.max?o.max/l:1;z*=k;police(z,o.g||'Bold',(o.e??-z*.02));l=larg(t)+(M.length-1)*z*.07;let X=o.al==='left'?x:x-l/2;const es=c.measureText(' ').width+z*.05;M.forEach((m,i)=>{const p=ex(ph(u,(i*(o.pas??.07)),.55)),w=c.measureText(m).width;if(p>0){c.save();c.beginPath();c.rect(X-12,y-z*1.02,w+24,z*1.32);c.clip();c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle=(o.vert&&m.includes(o.vert))?VE:o.c||BL;c.fillText(m,X,y+(1-p)*z*1.25);c.restore()}X+=w+es})};
export const rr=(x,y,w,h,r,f,s,l=2)=>{c.beginPath();const m=Math.min(Math.abs(w)/2,Math.abs(h)/2);c.roundRect(x,y,w,h,Array.isArray(r)?r.map(q=>Math.min(q,m)):Math.min(r,m));if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=l;c.stroke()}};
export const trait=(P,col,l,o={})=>{c.beginPath();P.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));if(o.ferme)c.closePath();if(o.f){c.fillStyle=o.f;c.fill()}if(col){c.strokeStyle=col;c.lineWidth=l;c.lineCap=o.cap||'round';c.lineJoin='round';c.setLineDash(o.dash||[]);c.stroke();c.setLineDash([])}};
export const halo=(x,y,r,col,a)=>{if(a<=.003)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rgba(col,a));g.addColorStop(.45,rgba(col,a*.32));g.addColorStop(1,rgba(col,0));c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)};
export const degr=(x0,y0,x1,y1,...S)=>{const g=c.createLinearGradient(x0,y0,x1,y1);S.forEach(([k,v])=>g.addColorStop(k,v));return g};
export const verre=(x,y,w,h,r=36,a=.92)=>{rr(x,y,w,h,r,degr(x,y,x,y+h,[0,rgba('#17294F',a)],[1,rgba('#0A1429',a)]),rgba(N4,.38),2);c.save();c.beginPath();c.roundRect(x,y,w,h,r);c.clip();c.fillStyle=degr(x,y,x+w,y,[0,'rgba(255,255,255,0)'],[.5,'rgba(255,255,255,.35)'],[1,'rgba(255,255,255,0)']);c.fillRect(x,y,w,2.5);c.restore()};
// morceau d'une ligne brisée, de 0 à k
export const debut=(P,k)=>{const n=(P.length-1)*cl(k),i=Math.floor(n),R=P.slice(0,i+1);if(i<P.length-1)R.push([mix(P[i][0],P[i+1][0],n-i),mix(P[i][1],P[i+1][1],n-i)]);return R};
// fond : bleu nuit, lueur, poussières
export const fond=(t,o={})=>{c.fillStyle=degr(0,0,0,H,[0,o.haut||'#050913'],[.5,o.mil||'#0A1530'],[1,'#03050A']);c.fillRect(0,0,W,H);halo(o.x??540,o.y??780,o.r??900,o.c||N3,o.a??.5);if(!o.net)for(let i=0;i<46;i++){const z=.35+alea(i)*1.1,x=(alea(i+90)*1300+t*9*z*(i%2?1:-1)+13000)%1300-110,y=(alea(i+40)*2000-t*16*z+20000)%2000-40;c.fillStyle=rgba(i%7?'#9DBBF2':VE,.10+.16*alea(i+7));c.beginPath();c.arc(x,y,1.2+z*1.9,0,7);c.fill()}};
// --- mini-moteur 3D : boîtes ombrées, brume, tri par distance
export class Trois{constructor(o){Object.assign(this,{x:0,y:3,z:-10,lacet:0,tang:0,f:1250,cx:540,cy:820,brume:60,fond:'#081226'},o);this.L=[]}
 p(X,Y,Z){X-=this.x;Y-=this.y;Z-=this.z;const a=Math.cos(this.lacet),b=Math.sin(this.lacet);[X,Z]=[X*a-Z*b,X*b+Z*a];const e=Math.cos(this.tang),g=Math.sin(this.tang);[Y,Z]=[Y*e-Z*g,Y*g+Z*e];return[X,Y,Z]}
 e(P){return[this.cx+P[0]*this.f/P[2],this.cy-P[1]*this.f/P[2]]}
 boite(x,y,z,w,h,d,col,o={}){const F=[[[0,0,0],[0,1,0],[1,1,0],[1,0,0],0,0,-1],[[1,0,1],[1,1,1],[0,1,1],[0,0,1],0,0,1],[[0,0,1],[0,1,1],[0,1,0],[0,0,0],-1,0,0],[[1,0,0],[1,1,0],[1,1,1],[1,0,1],1,0,0],[[0,1,0],[0,1,1],[1,1,1],[1,1,0],0,1,0],[[0,0,1],[0,0,0],[1,0,0],[1,0,1],0,-1,0]];
  const cx=x+w/2,cy=y+h/2,cz=z+d/2,dist=Math.hypot(cx-this.x,cy-this.y,cz-this.z);
  for(const q of F){const n=q.slice(4),mx=cx+n[0]*w/2,my=cy+n[1]*h/2,mz=cz+n[2]*d/2;if(n[0]*(this.x-mx)+n[1]*(this.y-my)+n[2]*(this.z-mz)<=0)continue;const P=q.slice(0,4).map(v=>this.p(x+v[0]*w,y+v[1]*h,z+v[2]*d));if(P.some(v=>v[2]<.25))continue;
   const l=n[1]>0?1.0:n[1]<0?.3:n[0]<0?.86:n[0]>0?.42:.64,E=P.map(v=>this.e(v));this.L.push({d:dist,s:Math.hypot(mx-this.x,my-this.y,mz-this.z),E,col:teinte(teinte('#02040A',col,l),this.fond,cl((dist-6)/this.brume)*.96),o,n,a:o.a??1})}}
 rend(){this.L.sort((a,b)=>b.d-a.d||b.s-a.s);for(const q of this.L)avec(q.a,()=>{trait(q.E,q.col,1,{ferme:1,f:q.col});if(q.o.arete)trait(q.E,rgba(q.o.arete,.55),1.6,{ferme:1})});this.L=[]}
 bougie(x,z,bas,haut,mb,mh,l,col,o){this.boite(x-l*.07,mb,z-l*.07,l*.14,mh-mb,l*.14,col,o);this.boite(x-l/2,bas,z-l/2,l,haut-bas,l,col,o)}
 sol(y,pas,n,col,a){for(let i=-n;i<=n;i++)for(const s of[0,1]){const A=s?[i*pas,-n*pas]:[-n*pas,i*pas],B=s?[i*pas,n*pas]:[n*pas,i*pas];const px=Math.round(this.x/pas)*pas,pz=Math.round(this.z/pas)*pas;let P=this.p(A[0]+px,y,A[1]+pz),Q=this.p(B[0]+px,y,B[1]+pz);if(P[2]<.3&&Q[2]<.3)continue;const cut=(u,v)=>{const k=(.3-u[2])/(v[2]-u[2]);return[mix(u[0],v[0],k),mix(u[1],v[1],k),.3]};if(P[2]<.3)P=cut(P,Q);if(Q[2]<.3)Q=cut(Q,P);trait([this.e(P),this.e(Q)],rgba(col,a),1.5)}}}
// bougie à plat
export const bougie=(x,yo,yf,yh,yb,l,p=1,o={})=>{if(p<=0)return;const m=(yo+yf)/2,k=ex(p),up=yf<yo,col=o.c||(up?VE:BL);trait([[x,mix(m,yh,k)],[x,mix(m,yb,k)]],col,Math.max(2,l*.09));const a=Math.min(yo,yf),b=Math.max(yo,yf);rr(x-l/2,mix(m,a,k),l,Math.max(4,(b-a)*k),l*.12,up?degr(0,a,0,b,[0,col],[1,teinte(col,N1,.35)]):degr(0,a,0,b,[0,col],[1,teinte(col,N4,.55)]))};
// --- personnages illustrés, articulés. Origine : entre les pieds. Taille debout : 182 unités
const PEAU=['#F0C9A8','#D9A27A','#A06C48','#6F4630','#F5D6BC','#BC8259'],CHEV=['#1B2133','#2A2230','#0E1220','#3A2C28','#7D8699','#C9CFDA'];
export const gens=i=>({peau:PEAU[Math.floor(alea(i*3.1+1)*6)],chev:CHEV[Math.floor(alea(i*5.7+2)*5)],coupe:['court','raie','carre','chignon','court','chauve','raie'][Math.floor(alea(i*7.3+3)*7)],veste:['#1C3366','#27457F','#15264D','#34568F','#E4EAF4','#1E2A44','#2C4A6E'][Math.floor(alea(i*2.9+4)*7)],cravate:i%3?'#8FA9DA':VE,lunettes:alea(i*9.1)>.78});
export const perso=o=>{const{x=0,y=0,s=1,peau='#E3B08A',chev='#1B2133',coupe='court',veste='#27457F',cravate=VE,bg=[.12,.05],bd=[.12,.05],jg=[.04,.0],jd=[.04,.0],tete=0,pench=0,expr='neutre',rx=0,ry=0,clign=0,dos=0,assis=0,ombre=.35,rebond=0,lunettes=0,tenir=null,parle=0}=o;
 const pant=teinte(veste,'#050A16',.55),somb=teinte(veste,'#02040A',.42),clair=teinte(veste,'#FFFFFF',.16);
 c.save();c.translate(x,y);c.scale(s,s);
 if(ombre&&!assis){c.fillStyle=`rgba(0,0,0,${ombre})`;c.beginPath();c.ellipse(0,1,36,7,0,0,7);c.fill()}
 c.translate(0,-rebond);
 const membre=(x0,y0,a,b,l1,l2,sd,e1,e2,col)=>{const x1=x0+sd*Math.sin(a)*l1,y1=y0+Math.cos(a)*l1,x2=x1+sd*Math.sin(b)*l2,y2=y1+Math.cos(b)*l2;trait([[x0,y0],[x1,y1]],col,e1);trait([[x1,y1],[x2,y2]],col,e2);return[x2,y2,b]};
 if(!assis)for(const[sd,j]of[[-1,jg],[1,jd]]){const[fx,fy]=membre(sd*10,-78,j[0],j[1],37,36,sd,19,15,sd<0?pant:teinte(pant,'#000000',.25));rr(sd<0?fx-15:fx-6,fy-4,21,9,5,'#060A14')}
 c.translate(0,-76);c.rotate(pench);
 const bras=(sd,b,col)=>{const[hx_,hy,a]=membre(sd*24,-48,b[0],b[1],31,28,sd,15,12.5,col);const ux=sd*Math.sin(a),uy=Math.cos(a);trait([[hx_-ux*1,hy-uy*1],[hx_+ux*2,hy+uy*2]],'#EEF3FA',11.5,{cap:'butt'});c.fillStyle=peau;c.beginPath();c.arc(hx_+ux*6,hy+uy*6,7.4,0,7);c.fill();trait([[hx_+ux*6,hy+uy*6],[hx_+ux*11-sd*uy*5,hy+uy*11+sd*ux*5]],peau,5);return[hx_+ux*7,hy+uy*7]};
 const derr=o.devant?null:[bras(-1,bg,somb),bras(1,bd,teinte(somb,'#000000',.2))];
 // buste
 c.beginPath();c.moveTo(-21,6);c.quadraticCurveTo(-23,-24,-30,-44);c.quadraticCurveTo(-29,-57,-12,-60);c.lineTo(12,-60);c.quadraticCurveTo(29,-57,30,-44);c.quadraticCurveTo(23,-24,21,6);c.quadraticCurveTo(0,11,-21,6);c.closePath();c.fillStyle=degr(-30,0,30,0,[0,clair],[.45,veste],[1,somb]);c.fill();
 // cou
 c.fillStyle=teinte(peau,'#1A0F1A',.28);rr(-7,-69,14,16,5,c.fillStyle);
 if(!dos){trait([[-10,-61],[0,-30],[10,-61]],null,0,{ferme:1,f:'#F2F6FC'});trait([[-3.6,-58],[3.6,-58],[2,-52],[4,-34],[0,-28],[-4,-34],[-2,-52]],null,0,{ferme:1,f:cravate});trait([[-11,-61],[-17,-46],[-1,-22]],somb,2);trait([[11,-61],[17,-46],[1,-22]],teinte(somb,'#000000',.3),2);trait([[0,-22],[0,7]],somb,1.6)}
 // tête
 c.save();c.translate(0,-84);c.rotate(tete);
 const T1=degr(-16,0,17,0,[0,teinte(peau,'#FFFFFF',.12)],[.55,peau],[1,teinte(peau,'#2A1838',.34)]);
 if(coupe==='carre'){c.fillStyle=chev;c.beginPath();c.roundRect(-20,-22,40,41,[18,18,9,9]);c.fill()}
 if(coupe==='chignon'){c.fillStyle=chev;c.beginPath();c.arc(0,-25,8,0,7);c.fill()}
 c.fillStyle=teinte(peau,'#2A1838',.2);for(const k of[-1,1]){c.beginPath();c.ellipse(k*15.6,2,3.6,5.2,0,0,7);c.fill()}
 c.beginPath();c.moveTo(-15.5,-6);c.bezierCurveTo(-16,-24,16,-24,15.5,-6);c.bezierCurveTo(16,8,10,19,0,19.5);c.bezierCurveTo(-10,19,-16,8,-15.5,-6);c.closePath();c.fillStyle=dos?chev:T1;c.fill();
 if(dos){if(coupe==='chauve'){c.fillStyle=peau;c.beginPath();c.ellipse(0,-9,13,10,0,0,7);c.fill()}}
 else{
  c.fillStyle=chev;c.beginPath();
  if(coupe==='raie'){c.moveTo(-17,2);c.bezierCurveTo(-21,-26,12,-30,17,-14);c.lineTo(17,2);c.bezierCurveTo(16,-7,13,-10,8,-12);c.bezierCurveTo(0,-9,-10,-9,-13,-10);c.bezierCurveTo(-15,-6,-16,-3,-17,2)}
  else if(coupe==='chauve'){c.moveTo(-17,3);c.bezierCurveTo(-18,-4,-17,-9,-14,-12);c.lineTo(-14.5,-2);c.closePath();c.moveTo(17,3);c.bezierCurveTo(18,-4,17,-9,14,-12);c.lineTo(14.5,-2)}
  else if(coupe==='carre'||coupe==='chignon'){c.moveTo(-17,4);c.bezierCurveTo(-21,-28,21,-28,17,4);c.bezierCurveTo(15,-8,8,-13,-3,-14);c.bezierCurveTo(-9,-12,-14,-7,-17,4)}
  else{c.moveTo(-16.5,0);c.bezierCurveTo(-20,-27,20,-27,16.5,0);c.bezierCurveTo(15,-7,13,-12,9,-12.5);c.bezierCurveTo(2,-14,-6,-12,-11,-12);c.bezierCurveTo(-14,-9,-15.5,-5,-16.5,0)}
  c.closePath();c.fill();
  const choc=expr==='choc',inq=expr==='inquiet',con=expr==='content',ex_=rx*2.4,ey=ry*1.8;
  for(const k of[-1,1]){const X=k*6.3+ex_*.6;if(choc){c.fillStyle='#FFFFFF';c.beginPath();c.ellipse(X,0+ey*.5,3.7,4.5,0,0,7);c.fill()}c.fillStyle='#0D1322';c.beginPath();c.ellipse(X+ex_*.35,0+ey,choc?1.7:2.1,clign?.4:choc?1.9:2.7,0,0,7);c.fill();const h=choc?-9.5:-6.8;trait([[X-k*3.4,h+(inq||choc?-1.8:con?-.2:.4)],[X+k*3.4,h+(inq||choc?1.4:con?-.8:0)]],coupe==='chauve'||chev==='#C9CFDA'?'#4A5268':chev,1.9)}
  trait([[ex_*.7+.6,2],[ex_*.7+1.9,6],[ex_*.7-.6,6.8]],teinte(peau,'#3A1A2A',.38),1.3);
  if(lunettes)for(const k of[-1,1]){c.strokeStyle='#0D1322';c.lineWidth=1.4;c.beginPath();c.roundRect(k*6.5+ex_*.6-5,-4,10,8.5,3.4);c.stroke()}
  c.lineCap='round';c.strokeStyle='#5A2433';c.lineWidth=1.7;c.beginPath();if(choc||parle>.35){c.fillStyle='#4A1826';c.ellipse(ex_*.6,12.4,choc?3.2:3.4,choc?4:1+parle*2.2,0,0,7);c.fill()}else if(con){c.arc(ex_*.6,9.2,4.6,.35,2.8);c.stroke()}else if(inq){c.arc(ex_*.6,15.2,4,3.6,5.85);c.stroke()}else{c.moveTo(ex_*.6-3.4,12);c.lineTo(ex_*.6+3.4,12);c.stroke()}
 }
 c.restore();
 const M=o.devant?[bras(-1,bg,degr(-60,0,0,0,[0,clair],[1,veste])),bras(1,bd,teinte(veste,'#02040A',.25))]:derr;if(tenir)tenir(M);
 c.restore()};
export const marche=(t,k=1)=>{const a=Math.sin(t)*.42*k,b=Math.sin(t+Math.PI)*.42*k;return{jg:[-a,-a*.2-.25*Math.max(0,Math.cos(t))*k],jd:[b,b*.2+.25*Math.max(0,-Math.cos(t))*k],bg:[.1-b*.7,.2-b*.7],bd:[.1+a*.7,.2+a*.7],rebond:Math.abs(Math.cos(t))*4*k}};
// --- repères temporels : quand un mot est dit
const plat=t=>t.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
export const mot=(S,i,m,n=1)=>{const p=S.phrases[i];if(!m)return p.t-S.t;let q=m;for(const w of p.mots)if(plat(w[0]).includes(plat(m))&&--n===0)return w[1]-S.t;throw new Error(`mot « ${q} » absent, phrase ${i} : ${p.mots.map(w=>w[0]).join(' ')}`)};
// fiche de vocabulaire, en haut de l'image
export const fiche=(n,t,def,u,u0,u1)=>{const p=ex(ph(u,u0,.6));if(p<=0)return;avec(p,()=>{const x=90,y=250;c.fillStyle=VE;c.fillRect(x,y-8,8,(def?218:140)*p);txt('MOT '+n+' SUR 4',x+38,y+22,30,{al:'left',c:VE,g:'SemiBold',e:4});monte(t,x+36,y+118,98,u-u0-.1,{al:'left',max:860,e:-3});if(def)avec(ex(ph(u,u1,.5)),()=>txt(def,x+38,y+188+16*(1-ex(ph(u,u1,.5))),43,{al:'left',c:'#C9D6EC',g:'Medium',max:860}))})};
export const etiquette=(t,x,y,z,p,o={})=>{if(p<=0)return;police(z,'Bold');const l=larg(t)+z*1.3,h=z*1.75;en(x,y,.6+.4*res(p),o.r||0,()=>avec(p*3,()=>{rr(-l/2,-h/2,l,h,h*.28,o.f||VE,o.s);txt(t,0,z*.36,z,{c:o.c||N0})}))};
