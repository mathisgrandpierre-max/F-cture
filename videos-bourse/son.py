"""script.json -> son.wav + temps.json (voix, musique, bruitages, minutage des mots)"""
import json,re,sys,wave,os,hashlib,warnings
warnings.filterwarnings("ignore")
import numpy as np
from piper import PiperVoice,SynthesisConfig
SR=22050;FPS=30
def oral(t):
    t=re.sub(r"\{([^|{}]*)\|([^{}]*)\}",r"\2",t).replace("\u202f"," ").replace("\u00a0"," ")
    t=re.sub(r"(\d) (?=\d{3}(?!\d))",r"\1",t)
    for a,b in[(r"[−–](?=\s?\d)","moins "),(r"\+(?=\s?\d)","plus "),(r"\s?%"," pour cent"),(r"\s?Md\s?€"," milliards d'euros"),(r"\s?€"," euros"),(r"\s?\$"," dollars"),(r"\s?÷\s?"," divisé par "),(r"\s?×\s?"," fois "),(r"\s=\s"," égale "),(r"\bPER\b","P E R"),(r"\bETF\b","E T F"),(r"\bPEA\b","P E A"),(r"\bCTO\b","C T O"),(r"\bPIB\b","P I B"),(r"\bBCE\b","B C E"),(r"\bAMF\b","A M F"),(r"[«»\"*]","")]:t=re.sub(a,b,t)
    return re.sub(r"\s+"," ",t).strip()
def vu(t):return re.sub(r"\{([^|{}]*)\|([^{}]*)\}",r"\1",t)
def env(n,a,d):return np.minimum(np.arange(n)/SR/a,1)*np.exp(-np.arange(n)/SR/d)
def note(f,d,dec,forme=0):
    n=int(d*SR);t=np.arange(n)/SR;y=np.sin(2*np.pi*f*t)+(.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t) if forme else .15*np.sin(4*np.pi*f*t));return y*env(n,.008 if forme else .25,dec)
def musique(n,g):
    """musique d'ambiance fabriquée ici : aucun droit d'auteur"""
    r=np.random.default_rng(g);y=np.zeros(n+SR*6);base=[196.0,174.61,207.65,185.0][g%4];bpm=[92,98,104,88][(g//4)%4];b=60/bpm;pr=[[0,7,9,5],[0,5,9,7],[9,5,0,7]][(g//16)%3];k=0;t=0
    while t*SR<n:
        deg=pr[k%4];q=[0,3,7] if deg==9 else [0,4,7]
        for x in q:
            s=note(base/2*2**((deg+x)/12),4*b+1,3.0)*.10;i=int(t*SR);y[i:i+len(s)]+=s[:len(y)-i]
        s=note(base/4*2**(deg/12),2*b,.7)*.22
        for u in(0,2.5):
            i=int((t+u*b)*SR);y[i:i+len(s)]+=s[:max(0,len(y)-i)]
        for u in range(8):
            if r.random()<.72:
                s=note(base*2**((deg+q[r.integers(3)]+12*(r.random()<.3))/12),.6,.16,1)*.075;i=int((t+u*b/2)*SR);y[i:i+len(s)]+=s[:max(0,len(y)-i)]
        for u in range(4):
            m=int(.05*SR);s=r.standard_normal(m)*env(m,.001,.012)*.035;i=int((t+(u+.5)*b)*SR);y[i:i+m]+=s[:max(0,len(y)-i)]
        t+=4*b;k+=1
    return y[:n]
def bruit(nom):
    if nom=="pop":n=int(.09*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(420*t+2600*t*t))*env(n,.003,.03)*.22
    if nom=="ding":return (note(1046.5,.7,.18,1)+np.pad(note(1568,.6,.2,1),(int(.1*SR),0))[:int(.7*SR)])*.10
    if nom=="tic":n=int(.03*SR);return np.sin(2*np.pi*1500*np.arange(n)/SR)*env(n,.001,.008)*.12
    n=int(.35*SR);z=np.random.default_rng(1).standard_normal(n);z=np.convolve(z,np.ones(9)/9,"same");return z*np.sin(np.pi*np.arange(n)/n)**2*.16
def main(src,dst):
    d=json.load(open(src,encoding="utf8"));O=os.environ.get("OUTILS","/tmp/outils-video");V=PiperVoice.load(O+"/voix.onnx",config_path=O+"/voix.onnx.json");sid=0 if d.get("voix")=="jessica" else 1
    P=[];S=[];t=.12;fx=[]
    for si,s in enumerate(d["scenes"]):
        deb=t;say=s["say"] if isinstance(s["say"],list) else [s["say"]];ph=[]
        if si:fx.append((deb-.12,"souffle"))
        for x in say:
            y=np.concatenate([np.concatenate([c.audio_float_array,np.zeros(int(.13*SR))]) for c in V.synthesize(oral(x),syn_config=SynthesisConfig(speaker_id=sid,length_scale=d.get("rythme",.98),noise_scale=.5,noise_w_scale=.333))])
            on=np.where(np.abs(y)>.012)[0];y=y[max(0,on[0]-300):on[-1]+900];P.append((t,y));L=len(y)/SR
            # minutage des mots : proportionnel à la longueur prononcée
            x=re.sub(r" (?=[?!:;%€$»=÷×])","\u00a0",x).replace("« ","«\u00a0");x=re.sub(r"(\d) (?=\d{3}(?!\d))","\\1\u00a0",x);W=re.findall(r"(?:\{[^{}]*\}|[^ \n{}])+",x);w=[max(2,len(re.sub(r"\d","xxxx",oral(k))))+(5 if re.search(r"[.!?:,]$",k) else 0) for k in W];c=np.cumsum([0]+w)/sum(w)*L
            ph.append({"t":t,"d":L,"mots":[[vu(k),round(t+c[i],3),round(t+c[i+1],3)] for i,k in enumerate(W)]});t+=L+.10
        if s["type"]=="quiz":
            # 3 secondes pour réfléchir, avant la dernière phrase (la réponse)
            z=ph[-1];pause=3.0
            for k in range(3):fx.append((z["t"]+k,"tic"))
            P[-1]=(P[-1][0]+pause,P[-1][1]);z["t"]+=pause;z["mots"]=[[a,round(b+pause,3),round(c+pause,3)] for a,b,c in z["mots"]];t+=pause;fx.append((z["t"],"ding"))
        n=len(s.get("items",[])) or (3 if s["type"]=="formule" else 0);m=len(ph);at=s.get("at")
        if n and s["type"]!="quiz":
            if not at:at=[max(0,m-n+i) for i in range(n)] if m>=n else None
            it=[ph[min(a,m-1)]["t"]+.05 for a in at] if at else [deb+.25+(t-deb)*.7*i/n for i in range(n)]
            for i in range(1,n):it[i]=max(it[i],it[i-1]+.22)
            fx+=[(x,"pop") for x in it]
        else:it=[]
        t+=.22;S.append({"t":deb-.12 if si else 0,"phrases":ph,"items":it})
    fin=t+.9;N=int(fin*SR);v=np.zeros(N)
    for a,y in P:i=int(a*SR);v[i:i+len(y)]+=y[:N-i]*(.80/max(.05,np.abs(y).max()))
    e=np.sqrt(np.convolve(v*v,np.ones(441)/441,"same"));nf=int(fin*FPS);amp=[round(float(min(1,e[min(N-1,int(i/FPS*SR))]*5)),2) for i in range(nf)]
    g=int(hashlib.sha256(d["id"].encode()).hexdigest()[:6],16);m=musique(N,g);duck=1-.62*np.convolve(np.minimum(1,e*8),np.ones(4000)/4000,"same");m*=duck*.85
    m[:SR//2]*=np.linspace(0,1,SR//2);m[-SR:]*=np.linspace(1,0,SR);mix=v+m
    for a,b in fx:
        s=bruit(b);i=max(0,int(a*SR));mix[i:i+len(s)]+=s[:N-i]
    mix*=.89/np.abs(mix).max();os.makedirs(dst,exist_ok=True)
    with wave.open(dst+"/son.wav","wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype("<i2").tobytes())
    for i,s in enumerate(S):s["fin"]=S[i+1]["t"] if i+1<len(S) else fin
    json.dump({"fin":fin,"images":nf,"amp":amp,"scenes":S},open(dst+"/temps.json","w"),ensure_ascii=False);print(d["id"],"%.1f s"%fin)
main(*sys.argv[1:3])
