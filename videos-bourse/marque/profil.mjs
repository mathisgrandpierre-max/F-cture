// photo de profil Déclic Bourse : un bouton « marche » dont la barre est une courbe qui monte
import {createRequire} from 'module';const {chromium}=createRequire('/')('playwright');
const pt=(r,a)=>[540+r*Math.sin(a*Math.PI/180),540-r*Math.cos(a*Math.PI/180)].map(v=>v.toFixed(1)).join(' ');
const arc=(r,a,b)=>`M${pt(r,a)}A${r} ${r} 0 ${b-a>180?1:0} 1 ${pt(r,b)}`;
let d='';for(let a=0;a<360;a+=7.5)d+=`M${pt(462,a)}L${pt(a%30?478:490,a)}`;
const fl='M322 700L462 560L556 650L785 300',tete='M640 332L785 300L812 446';
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080"><defs>
<radialGradient id="f"><stop offset="0" stop-color="#0e4a78"/><stop offset=".5" stop-color="#072544"/><stop offset="1" stop-color="#020a17"/></radialGradient>
<linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6f8ff"/><stop offset="1" stop-color="#35b9ee"/></linearGradient>
<linearGradient id="o" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#ffb52e"/><stop offset="1" stop-color="#ffeaa3"/></linearGradient>
<filter id="g" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter></defs>
<rect width="1080" height="1080" fill="url(#f)"/>
<path d="${d}" stroke="#4fc9f5" stroke-width="5" opacity=".45"/>
<g fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="${arc(352,84,374)}" stroke="#2fc4ff" stroke-width="74" filter="url(#g)" opacity=".75"/>
<path d="${arc(352,84,374)}" stroke="url(#c)" stroke-width="58"/>
<g transform="translate(-4 0)"><path d="${fl}${tete}" stroke="#ff9d1c" stroke-width="80" filter="url(#g)" opacity=".6"/>
<path d="${fl}${tete}" stroke="url(#o)" stroke-width="58"/></g></g></svg>`;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1080}});
await p.setContent(`<style>*{margin:0}</style>${svg}`);await p.screenshot({path:'photo-de-profil.png'});
const u='data:image/png;base64,'+(await import('fs')).readFileSync('photo-de-profil.png','base64');
await p.setContent(`<body style="margin:0;background:#fff;display:flex;gap:40px;align-items:center;padding:40px">${[560,200,96,48].map(s=>`<img src="${u}" style="width:${s}px;border-radius:50%">`).join('')}`);await p.screenshot({path:process.argv[2],clip:{x:0,y:220,width:1080,height:640}});await b.close();
