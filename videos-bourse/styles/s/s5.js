// 5 · Tableau blanc : tout se dessine à la main
import {W,H,cl,mix,ph,ex,io,IO,E,al,M,dow,lar,txt,rr,en,rad} from './commun.js';
const N='#1E2746',G='#0FA36B',Ro='#E03E36',B='#2F6BE0',F={f:'Caveat',w:400,ls:0};const I=[];let T0=0;
// trait à main levée : points resserrés, léger tremblé
const L=(t0,d,p,col=N,w=9)=>{const q=[];let s=0;for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[x,y]=p[i],l=Math.hypot(x-a,y-b),n=Math.max(1,Math.round(l/14));for(let j=i>1?1:0;j<=n;j++){const u=j/n,k=q.length+I.length*91;q.push([mix(a,x,u)+(al(k)-.5)*2.2+Math.sin(k*.35)*1.6,mix(b,y,u)+(al(k+.5)-.5)*2.2+Math.cos(k*.28)*1.6])}}I.push({k:'l',t0,d,q,col,w})};
const X=(t0,d,s,x,y,z,col=N,o={})=>I.push({k:'t',t0,d,s,x,y,z,col,o});
const cercle=(t0,d,x,y,rx,ry,col,w,tours=1.08)=>{const p=[];for(let i=0;i<=44;i++){const a=-2+i/44*6.283*tours;p.push([x+Math.cos(a)*(rx+i*.25),y+Math.sin(a)*(ry+i*.2)])}L(t0,d,p,col,w)};
const suite=(t0,t1,...A)=>{const l=A.map(([p])=>p.reduce((s,q,i)=>i?s+Math.hypot(q[0]-p[i-1][0],q[1]-p[i-1][1]):0,0)+30),S=l.reduce((a,b)=>a+b);let t=t0;A.forEach(([p,c,w],i)=>{const d=l[i]/S*(t1-t0);L(t,d,p,c,w);t+=d})};
const rond=(x,y,r)=>Array.from({length:17},(_,i)=>[x+Math.cos(i/16*6.4)*r,y+Math.sin(i/16*6.4)*r]);
const arc=(a,b,c,d,e,f)=>Array.from({length:21},(_,i)=>{const u=i/20,v=1-u;return[v*v*a+2*u*v*c+u*u*e,v*v*b+2*u*v*d+u*u*f]});
const bon=(x,y,s,o={})=>{const b=o.b||[[-60,-40],[60,-40]];return[[rond(x,y-190*s,38*s),N,8],[[[x,y-150*s],[x,y-50*s]],N,9],[[[x+b[0][0]*s,y-110*s+b[0][1]*s],[x,y-125*s],[x+b[1][0]*s,y-110*s+b[1][1]*s]],N,9],[[[x-38*s,y+30*s],[x,y-50*s],[x+38*s,y+30*s]],N,9]]};
export function init(){// planche A
 suite(-.85,.3,[[[200,1000],[880,1000]],N,10],[[[230,950],[850,950],[850,1000]],N,8],[[[230,1000],[230,950]],N,8]);
 suite(-.3,.36,...[290,420,550,680,790].map(x=>[[[x,945],[x,650]],N,9]),[[[240,645],[850,645],[850,600],[240,600],[240,645]],N,9],[[[225,600],[545,440],[865,600]],N,10],[rond(545,545,28),G,8]);
 X(M.d24-.03,.75,'24 octobre',540,330,160);X(M.an-.02,.62,'1929',1e-9+540,1230,230,B);suite(1.85,2.3,...bon(300,1560,1),...bon(780,1560,1));
 X(M.panM-.25,.5,'PANIQUE !',540,1420-40+20,0.1);I.pop();X(2.34,.56,'PANIQUE !',545,1790,200,Ro);L(2.95,.2,[[180,1835],[900,1815]],Ro,12);
 // planche B : x+1200
 const b=1200;suite(3.3,4.2,...bon(b+210,1250,1.5,{b:[[-50,60],[95,-10]]}),...bon(b+870,1250,1.5,{b:[[-95,-10],[50,60]]}));X(4.22,.55,'16 millions',b+540,420,200,G);X(4.86,.36,'d’actions',b+540,580,150);
 suite(5.26,5.95,[arc(b+360,900,b+540,690,b+715,895),B,11],[[[b+668,888],[b+722,902],[b+730,842]],B,11],[arc(b+715,1130,b+540,1330,b+365,1135),Ro,11],[[[b+415,1142],[b+358,1128],[b+350,1190]],Ro,11],[[[b+480,960],[b+600,960],[b+600,1060],[b+480,1060],[b+480,960]],N,8],[[[b+500,990],[b+580,990]],G,7],[[[b+500,1025],[b+565,1025]],N,6]);
 // planche C : y+2000
 const y=2000;suite(6.15,6.55,[[[b+130,y+600],[b+130,y+1400],[b+980,y+1400]],N,11],[[[b+945,y+1370],[b+985,y+1400],[b+945,y+1430]],N,10]);X(6.6,.55,'moins de 3 ans',b+560,y+1530,120,B);
 L(7.2,.86,Array.from({length:61},(_,i)=>[b+165+i*12.6,y+mix(1375,660,dow(i/60)/381)]),Ro,14);X(8.08,.62,'−89 %',b+620,y+560,260,Ro);cercle(8.72,.3,b+620,y+480,370,175,Ro,9);
 // planche D
 suite(9.08,9.42,[[[150,y+430],[930,y+430],[930,y+790],[150,y+790],[150,y+430]],G,12],[rond(250,y+610,46),G,8],[rond(830,y+610,46),G,8]);X(9.5,.6,'100 $',540,y+680,210,G);suite(10.25,10.75,[[[540,y+850],[545,y+1040]],N,13],[[[490,y+985],[545,y+1048],[598,y+980]],N,13]);X(10.88,.36,'11 $',540,y+1360,330,Ro);cercle(11.3,.35,540,y+1260,300,210,N,9);suite(11.72,12.15,[rond(540,y+1620,64),N,9],[[[518,y+1606],[518,y+1612]],N,13],[[[562,y+1606],[562,y+1612]],N,13],[[[510,y+1650],[540,y+1634],[570,y+1650]],N,9])}
const main=(c,x,y)=>en(c,x,y,1.25,0,()=>{c.save();c.globalAlpha=.16;c.fillStyle='#000';c.beginPath();c.ellipse(150,190,150,60,.7,0,7);c.fill();c.restore();c.lineCap='round';c.lineJoin='round';
 const tr=(p,col,l)=>{c.strokeStyle=col;c.lineWidth=l;c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.stroke()};const P='#E9B48E',O='#D29A74';
 tr([[235,300],[980,1590]],'#22366F',172);tr([[215,262],[238,300]],'#fff',150);c.fillStyle=P;c.beginPath();c.moveTo(70,150);c.bezierCurveTo(90,70,190,70,240,150);c.bezierCurveTo(290,210,300,270,270,305);c.bezierCurveTo(220,345,150,320,120,270);c.bezierCurveTo(90,230,60,190,70,150);c.fill();
 tr([[0,0],[14,24]],'#2A2F45',9);tr([[18,31],[150,252]],'#F2F5FB',32);tr([[18,31],[40,68]],'#2A2F45',32);
 tr([[205,215],[150,212],[88,205]],O,46);tr([[215,180],[140,165],[78,158]],O,48);tr([[215,178],[140,161],[80,153]],P,44);tr([[210,135],[130,100],[74,112]],O,48);tr([[210,133],[130,97],[74,108]],P,44);tr([[170,255],[110,215],[96,160]],O,46);tr([[172,256],[112,213],[98,158]],P,42);c.fillStyle='#F7D9C2';c.beginPath();c.ellipse(64,106,11,8,.3,0,7);c.fill()});
export function rendre(c,t){c.fillStyle='#FBFBF8';c.fillRect(0,0,W,H);c.fillStyle=rad(c,420,500,1500,[0,'rgba(255,255,255,1)'],[1,'rgba(205,213,226,.75)']);c.fillRect(0,0,W,H);
 const a=IO(t,3.02,.42),b=IO(t,5.85,.42),d=IO(t,8.95,.42),vx=1200*(a-d),vy=2000*b;const z=mix(1.05,.97,ph(t,0,3));c.save();c.translate(540,960);c.scale(z,z);c.translate(-540-vx,-960-vy);
 let tip=null,ap=null;const cur=I.filter(i=>t>=i.t0-.0);for(const i of I){const p=ph(t,i.t0,i.d);if(p<=0)continue;let P;
  if(i.k==='l'){const n=i.q.length-1,f=n*p,k=Math.floor(f);c.strokeStyle=i.col;c.lineWidth=i.w;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(...i.q[0]);for(let j=1;j<=k;j++)c.lineTo(...i.q[j]);const q=i.q[Math.min(n,k+1)],r=i.q[k];P=[mix(r[0],q[0],f-k),mix(r[1],q[1],f-k)];c.lineTo(...P);c.stroke()}
  else{const l=lar(c,i.s,i.z,F),x0=i.x-l/2;c.save();c.beginPath();const X=x0-10+(l+20)*p;c.moveTo(x0-20,i.y-i.z);c.lineTo(X+14,i.y-i.z);c.lineTo(X-14,i.y+i.z*.4);c.lineTo(x0-20,i.y+i.z*.4);c.clip();txt(c,i.s,i.x,i.y,i.z,{...F,c:i.col});c.restore();P=[X,i.y-i.z*.32+Math.sin(p*i.s.length*6.283)*i.z*.28]}
  if(p<1)tip=P;else ap=[P,i.t0+i.d]}
 const nx=I.filter(i=>i.t0>t).sort((a,b)=>a.t0-b.t0)[0];if(!tip&&ap){const st=nx?(nx.k==='l'?nx.q[0]:[nx.x-lar(c,nx.s,nx.z,F)/2,nx.y-nx.z*.3]):[1300,ap[0][1]+900];const u=nx?io((t-ap[1])/Math.max(.05,nx.t0-ap[1])):IO(t,ap[1],.45);tip=[mix(ap[0][0],st[0],u),mix(ap[0][1],st[1],u)+(nx?-20*Math.sin(u*Math.PI):0)]}
 if(tip)main(c,...tip);c.restore()}
