import {T,RB,W,H,BL,VERT,cl,mix,ph,ex,io,inn,E,IO,R,al,M,DOW,dow,txt,lar,monte,rr,en,deg,rad,nb,vign,grain,monde,mat,boite,pose,inst,proj} from './commun.js';
let A,B,C,D;const V=new T.Vector3(),NU='#050B1A';
const sol=(S,y=0)=>{const g=new T.Mesh(new T.PlaneGeometry(200,200),mat('#0A1838',{roughness:.5,metalness:.2,envMapIntensity:.12}));g.rotation.x=-Math.PI/2;g.position.y=y;g.receiveShadow=true;S.add(g);const h=new T.GridHelper(200,100,'#1C3A78','#122651');h.position.y=y+.01;h.material.transparent=true;h.material.opacity=.7;S.add(h)};
export function initA(){A=monde({fond:NU,brume:[NU,10,34],soleil:['#BFD4FF',2.6,[-6,14,9]],ombre:16,env:.35,bloom:.5,fov:44});const{S}=A;sol(S);
 const mv=mat(VERT,{emissive:VERT,emissiveIntensity:.25,roughness:.25}),mb=mat('#EAF1FF',{emissive:'#9DB9FF',emissiveIntensity:.18,roughness:.25});A.c=[];let p=1.6;
 for(let i=0;i<34;i++){const pan=i>=17,d=pan?-(.42+.5*al(i)):(al(i*3)>.26?.3+.5*al(i+5):-.3*al(i)-.12);const q=Math.max(.5,p+d);A.c.push({x:i*.82,o:p,f:q,h:Math.max(p,q)+.12+.25*al(i+8),b:Math.min(p,q)-.1-.2*al(i+2)});p=q;if(pan&&p<1)p=1}
 // après la panique, la chute
 p=A.c[16].f;for(let i=17;i<34;i++){const k=(i-17)/16,q=mix(A.c[16].f,.45,Math.pow(k,.62))+(al(i*7)>.75?.45:0);A.c[i]={x:i*.82,o:p,f:q,h:Math.max(p,q)+.15+.3*al(i+8),b:Math.max(.05,Math.min(p,q)-.1-.25*al(i+2))};p=q}
 A.c.forEach(k=>{const m=k.f>=k.o?mv:mb;k.g=new T.Group();k.c=boite(.5,1,.5,m,.07);k.m=boite(.07,1,.07,m,0);k.g.add(k.c,k.m);k.g.position.x=k.x;S.add(k.g)});
 const l=new T.PointLight(VERT,30,14);l.position.set(8,4,4);S.add(l)}
export function planA(c,t,o={}){const{cam,rend}=A,pa=IO(t,M.pan-.25,.8);A.c.forEach((k,i)=>{const d=i<17?-.4+i*.085:M.pan-.05+(i-17)*.045,p=ex(ph(t,d,i<17?.55:.32));k.g.visible=p>.001;const o1=k.o,f=mix(k.o,k.f,p),h=Math.max(.05,Math.abs(f-o1));k.c.scale.y=h;k.c.position.y=(o1+f)/2;const hh=mix(k.o,k.h,p),b=mix(k.o,k.b,p);k.m.scale.y=Math.max(.01,hh-b);k.m.position.y=(hh+b)/2});
 const s=pa>0&&pa<1?0:0,sec=Math.max(0,1-ph(t,M.panM,.7))*(t>M.panM?1:0)*.10;
 cam.position.set(mix(1.5,9.5,ex(t/3.2)*.75+.25*t/3.2)+pa*9.5+s,mix(1.6,2.7,t/3.2)+pa*.9+sec*Math.sin(t*60),mix(8.5,10.5,t/3)+pa*2.2);V.set(mix(3.5,11,ex(t/3.2)*.75+.25*t/3.2)+pa*9,mix(3.0,3.5,t/3)-pa*.8,0);cam.up.set(.02+.05*pa,1,0);cam.lookAt(V);rend(c);
 if(o.sans)return vign(c,.5);
 const z=1-IO(t,M.pan-.18,.35);if(z>0){c.save();c.globalAlpha*=z;monte(c,'24 octobre',90,420,132,ph(t,M.d24-.1,.5),{al:'left',w:800});monte(c,'1929',90,660,250,ph(t,M.an-.08,.5),{al:'left',w:900,c:VERT});c.restore()}
 const q=E(t,M.panM-.12,.3);if(q>0)en(c,540+18*sec*Math.sin(t*70)*10,520,mix(1.5,1,q)+.02*(t-2.6),0,()=>txt(c,'Panique.',0,0,226,{w:900,a:q,ls:-10}))}
// --- 16 millions d'actions
export function initB(){B=monde({fond:NU,brume:[NU,9,26],soleil:['#CFE0FF',2.4,[4,10,10]],ombre:12,env:.6,bloom:.35,fov:42});const g=new RB(1,.64,.035,2,.05);B.b=inst(g,mat('#EEF4FF',{roughness:.3,emissive:'#5B7FD0',emissiveIntensity:.12}),420);B.v=inst(g,mat(VERT,{roughness:.3,emissive:VERT,emissiveIntensity:.25}),110);B.b.castShadow=B.v.castShadow=false;B.S.add(B.b,B.v)}
export function planB(c,t,o={}){const u=t-M.vn+.2,v=u*1.5+2.6*ex((t-M.seize+.1)/1.2);const f=(I,n,g)=>{for(let i=0;i<n;i++){const a=al(i+g),b=al(i*2.3+g),k=al(i*5.1+g),tr=((a*1.0+v*(.085+.07*b))%1),an=b*6.283+tr*3.4+(k-.5),r=2.5+1.9*k+.6*Math.sin(tr*6+i),z=mix(-20,7.6,tr);pose(I,i,Math.cos(an)*r,Math.sin(an)*r*1.5,z,.62+.5*k,tr*5+i,an+tr*3,i+tr*2.4)}};f(B.b,420,1);f(B.v,110,700);
 B.cam.position.set(.35*Math.sin(t),0,8.2);B.cam.up.set(Math.sin(t*.5)*.1,1,0);B.cam.lookAt(0,0,-6);B.rend(c);
 c.fillStyle=rad(c,540,900,620,[0,'rgba(4,9,22,.88)'],[.6,'rgba(4,9,22,.55)'],[1,'rgba(4,9,22,0)']);c.fillRect(0,0,W,H);if(o.sans)return;
 const a=1-IO(t,M.seize-.22,.25);if(a>0){c.save();c.globalAlpha*=a;monte(c,'29 octobre',540,960,170,ph(t,M.vn-.05,.45),{w:900});c.restore()}
 const q=E(t,M.seize-.1,.45);if(q>0){const n=16e6*ex(ph(t,M.seize-.1,.95));en(c,540,930,mix(.75,1,q),0,()=>txt(c,nb(n),0,0,166,{w:900,a:q,ls:-8}));monte(c,'d’actions échangées',540,1050,76,ph(t,M.act-.05,.45),{c:VERT,w:700})}
 if(t>M.chg){const p=ph(t,M.main-.3,.45);monte(c,'en une seule journée',540,1150,54,p,{w:500,c:'#B9C9EA'})}}
// --- la courbe −89 %
const NP=180;
export function initC(){C=monde({fond:NU,brume:[NU,30,75],soleil:['#C9DBFF',2.2,[-5,14,8]],ombre:18,env:.4,bloom:.6,fov:36});sol(C.S);C.p=DOW.map((v,i)=>new T.Vector3(i*.05,v/381*7+.02,0));
 const pos=[],ix=[];C.p.forEach((p,i)=>{pos.push(p.x,p.y,0,p.x,0,0);if(i)ix.push(2*i-2,2*i-1,2*i,2*i,2*i-1,2*i+1)});const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(ix);const col=[];C.p.forEach(p=>{col.push(.07,.84,.54,.55,.02,.2,.25,0)});g.setAttribute('color',new T.Float32BufferAttribute(col,4));C.m=new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,transparent:true,side:2,depthWrite:false,opacity:.75}));C.S.add(C.m);
 const cv=new T.CatmullRomCurve3(C.p);cv.getPointAt=u=>cv.getPoint(u);cv.getTangentAt=u=>cv.getTangent(u);C.l=new T.Mesh(new T.TubeGeometry(cv,720,.05,8),mat('#FFFFFF',{emissive:'#CFFFEA',emissiveIntensity:1.2}));C.S.add(C.l);C.t=new T.Mesh(new T.SphereGeometry(.16,24,16),mat('#fff',{emissive:VERT,emissiveIntensity:2.4}));C.S.add(C.t);C.pl=new T.PointLight(VERT,24,9);C.S.add(C.pl);
 C.h=[];for(const v of[100,200,300]){const m=new T.Mesh(new T.BoxGeometry(9,.012,.012),new T.MeshBasicMaterial({color:'#3F63B8',transparent:true,opacity:.6}));m.position.set(4.5,v/381*7,-.05);C.S.add(m)}}
export const courbe=t=>.0+.14*E(t,M.moins-.1,.8)+.86*Math.pow(IO(t,M.ans-.35,1.75),1.05);
export function planC(c,t,o={}){const k=courbe(t),i=k*NP,y=dow(k)/381*7,x=k*9;C.m.geometry.setDrawRange(0,Math.floor(i)*6);C.l.geometry.setDrawRange(0,Math.floor(i*4)*8*6);C.t.position.set(x,y,0);C.pl.position.set(x,y+.6,1.4);C.pl.intensity=24*(1-IO(t,M.q89-.35,1));
 const z=IO(t,M.q89-.35,1);C.cam.position.set(mix(x+1.5,5.6,z)-.6*(t-M.b)*(1-z),mix(y*.55+2.1,4.6,z),mix(9.5,27,z));C.cam.up.set(.06*(1-z),1,0);C.cam.lookAt(mix(x-.5,4.5,z),mix(y*.72+2.9,5.1,z),0);C.rend(c);
 C.cam.updateMatrixWorld();if(o.sans)return;
 const pt=(d,u,an,a)=>{if(a<=0)return;const[X,Y]=proj(C.cam,new T.Vector3(u*9,0,0));txt(c,an,X,Y+56,38,{w:600,c:'#9DB4E6',a})};if(z>.5){const a=(z-.5)*2;pt(0,.01,'1929',a);pt(0,.47,'1931',a);pt(0,.98,'1932',a)}
 monte(c,'En moins de',90,390,92,ph(t,M.moins-.05,.45)*(1-IO(t,M.la-.1,.3)),{al:'left',w:600,c:'#C6D5F5'});monte(c,'trois ans',90,545,168,ph(t,M.trois-.1,.45)*(1-IO(t,M.la-.1,.3)),{al:'left',w:900});
 monte(c,'La Bourse perd',540,360,84,ph(t,M.la,.4),{w:700,c:'#C6D5F5'});const q=R(t,M.q89-.02,.8);if(t>M.q89-.02)en(c,540,620,mix(.5,1,q),0,()=>txt(c,'−'+Math.round(89*ex(ph(t,M.q89,.7)))+' %',0,0,290,{w:900,ls:-14,a:E(t,M.q89-.02,.15),omb:'rgba(18,214,138,.55)',fl:60}))}
// --- 100 -> 11
export function initD(){D=monde({fond:NU,brume:[NU,16,40],soleil:['#DCE8FF',2.7,[-7,13,10]],ombre:10,env:1,bloom:.3,fov:32});sol(D.S);D.g=mat('#F0F5FF',{roughness:.16,metalness:.1,emissive:'#4C6FC4',emissiveIntensity:.3});D.v=mat(VERT,{roughness:.18,emissive:VERT,emissiveIntensity:.3});D.b=inst(new RB(.56,.56,.56,3,.09),D.g,89);D.r=inst(new RB(.56,.56,.56,3,.09),D.v,11);D.S.add(D.b,D.r)}
export function planD(c,t,o={}){let b=0,r=0;for(let i=0;i<100;i++){const X=i%10,Y=Math.floor(i/10),reste=i<11,d=M.de-.1+(X+Y)*.022,p=ex(ph(t,d,.5));let x=(X-4.5)*.64,y=Y*.64+.32,z=0,s=p,rx=0,ry=0,rz=0;y+=(1-p)*2.4;
  if(!reste){const q=Math.max(0,t-(M.reste-.12+(9-Y)*.016+al(i)*.12));x+=(al(i+3)-.5)*q*7;z+=(al(i+7)-.25)*q*6;y=Math.max(-3+0,y+1.6*q*al(i+1)-11*q*q);if(y<.28&&q>0){y=.28-Math.max(0,q-.55)*1.6}rx=q*5*(al(i+4)-.5);rz=q*6*(al(i+9)-.5);ry=q*3}
  pose(reste?D.r:D.b,reste?r++:b++,x,y,z,Math.max(.0001,s),rx,ry,rz)}
 const k=IO(t,M.reste-.1,.9),a=-.5+.34*(t-M.b-2.4)/3;D.cam.position.set(Math.sin(a)*mix(25,21,k),mix(5.2,3.2,k),Math.cos(a)*mix(25,21,k));D.cam.up.set(0,1,0);D.cam.lookAt(0,mix(4.6,3.4,k),0);D.rend(c);if(o.sans)return;
 const z=E(t,M.de,.4);const n=mix(100,11,io(ph(t,M.reste,.5)));const pu=R(t,M.onze-.02,.7);en(c,540,430,t>M.onze-.02?mix(1.25,1,pu):1,0,()=>{txt(c,Math.round(n)+' $',0,0,t>M.onze-.05?330:280,{w:900,ls:-14,a:z,c:t>M.onze-.05?VERT:BL})});monte(c,t>M.reste?'il en reste':'Tu avais',540,t>M.onze-.05?136:180,62,t>M.reste?ph(t,M.reste,.3):ph(t,M.de-.1,.4),{w:600,c:'#B9C9EA'})}
// enchaînement avec coup de zoom
export const suite=(c,t,P)=>{for(let i=0;i<P.length;i++){const[f,a]=P[i],b=P[i+1]?P[i+1][1]:99;if(t<a-.0||t>=b)continue;const e=i?1-ex(ph(t,a,.35)):0,s=ph(t,b-.14,.14);const z=1+.35*e*1+.25*inn(s);c.save();c.translate(540,960);c.scale(z,z);c.translate(-540,-960);f(c,t);c.restore();const n=Math.max(e*.7,inn(s)*.6);if(n>0&&b<99||e>.01){c.fillStyle=`rgba(5,11,26,${n})`;c.fillRect(0,0,W,H)}}};
export const init=()=>{initA();initB();initC();initD()};
export function rendre(c,t){suite(c,t,[[planA,0],[planB,M.vn-.12],[planC,M.b],[planD,M.de-.12]]);vign(c,.45);grain(c,t,.05)}
