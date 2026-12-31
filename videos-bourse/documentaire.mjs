// documentaire.mjs script.json dossier [planche | image T | video] : documentaire animé (noir, bleu nuit, blanc, vert)
// Les scènes de chaque épisode sont dans documentaires/<nom>.mjs, la boîte à outils dans documentaire-outils.mjs
import fs from 'fs';import path from 'path';import {fileURLToPath,pathToFileURL} from 'url';import {spawn,execFileSync} from 'child_process';
import {W,H,FPS,c,dessiner,createCanvas,BL,VE,N0,ex,io,ph,cl,nb,police,avec,en,txt,rr,trait} from './documentaire-outils.mjs';
const [,,src,dir,mode='video',a1,a2]=process.argv,D=JSON.parse(fs.readFileSync(src)),T=JSON.parse(fs.readFileSync(dir+'/temps.json'));
const cv=createCanvas(W,H),ctx0=cv.getContext('2d');
// --- sous-titres : par petits groupes, mot dit en vert
const SEG=T.scenes.flatMap(S=>S.phrases.flatMap(p=>{const lo=g=>g.reduce((a,w)=>a+w[0].length+1,0),B=[];let b=[];p.mots.forEach(w=>{b.push(w);if(/[.!?]$/.test(w[0])||/[:,]$/.test(w[0])&&lo(b)>9){B.push(b);b=[]}});if(b.length)B.push(b);return B.flatMap(b=>{const n=Math.ceil(lo(b)/25),q=lo(b)/n,G=Array.from({length:n},()=>[]);let x=0;b.forEach(w=>{G[Math.min(n-1,Math.floor((x+w[0].length/2)/q))].push(w);x+=w[0].length+1});return G.filter(g=>g.length)})})).map((g,i,A)=>({g,a:g[0][1]-.04,b:0}));SEG.forEach((s,i)=>{const f=s.g.at(-1)[2]+.35;s.b=i+1<SEG.length?Math.min(f,SEG[i+1].a):f});
const soustitres=t=>{const s=SEG.find(s=>t>=s.a&&t<s.b);if(!s)return;const Z=62;police(Z,'ExtraBold',-1);const M=s.g.map(w=>nb(w[0])),es=17,L=M.map(m=>c.measureText(m).width);let l=L.reduce((a,b)=>a+b,0)+es*(M.length-1);const k=Math.min(1,880/l);en(540,1478,k*(.94+.06*ex(ph(t,s.a,.18))),0,()=>{police(Z,'ExtraBold',-1);let x=-l/2;c.textAlign='left';c.textBaseline='alphabetic';c.lineJoin='round';M.forEach((m,i)=>{c.strokeStyle='rgba(3,5,10,.85)';c.lineWidth=15;c.strokeText(m,x,0);x+=L[i]+es});x=-l/2;M.forEach((m,i)=>{const w=s.g[i],on=t>=w[1]-.03&&t<(s.g[i+1]?.[1]??s.b)-.03;c.fillStyle=on?VE:BL;c.fillText(m,x,0);x+=L[i]+es})})};
// --- cadre commun
const vign=createCanvas(W,H);{const v=vign.getContext('2d'),g=v.createRadialGradient(540,860,500,540,900,1250);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.5)');v.fillStyle=g;v.fillRect(0,0,W,H);const b=v.createLinearGradient(0,1300,0,1920);b.addColorStop(0,'rgba(3,5,10,0)');b.addColorStop(.4,'rgba(3,5,10,.5)');b.addColorStop(1,'rgba(3,5,10,.8)');v.fillStyle=b;v.fillRect(0,1300,W,620)}
const GRAIN=[0,1,2,3].map(k=>{const g=createCanvas(540,960),v=g.getContext('2d'),I=v.createImageData(540,960);let s=k*7919+13;for(let i=0;i<I.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const q=(s>>12)&255;I.data[i]=I.data[i+1]=I.data[i+2]=q;I.data[i+3]=9}v.putImageData(I,0,0);return g});
const {SCENES}=await import(pathToFileURL(path.resolve(src.replace(/\.json$/,'.mjs'))));
const A=createCanvas(W,H),B=createCanvas(W,H);
const scene=(i,t,cible)=>{const S=T.scenes[i],g=c;dessiner(cible);c.save();SCENES[D.scenes[i].nom](t-S.t,S,S.fin-S.t,t);c.restore();dessiner(g)};
const TR=.5;
const image=t=>{let i=T.scenes.findLastIndex(s=>t>=s.t);if(i<0)i=0;const u=t-T.scenes[i].t;dessiner(ctx0);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(i&&u<TR){const p=io(u/TR);scene(i-1,t,A.getContext('2d'));scene(i,t,B.getContext('2d'));c.fillStyle=N0;c.fillRect(0,0,W,H);
  if(i%3===1){const z=1+p*1.6;en(540,800,z,0,()=>c.drawImage(A,-540,-800));avec(ph(p,.25,.6),()=>en(540,800,.72+.28*ex(p),0,()=>c.drawImage(B,-540,-800)))}
  else if(i%3===2){c.drawImage(A,0,-H*p*.45);avec(p*.7,()=>{c.fillStyle=N0;c.fillRect(0,0,W,H)});c.drawImage(B,0,H*(1-p));c.fillStyle=VE;c.fillRect(0,H*(1-p)-5,W,7*(1-p)+.01)}
  else{c.drawImage(A,-W*p*.4,0);avec(p*.7,()=>{c.fillStyle=N0;c.fillRect(0,0,W,H)});c.save();c.beginPath();const x=W*1.35*(1-p);c.moveTo(x,0);c.lineTo(W+400,0);c.lineTo(W+400,H);c.lineTo(x-380*(1-p),H);c.closePath();c.clip();c.drawImage(B,(1-p)*260,0);c.restore();trait([[x,0],[x-380*(1-p),H]],VE,8*(1-p)+.01)}
 }else scene(i,t,c);
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.drawImage(vign,0,0);
 // marque et avancement
 avec(.92,()=>{rr(90,150,14,14,3,VE);txt('DÉCLIC BOURSE',118,167,27,{al:'left',g:'SemiBold',e:3});const n=T.scenes.length,l=(900-(n-1)*7)/n;T.scenes.forEach((s,k)=>{const x=90+k*(l+7);rr(x,192,l,4,2,'rgba(255,255,255,.18)');const q=cl((t-s.t)/(s.fin-s.t));if(q>0)rr(x,192,l*q,4,2,BL)})});
 soustitres(t);c.drawImage(GRAIN[Math.round(t*FPS)%4],0,0,W,H);
 const f=ph(t,T.fin-.5,.5);if(f>0){c.fillStyle=`rgba(0,0,0,${f})`;c.fillRect(0,0,W,H)}};
if(mode==='image'){image(+a1);fs.writeFileSync(a2||dir+'/image.jpg',cv.toBuffer('image/jpeg',90))}
else if(mode==='planche'){const n=+(a2||5),I=a1&&a1!=='tout'?a1.split(',').map(Number):T.scenes.map((_,i)=>i),w=300,h=533,P=createCanvas(n*w,I.length*h),q=P.getContext('2d');I.forEach((i,r)=>{const S=T.scenes[i];for(let k=0;k<n;k++){image(S.t+(S.fin-S.t)*(k+.75)/n);q.drawImage(cv,k*w,r*h,w-4,h-4)}});fs.writeFileSync(dir+'/planche.jpg',P.toBuffer('image/jpeg',88))}
else if(mode==='part'){const N=Math.ceil(T.fin*FPS),F0=+a1,F1=Math.min(N,+a2),f=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',FPS,'-i','-','-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p','-threads','2',`${dir}/part-${String(F0).padStart(5,'0')}.mp4`],{stdio:['pipe','inherit','inherit']});for(let k=F0;k<F1;k++){image(k/FPS);if(!f.stdin.write(Buffer.from(cv.data())))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
else{const N=Math.ceil(T.fin*FPS),n=4,q=Math.ceil(N/16),L=Array.from({length:16},(_,i)=>i*q).filter(x=>x<N),moi=fileURLToPath(import.meta.url),F=L.map(x=>`${dir}/part-${String(x).padStart(5,'0')}.mp4`);const W1=async()=>{for(let x;(x=L.shift())!==undefined;)await new Promise((ok,ko)=>spawn(process.execPath,[moi,src,dir,'part',x,x+q],{stdio:'inherit'}).on('close',e=>e?ko(new Error('part '+x)):ok()))};await Promise.all(Array.from({length:n},W1));
 fs.writeFileSync(dir+'/parts.txt',F.map(f=>`file '${path.resolve(f)}'`).join('\n'));execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',dir+'/parts.txt','-i',dir+'/son-final.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-movflags','+faststart','-shortest',dir+'/video.mp4']);F.forEach(f=>fs.unlinkSync(f))}
