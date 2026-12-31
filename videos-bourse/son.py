"""script.json -> son.wav + temps.json (voix, musique, bruitages, minutage des mots)"""
import json,re,sys,wave,os,hashlib,pickle,warnings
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
MODELE=OREILLE=None;MOTEUR='pocket';TONS={}
def lettres(t):
    """texte réduit à ses lettres, nombres écrits en mots : sert à comparer le script et ce qui est vraiment dit"""
    t=t.lower().replace("%"," pour cent ").replace("€"," euros ").replace("$"," dollars ");t=re.sub(r"(\d)[ \u202f\u00a0](?=\d{3}(?!\d))",r"\1",t)
    t=re.sub(r"\d+(?:[.,]\d+)?",lambda m:" "+num2words(float(m[0].replace(",",".")) if re.search("[.,]",m[0]) else int(m[0]),lang="fr")+" ",t)
    return re.sub(r"[^a-z]","",unicodedata.normalize("NFD",t.replace("œ","oe")).encode("ascii","ignore").decode())
def ecouter(y):
    m=int(len(y)*16000/SR);z=np.interp(np.arange(m)*SR/16000,np.arange(len(y)),y).astype(np.float32)
    s,_=OREILLE.transcribe(z,language="fr",beam_size=3,word_timestamps=True,condition_on_previous_text=False);return [w for x in s for w in x.words]
def synthese(voix,tout):
    if MOTEUR!="qwen":return MODELE.generate_audio(voix,tout).numpy().astype(np.float64)
    w,sr=MODELE.generate_voice_clone(text=tout,language="French",voice_clone_prompt=voix,max_new_tokens=int(80+len(tout)*1.4));assert sr==SR;return np.asarray(w[0],np.float64)
def vie(y):
    """ampleur de la mélodie de la voix, en demi-tons : sert à garder la prise la plus vivante"""
    n=1200;Z=[];e=np.array([np.sum(y[i:i+n]**2) for i in range(0,len(y)-n,480)]);s=np.percentile(e,55)
    for k,i in enumerate(range(0,len(y)-n,480)):
        if e[k]>s:
            r=np.fft.irfft(np.abs(np.fft.rfft(y[i:i+n]*np.hanning(n),4096))**2)[:n];r=r/r[0]/(1-np.arange(n)/n*.95);j=70+int(np.argmax(r[70:320]))
            if r[j]>.55:Z.append(12*np.log2(SR/j))
    return float(np.subtract(*np.percentile(Z,[92,8]))) if len(Z)>8 else 0.
def dire(phrases,voix,graine,prises=1):
    """dit plusieurs phrases d'un seul élan, réécoute, recommence si besoin -> son, début et fin de chaque mot, fidélité"""
    parle=[oral(x) for x in phrases];tout=" ".join(parle);mieux=None;bons=0
    for essai in range(5 if prises>1 else 4):
        torch.manual_seed(graine+essai*101);y=synthese(voix,tout);y=y*(.8/max(.05,np.abs(y).max()))
        on=np.where(np.abs(y)>.015)[0];y=y[max(0,on[0]-500):on[-1]+1800];E=ecouter(y);H="";T=[]
        for w in E:
            k=lettres(w.word);H+=k;T+=[(w.start+(w.end-w.start)*i/len(k),w.start+(w.end-w.start)*(i+1)/len(k)) for i in range(len(k))]
        R=lettres(tout);sm=difflib.SequenceMatcher(None,R,H,autojunk=False);q=sm.ratio()
        note=(min(q,.95),vie(y)) if prises>1 else (q,0)
        if mieux is None or note>mieux[0]:mieux=(note,y,R,T,sm.get_matching_blocks(),"".join(w.word for w in E),q)
        bons+=q>=.93
        if bons>=prises:break
    _,y,R,T,B,entendu,q=mieux;L=len(y)/SR;X=[0.];Y=[0.]
    for a,b,n in B:
        if n>=2:
            for i in range(n):X+=[a+i,a+i+.98];Y+=[T[b+i][0],T[b+i][1]]
    X.append(len(R));Y.append(L);Y=list(np.maximum.accumulate(Y));f=lambda c:float(np.interp(c,X,Y));out=[];c=0
    for x in phrases:
        x=re.sub(r" (?=[?!:;%€$»=÷×])","\u00a0",x).replace("« ","«\u00a0");x=re.sub(r"(\d) (?=\d{3}(?!\d))","\\1\u00a0",x);m=[]
        for k in re.findall(r"(?:\{[^{}]*\}|[^ \n{}])+",x):n=len(lettres(oral(k)));m.append([vu(k),f(c+.01),f(c+max(n,.5)-.03)]);c+=n
        out.append(m)
    return y,out,q,entendu
HR=48000
def filtre(y,bas=0,haut=0,pente=2):
    """passe-haut « bas » et passe-bas « haut », en Hz"""
    n=len(y);N=1<<int(np.ceil(np.log2(n+HR//4)));Y=np.fft.rfft(y,N);f=np.fft.rfftfreq(N,1/HR)
    if haut:Y*=1/(1+(f/haut)**(2*pente))**.5
    if bas:Y*=1-1/(1+(f/bas)**(2*pente))**.5
    return np.fft.irfft(Y,N)[:n]
def conv(y,h):
    n=len(y)+len(h);N=1<<int(np.ceil(np.log2(n)));return np.fft.irfft(np.fft.rfft(y,N)*np.fft.rfft(h,N),N)[:len(y)]
def salle(y,duree=1.9,g=3):
    """réverbération stéréo"""
    n=int(duree*HR);r=np.random.default_rng(g);e=np.exp(-np.arange(n)/HR*6.2/duree)*np.minimum(1,np.arange(n)/HR/.012);o=[]
    for c in(0,1):h=filtre(r.standard_normal(n)*e,250,4200);o.append(conv(y[c],h/np.sqrt(np.sum(h*h))))
    return np.array(o)
def env(n,a,d):return np.minimum(np.arange(n)/HR/a,1)*np.exp(-np.arange(n)/HR/d)
def pose(y,s,t,pan=0):
    i=int(t*HR)
    if i<0 or i>=y.shape[1]:return
    m=min(s.shape[-1],y.shape[1]-i);y[0,i:i+m]+=s[...,:m]*np.sqrt((1-pan)/2);y[1,i:i+m]+=s[...,:m]*np.sqrt((1+pan)/2)
def hz(m):return 440*2**((m-69)/12)
def musique(D,g,deb,fin):
    """musique originale, fabriquée ici : nappe, basse, notes pincées et batterie douce. La batterie joue entre deb et fin."""
    r=np.random.default_rng(g);n=int((D+3)*HR);nap,bas,pin,bat=[np.zeros((2,n)) for _ in range(4)];pas=60/[96,100,104,92][g%4];ton=[-3,0,2,-5][(g//4)%4]
    # accords ouverts (mineur 9, majeur 7...), écrits note à note
    pr=[[(45,[57,60,64,71]),(41,[57,60,64,69]),(48,[55,60,64,71]),(43,[55,59,62,69])],[(41,[57,60,64,67]),(43,[55,59,62,69]),(45,[57,60,64,71]),(48,[55,59,64,67])],[(45,[57,60,64,67]),(40,[55,59,62,67]),(41,[57,60,64,69]),(43,[55,60,62,69])]][(g//16)%3]
    mes=4*pas;k=0;t=0;mot=[r.integers(0,4,16) for _ in range(2)];joue=[r.random(16)<.55 for _ in range(2)];tk=[]
    while t<D+1:
        b,A=pr[k%4];m=int((mes+1.2)*HR);x=np.arange(m)/HR;e=np.minimum(1,x/.9)*np.minimum(1,np.maximum(0,(mes+1.2-x)/1.2))
        for a in A:
            for c,(d,ph) in enumerate(((1.0025,0),(.9975,1.3))):
                f=hz(a+ton)*d;s=sum(np.sin(2*np.pi*f*h*x+ph*h)/h**1.7 for h in range(1,6));i=int(t*HR);q=min(m,n-i);nap[c,i:i+q]+=(s*e)[:q]*.05
        on=deb-.05<=t+mes*.5 and t<fin
        for u,l in((0,1.4),(1.5,.45),(2.5,1.2)):
            m=int(l*pas*HR);x=np.arange(m)/HR;f=hz(b-12+ton)
            if on:pose(bas,np.tanh(1.6*np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x))*np.minimum(1,x/.012)*np.minimum(1,(l*pas-x)/.06)*.17,t+u*pas)
        for u in range(16):
            if joue[k%2][u]:
                f=hz(A[mot[k%2][u]]+12+ton);m=int(.7*HR);x=np.arange(m)/HR;s=(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)*np.exp(-x/.05)+.18*np.sin(6*np.pi*f*x)*np.exp(-x/.03))*env(m,.004,.17);pose(pin,s*.06*(1 if u%4==0 else .7),t+u*pas/4,-.5 if u%2 else .5)
        for u in range(4):
            z=t+u*pas
            if not deb-.05<=z<fin:continue
            tk.append(z);m=int(.28*HR);x=np.arange(m)/HR;pose(bat,np.sin(2*np.pi*(48*x+4.2*(1-np.exp(-x/.028))))*env(m,.002,.085)*.42,z)
            m=int(.07*HR);pose(bat,filtre(r.standard_normal(m)*env(m,.004,.018),5500,11000)*.09,z+pas/2,.3)
            if u%2:m=int(.16*HR);pose(bat,filtre(r.standard_normal(m)*env(m,.001,.04),900,5200)*.13,z,-.1)
        t+=mes;k+=1
    nap=np.array([filtre(c,130,1500,1) for c in nap]);d=int(.75*pas*HR);ec=np.zeros_like(pin)
    for q in(1,2,3):ec[:,d*q:]+=pin[::(-1)**q,:-d*q]*.42**q
    pin=pin+ec;pompe=np.ones(n)
    for z in tk:
        i=int(z*HR);m=min(int(.3*HR),n-i)
        if i>=0 and m>0:pompe[i:i+m]=np.minimum(pompe[i:i+m],.55+.45*np.arange(m)/(.3*HR))
    y=(nap+bas)*pompe+pin+bat+salle(nap*.5+pin,2.4,g%99)*.5;return y[:,:int(D*HR)]
def piste(nom,D,S,force=1):
    """musique enregistrée (dossier musiques/), bouclée en fondu si besoin ; « tension » (0 à 1) de chaque scène règle sa force"""
    import subprocess
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),"musiques",nom);y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","2","-ar",str(HR),"-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).T.astype(np.float64)
    n=int(D*HR);q=3*HR;h=np.linspace(0,1,q)**.5
    while y.shape[1]<n:y=np.concatenate([y[:,:-q],y[:,-q:]*h[::-1]+y[:,:q]*h,y[:,q:]],1)
    y=y[:,:n];y=y*(.036*force/np.sqrt(np.mean(y**2)));x=[0];g=[S[0][1]]
    for a,b in S[1:]:x+=[a-.6,a+1.2];g+=[g[-1],b]
    return y*(.55+.75*np.interp(np.arange(n)/HR,x,g))
def bruit(nom):
    if nom=="pop":n=int(.12*HR);x=np.arange(n)/HR;return np.array([np.sin(2*np.pi*(190*x+3*(1-np.exp(-x/.01))))*env(n,.001,.022)*.13+filtre(np.random.default_rng(2).standard_normal(n)*env(n,.0005,.004),2500,9000)*.10]*2)
    if nom=="ding":
        n=int(1.6*HR);x=np.arange(n)/HR;y=sum(np.pad(sum(a*np.sin(2*np.pi*f*h*x)*np.exp(-x/(.42/h)) for h,a in((1,1),(2.01,.3),(3.98,.12)))*np.minimum(1,x/.003),(int(z*HR),0))[:n] for f,z in((659.3,0),(987.8,.09)))*.06;return np.array([y,y])+salle(np.array([y,y]),1.4)*.5
    if nom=="grave":n=int(2.6*HR);x=np.arange(n)/HR;y=np.sin(2*np.pi*(41*x+5*(1-np.exp(-x/.07))))*env(n,.004,.62)*.34;return np.array([y,y])+salle(np.array([y,y])*.6+filtre(np.random.default_rng(5).standard_normal(n)*env(n,.002,.05),120,900)*.16,2.2)*.8
    if nom=="tic":n=int(.06*HR);x=np.arange(n)/HR;return np.array([(np.sin(2*np.pi*820*x)+.4*np.sin(2*np.pi*2150*x))*env(n,.0008,.009)*.12]*2)
    # souffle de transition : bruit filtré qui traverse de gauche à droite
    n=int(.62*HR);x=np.linspace(0,1,n);z=np.random.default_rng(1).standard_normal(n);y=(filtre(z,180,700)*(1-x)*2.2+filtre(z,900,3800)*x)*np.where(x<.62,(x/.62)**2.4,((1-x)/.38)**1.6)*.12;return np.array([y*np.sqrt(1-x*.8),y*np.sqrt(.2+x*.8)])
def pulsation(D):
    n=int(D*HR);y=np.zeros((2,n));m=int(.5*HR);x=np.arange(m)/HR;c=np.sin(2*np.pi*(46*x+2.2*(1-np.exp(-x/.03))))*env(m,.004,.11)
    t=1.2
    while t<D-2:pose(y,c*.15,t);pose(y,c*.09,t+.34);t+=2.5
    return y
def monter(y):
    """voix 24 kHz -> 48 kHz, nettoyée et tenue comme en studio"""
    n=len(y);Y=np.fft.rfft(y);z=np.fft.irfft(np.concatenate([Y,np.zeros(n+1-len(Y))]),2*n)*2;z=filtre(z,75);z=z+filtre(z,2600,7500,1)*.28
    e=np.sqrt(np.maximum(1e-9,np.convolve(z*z,np.ones(1200)/1200,"same")));return z*np.clip((.11/np.maximum(e,.012))**.38,.6,1.7)
def eclat(y,cible=-13.5,maxi=6):
    """remonte la bande 2-5 kHz (celle qui fait ressortir les mots) jusqu'à la cible, et marque les attaques"""
    b=filtre(y,2000,5200,2);r=lambda a,z:(lambda F,f:np.sum(F[(f>a)&(f<z)]))(np.abs(np.fft.rfft(y))**2,np.fft.rfftfreq(len(y),1/HR))
    g=np.clip(cible-10*np.log10(r(2000,5000)/max(1e-9,r(150,1000))),0,maxi);y=y+b*(10**(g/20)-1)
    v=np.sqrt(np.maximum(1e-9,np.convolve(y*y,np.ones(384)/384,"same")));l=np.sqrt(np.maximum(1e-9,np.convolve(y*y,np.ones(5760)/5760,"same")))
    return y*filtre(np.clip((v/l)**.25,.85,1.22),0,40,1)
def egaliser(y):
    """volume constant : remonte les passages trop bas (pas de chuchotement), retient les trop forts, sans toucher aux silences"""
    e=np.sqrt(np.maximum(1e-9,filtre(y*y,0,2.5,1)));on=e>.12*np.percentile(e,95);c=np.percentile(e[on],60);g=np.where(on,np.clip((c/e)**.75,.55,2.6),1.)
    return y*np.clip(filtre(g-1,0,4,1)+1,.5,2.6)
def parler(d,gr,nomv):
    global MODELE,OREILLE,MOTEUR
    from faster_whisper import WhisperModel
    O=os.environ.get("OUTILS","/tmp/outils-video")
    if "/" in nomv:
        # narrateur inventé (Qwen3-TTS, Apache 2.0) : voix/<nom>.wav est l'échantillon, voix/<nom>.txt ce qu'il dit
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(int(os.environ.get("FILS","4")));MOTEUR="qwen";MODELE=Qwen3TTSModel.from_pretrained(O+"/qwen-Base",device_map="cpu",dtype=torch.bfloat16 if re.search("amx_bf16|avx512_bf16",open("/proc/cpuinfo").read()) else torch.float32);R=os.path.join(os.path.dirname(os.path.abspath(__file__)),nomv);voix=MODELE.create_voice_clone_prompt(ref_audio=R+".wav",ref_text=open(R+".txt",encoding="utf8").read().strip())
        # tons joués : même voix, un échantillon par émotion (voix/<nom>-<ton>.wav)
        for tn in sorted({x for s in d["scenes"] for x in s.get("ton",[])}):
            TONS[tn]=MODELE.create_voice_clone_prompt(ref_audio=R+"-"+tn+".wav",ref_text=open(R+"-"+tn+".txt",encoding="utf8").read().strip());TONS[tn][0].ref_spk_embedding=voix[0].ref_spk_embedding
    else:
        from pocket_tts import TTSModel
        torch.set_num_threads(1);MODELE=TTSModel.load_model(language="french");voix=MODELE.get_state_for_audio_prompt(nomv)
    OREILLE=WhisperModel(O+"/oreille",device="cpu",compute_type="int8",cpu_threads=1);bilan=[]
    P=[];S=[];t=.12;fx=[]
    for si,s in enumerate(d["scenes"]):
        deb=t;say=s["say"] if isinstance(s["say"],list) else [s["say"]];ph=[]
        if si:fx.append((deb-.12,"souffle"))
        blocs=[say[:-1],say[-1:]] if s["type"]=="quiz" and len(say)>1 else [say]
        tons=[None]*len(blocs)
        if s.get("ton"):
            blocs=[];tons=[]
            for x,k in zip(say,s["ton"]):
                if tons and tons[-1]==k:blocs[-1].append(x)
                else:blocs.append([x]);tons.append(k)
        for bi,bl in enumerate(blocs):
            tn=tons[bi]
            if tn and bi:t+={"choc":.42,"mystere":.3}.get(tn,.14)
            if tn=="choc":fx.append((t,"choc"))
            y,M,q,ent=dire(bl,TONS.get(tn,voix),gr+si*10+bi,2 if tn else 1);P.append((t,y));L=len(y)/SR;print("  scène %d : %.1f s de voix, %.0f %% fidèle"%(si+1,L,q*100),flush=True)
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
    return P,S,fx,t,bilan
def melanger(d,gr,dst,P,S,fx,t,bilan):
    fin=t+1.1+d.get("generique",0);N=int(fin*HR);v=np.zeros(N)
    # une émotion = un volume : on se penche pour le mystère, on lâche tout pour la révélation
    J=[k for q in d["scenes"] for i,k in enumerate(q.get("ton",[])) if i==0 or q["ton"][i-1]!=k];J=J if len(J)==len(P) else [None]*len(P)
    for (a,y),k in zip(P,J):y=monter(y*(.10/max(.01,np.sqrt(np.mean(y[np.abs(y)>.02]**2)))));y=eclat(y) if d.get("eclat") else y;y=egaliser(y) if d.get("stable") else y;y=y*{"mystere":.74,"complice":.9,"accroche":1.06,"choc":1.28}.get(k,1);i=int(a*HR);v[i:i+len(y)]+=y[:N-i]
    nf=int(fin*FPS);e=np.sqrt(np.maximum(0,filtre(v*v,0,12,1)));his=d.get("format")=="histoire";m=piste(d["musique"],fin,[(s["t"],q.get("tension",.5)) for s,q in zip(S,d["scenes"])],d.get("musique_force",1)) if d.get("musique") else (.62*musique(fin,gr,fin+9,fin) if his else .42*musique(fin,gr,S[1]["t"]+.12,S[-1]["t"]+.12))
    if his:
        # ton documentaire : pas de batterie, un coup grave à chaque chapitre et une pulsation lointaine
        m=m if d.get("musique") else m+pulsation(fin);[pose2(m,bruit("grave"),s["t"]) for s in S]
    # la musique s'efface sous la voix, la voix garde sa place au centre
    vide=np.ones(N)
    for a,b in fx:
        # la musique se coupe juste avant une révélation, puis un coup grave tombe avec la voix
        if b=="choc":i=int(max(0,a-.5)*HR);j=int(a*HR);vide[i:j]=.06;pose2(m,bruit("grave")*.8,a)
    vide=np.clip(filtre(vide-1,0,9,1)+1,0,1);duck=vide*(1-d.get("musique_retrait",.64)*np.clip(filtre(np.minimum(1,e*14),0,3,1),0,1));z=np.linspace(0,1,HR);m[:,:HR//2]*=z[::2];m[:,-HR:]*=z[::-1]
    mix=np.array([v,v])+m*duck+salle(np.array([v,v]),.5)*.035
    for a,b in fx:
        if b=="choc":continue
        pose2(mix,bruit(b),a-(.26 if b=="souffle" else 0))
    pic=np.abs(mix).max();mix=np.tanh(mix/pic*1.35)/np.tanh(1.35)*.89
    with wave.open(dst+"/son.wav","wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(HR);w.writeframes((mix.T*32767).astype("<i2").tobytes())
    for i,s in enumerate(S):s["fin"]=S[i+1]["t"] if i+1<len(S) else fin
    json.dump({"fin":fin,"images":nf,"scenes":S},open(dst+"/temps.json","w"),ensure_ascii=False);print("\n".join(["%s %.1f s"%(d["id"],fin)]+bilan))
    if os.environ.get("ANALYSE"):
        db=lambda q:20*np.log10(np.sqrt(np.mean(q**2))+1e-9);on=e>.03;print("  voix %.1f dB, musique sous la voix %.1f dB, musique seule %.1f dB"%(db(v[on]),db((m*duck)[:,on]),db((m*duck)[:,~on])))
def pose2(y,s,t):
    i=max(0,int(t*HR));m=min(s.shape[1],y.shape[1]-i)
    if m>0:y[:,i:i+m]+=s[:,:m]
def presser(V,k):
    """accélère la voix de k (1.1 = 10 %) sans changer sa hauteur, et recale tous les temps"""
    import subprocess
    P,S,fx,t,bilan=V;q=lambda v:[q(x) for x in v] if isinstance(v,list) else round(v/k,3) if isinstance(v,(int,float)) else v
    P=[(a/k,np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","atempo=%.3f"%k,"-f","f32le","-"],input=y.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64)) for a,y in P]
    S=[{**s,"t":s["t"]/k,"items":q(s["items"]),"phrases":[{"t":p["t"]/k,"d":p["d"]/k,"mots":[[m,q(a),q(b)] for m,a,b in p["mots"]]} for p in s["phrases"]]} for s in S]
    return P,S,[(a/k,b) for a,b in fx],t/k,bilan
def main(src,dst):
    d=json.load(open(src,encoding="utf8"));os.makedirs(dst,exist_ok=True);gr=int(hashlib.sha256(d["id"].encode()).hexdigest()[:6],16);nomv=d.get("voix") or os.environ.get("VOIX") or "estelle"
    # la voix, longue à faire, est gardée tant que le texte dit ne change pas
    cle=hashlib.sha256(json.dumps([d["id"],nomv,[[s["type"],s["say"],s.get("at"),len(s.get("items",[]))]+([s["ton"]] if s.get("ton") else []) for s in d["scenes"]]]).encode()).hexdigest();F=dst+"/voix.pkl"
    try:c,V=pickle.load(open(F,"rb"))
    except Exception:c=V=None
    if c!=cle:V=parler(d,gr,nomv);pickle.dump((cle,V),open(F,"wb"))
    if len(V[0])==len(V[1]):
        # l'oreille situe parfois trop tard le premier mot d'une scène : la voix, elle, commence dès le début du bloc
        for (a,_),q in zip(V[0],V[1]):
            p=q["phrases"][0];m=p["mots"][0];x=a+.03
            if x<m[1]<x+1.6:p["d"]+=p["t"]-x;p["t"]=x;m[1]=round(x,3)
    if d.get("debit"):V=presser(V,d["debit"])
    melanger(d,gr,dst,*V)
main(*sys.argv[1:3])
