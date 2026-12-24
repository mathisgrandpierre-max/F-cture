"""script.json -> son.wav + temps.json (voix, musique, bruitages, minutage des mots)"""
import json,re,sys,wave,os,hashlib,warnings
warnings.filterwarnings("ignore")
import numpy as np
import torch,difflib,unicodedata
from num2words import num2words
SR=24000;FPS=30
def oral(t):
    t=re.sub(r"\{([^|{}]*)\|([^{}]*)\}",r"\2",t).replace("\u202f"," ").replace("\u00a0"," ")
    t=re.sub(r"(\d) (?=\d{3}(?!\d))",r"\1",t)
    for a,b in[(r"[−–](?=\s?\d)","moins "),(r"\+(?=\s?\d)","plus "),(r"\s?%"," pour cent"),(r"\s?Md\s?€"," milliards d'euros"),(r"\s?€"," euros"),(r"\s?\$"," dollars"),(r"\s?÷\s?"," divisé par "),(r"\s?×\s?"," fois "),(r"\s=\s"," égale "),(r"\bPER\b","P E R"),(r"\bETF\b","E T F"),(r"\bPEA\b","P E A"),(r"\bCTO\b","C T O"),(r"\bPIB\b","P I B"),(r"\bBCE\b","B C E"),(r"\bAMF\b","A M F"),(r"[«»\"*]","")]:t=re.sub(a,b,t)
    t=re.sub(r"\bCAC\b","cac",t);t=re.sub(r"\d+(?:[.,]\d+)?",lambda m:num2words(float(m[0].replace(",",".")) if re.search("[.,]",m[0]) else int(m[0]),lang="fr"),t);t=re.sub(r"\b(un|une)-?(?=(million|milliard))",r"\1 ",t)
    t=re.sub(r"(million|milliard)(s?) euros",r"\1\2 d'euros",t)
    return re.sub(r"\s+"," ",t).strip()
def vu(t):return re.sub(r"\{([^|{}]*)\|([^{}]*)\}",r"\1",t)
MODELE=OREILLE=None
def lettres(t):
    """texte réduit à ses lettres, nombres écrits en mots : sert à comparer le script et ce qui est vraiment dit"""
    t=t.lower().replace("%"," pour cent ").replace("€"," euros ").replace("$"," dollars ");t=re.sub(r"(\d)[ \u202f\u00a0](?=\d{3}(?!\d))",r"\1",t)
    t=re.sub(r"\d+(?:[.,]\d+)?",lambda m:" "+num2words(float(m[0].replace(",",".")) if re.search("[.,]",m[0]) else int(m[0]),lang="fr")+" ",t)
    return re.sub(r"[^a-z]","",unicodedata.normalize("NFD",t.replace("œ","oe")).encode("ascii","ignore").decode())
def ecouter(y):
    m=int(len(y)*16000/SR);z=np.interp(np.arange(m)*SR/16000,np.arange(len(y)),y).astype(np.float32)
    s,_=OREILLE.transcribe(z,language="fr",beam_size=3,word_timestamps=True,condition_on_previous_text=False);return [w for x in s for w in x.words]
def dire(phrases,voix,graine):
    """dit plusieurs phrases d'un seul élan, réécoute, recommence si besoin -> son, début et fin de chaque mot, fidélité"""
    parle=[oral(x) for x in phrases];tout=" ".join(parle);mieux=None
    for essai in range(4):
        torch.manual_seed(graine+essai*101);y=MODELE.generate_audio(voix,tout).numpy().astype(np.float64);y=y*(.8/max(.05,np.abs(y).max()))
        on=np.where(np.abs(y)>.015)[0];y=y[max(0,on[0]-500):on[-1]+1800];E=ecouter(y);H="";T=[]
        for w in E:
            k=lettres(w.word);H+=k;T+=[(w.start+(w.end-w.start)*i/len(k),w.start+(w.end-w.start)*(i+1)/len(k)) for i in range(len(k))]
        R=lettres(tout);sm=difflib.SequenceMatcher(None,R,H,autojunk=False);q=sm.ratio()
        if mieux is None or q>mieux[0]:mieux=(q,y,R,T,sm.get_matching_blocks(),"".join(w.word for w in E))
        if q>=.93:break
    q,y,R,T,B,entendu=mieux;L=len(y)/SR;X=[0.];Y=[0.]
    for a,b,n in B:
        if n>=2:
            for i in range(n):X+=[a+i,a+i+.98];Y+=[T[b+i][0],T[b+i][1]]
    X.append(len(R));Y.append(L);Y=list(np.maximum.accumulate(Y));f=lambda c:float(np.interp(c,X,Y));out=[];c=0
    for x in phrases:
        x=re.sub(r" (?=[?!:;%€$»=÷×])","\u00a0",x).replace("« ","«\u00a0");x=re.sub(r"(\d) (?=\d{3}(?!\d))","\\1\u00a0",x);m=[]
        for k in re.findall(r"(?:\{[^{}]*\}|[^ \n{}])+",x):n=len(lettres(oral(k)));m.append([vu(k),f(c+.01),f(c+max(n,.5)-.03)]);c+=n
        out.append(m)
    return y,out,q,entendu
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
    global MODELE,OREILLE
    from pocket_tts import TTSModel
    from faster_whisper import WhisperModel
    torch.set_num_threads(1);d=json.load(open(src,encoding="utf8"));O=os.environ.get("OUTILS","/tmp/outils-video");MODELE=TTSModel.load_model(language="french");OREILLE=WhisperModel(O+"/oreille",device="cpu",compute_type="int8",cpu_threads=1)
    voix=MODELE.get_state_for_audio_prompt(d.get("voix") or os.environ.get("VOIX") or "estelle");gr=int(hashlib.sha256(d["id"].encode()).hexdigest()[:6],16);bilan=[]
    P=[];S=[];t=.12;fx=[]
    for si,s in enumerate(d["scenes"]):
        deb=t;say=s["say"] if isinstance(s["say"],list) else [s["say"]];ph=[]
        if si:fx.append((deb-.12,"souffle"))
        blocs=[say[:-1],say[-1:]] if s["type"]=="quiz" and len(say)>1 else [say]
        for bi,bl in enumerate(blocs):
            y,M,q,ent=dire(bl,voix,gr+si*10+bi);P.append((t,y));L=len(y)/SR
            if q<.93:bilan.append("  %s scène %d : %.0f %% fidèle, entendu « %s »"%(d["id"],si+1,q*100,ent.strip()))
            for i,m in enumerate(M):ph.append({"t":t+m[0][1],"d":m[-1][2]-m[0][1],"mots":[[k,round(t+u,3),round(t+max(v,u+.05),3)] for k,u,v in m]})
            t+=L+.12
        if s["type"]=="quiz":
            # 3 secondes pour réfléchir, avant la dernière phrase (la réponse)
            z=ph[-1];z["t"]=P[-1][0];pause=3.0
            for k in range(3):fx.append((z["t"]+k,"tic"))
            P[-1]=(P[-1][0]+pause,P[-1][1]);z["t"]+=pause;z["mots"]=[[a,round(b+pause,3),round(c+pause,3)] for a,b,c in z["mots"]];t+=pause;fx.append((z["t"],"ding"))
        n=len(s.get("items",[])) or (3 if s["type"]=="formule" else 0);m=len(ph);at=s.get("at")
        if n and s["type"]!="quiz":
            if not at:at=[max(0,m-n+i) for i in range(n)] if m>=n else None
            it=[ph[min(a,m-1)]["t"]+.05 for a in at] if at else [deb+.25+(t-deb)*.7*i/n for i in range(n)]
            for i in range(1,n):it[i]=max(it[i],it[i-1]+.22)
            fx+=[(x,"pop") for x in it]
        else:it=[]
        t+=.34;S.append({"t":deb-.12 if si else 0,"phrases":ph,"items":it})
    fin=t+.9;N=int(fin*SR);v=np.zeros(N)
    for a,y in P:i=int(a*SR);v[i:i+len(y)]+=y[:N-i]*(.10/max(.01,np.sqrt(np.mean(y[np.abs(y)>.02]**2))))
    e=np.sqrt(np.convolve(v*v,np.ones(441)/441,"same"));nf=int(fin*FPS);amp=[round(float(min(1,e[min(N-1,int(i/FPS*SR))]*5)),2) for i in range(nf)]
    g=int(hashlib.sha256(d["id"].encode()).hexdigest()[:6],16);m=musique(N,g);duck=1-.62*np.convolve(np.minimum(1,e*8),np.ones(4000)/4000,"same");m*=duck*.85
    m[:SR//2]*=np.linspace(0,1,SR//2);m[-SR:]*=np.linspace(1,0,SR);mix=v+m
    for a,b in fx:
        s=bruit(b);i=max(0,int(a*SR));mix[i:i+len(s)]+=s[:N-i]
    mix*=.89/np.abs(mix).max();os.makedirs(dst,exist_ok=True)
    with wave.open(dst+"/son.wav","wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype("<i2").tobytes())
    for i,s in enumerate(S):s["fin"]=S[i+1]["t"] if i+1<len(S) else fin
    json.dump({"fin":fin,"images":nf,"amp":amp,"scenes":S},open(dst+"/temps.json","w"),ensure_ascii=False);print("\n".join(["%s %.1f s"%(d["id"],fin)]+bilan))
main(*sys.argv[1:3])
