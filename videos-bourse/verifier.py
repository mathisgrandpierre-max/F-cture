"""Contrôle un script avant fabrication. Usage : verifier.py dossier"""
import json,sys,glob,re,os
T={"accroche","texte","chiffre","barres","courbe","duel","liste","formule","parts","quiz","fin"};bad=0
INTERDIT=r"\b(ach[eè]te[sz]? (maintenant|vite|cette action)|vends vite|gains? garantis?|sans risque|devenir riche|argent facile|100 ?% s[uû]r|lien en bio|code promo|parrainage)\b"
vus={};D=os.path.dirname(os.path.abspath(__file__));OBJ={os.path.basename(x)[:-4] for x in glob.glob(D+"/objets/*.mp4")};ICO=os.environ.get("OUTILS","/tmp/outils-video")+"/node_modules/lucide-static/icons/"
EMOJI=re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scripts/*/*.json"))):
    d=json.load(open(f,encoding="utf8"));vus.setdefault(d["id"],[]).append(f)
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    E=[]
    try:d=json.load(open(f,encoding="utf8"))
    except Exception as e:print("✗",f,"JSON illisible :",e);bad=1;continue
    for k in("id","titre","objet","legende","hashtags","fiche","scenes"):
        if k not in d:E.append("champ manquant : "+k)
    S=d.get("scenes",[])
    if not 7<=len(S)<=11:E.append("il faut 7 à 11 scènes (%d)"%len(S))
    if S and(S[0].get("type")!="accroche" or S[-1].get("type")!="fin"):E.append("première scène « accroche », dernière « fin »")
    if len({s.get("type") for s in S})<6:E.append("moins de 6 types de scènes : varie")
    mots=0
    if d.get("objet") not in OBJ:E.append("objet inconnu : %s (choix : %s)"%(d.get("objet"),", ".join(sorted(OBJ))))
    if any(s.get("type")=="texte" for s in S) and not any(s.get("objet") for s in S):E.append("mets au moins une scène « texte » avec un objet 3D, différent de l'objet principal")
    if EMOJI.search(json.dumps(S,ensure_ascii=False)):E.append("pas d'emoji à l'image : utilise « icone » ou « objet »")
    for i,s in enumerate(S):
        t=s.get("type");n="scène %d (%s) : "%(i+1,t);say=s.get("say");L=say if isinstance(say,list) else [say]
        if t not in T:E.append(n+"type inconnu")
        if not say or not all(L):E.append(n+"say manque");continue
        mots+=sum(len(x.split()) for x in L)
        if any(len(x.split())>24 for x in L):E.append(n+"phrase de plus de 24 mots")
        I=s.get("items",[])
        if s.get("objet") and(s["objet"] not in OBJ or t!="texte"):E.append(n+"objet inconnu, ou scène autre que « texte »")
        for x in [s]+[i for i in I if isinstance(i,dict)]:
            if x.get("icone") and os.path.isdir(ICO) and not os.path.exists(ICO+x["icone"]+".svg"):E.append(n+"icône inconnue : "+x["icone"])
            if len(x.get("n",""))>22:E.append(n+"nom trop long : "+x["n"])
            if x is not s and len(x.get("t",""))>70:E.append(n+"texte d'item trop long : "+x["t"])
        if len(s.get("texte",""))>85:E.append(n+"texte trop long (85 caractères maximum)")
        if t in("barres","duel","liste","parts","quiz") and not I:E.append(n+"items manque")
        if t=="duel" and len(I)!=2:E.append(n+"2 items exactement")
        if t in("liste","barres") and not 2<=len(I)<=4:E.append(n+"2 à 4 items")
        if t=="quiz" and(len(I)!=3 or s.get("bonne") not in(0,1,2) or len(L)<2):E.append(n+"3 réponses, « bonne » 0-2, et la réponse dans une dernière phrase à part")
        if t=="formule" and not all(k in s for k in"abr"):E.append(n+"a, b et r requis")
        if t=="courbe" and len(s.get("points",[]))<5:E.append(n+"5 points minimum")
        if t=="chiffre" and not isinstance(s.get("valeur"),(int,float)):E.append(n+"valeur numérique requise")
        if len(s.get("titre",""))>46:E.append(n+"titre trop long")
    if not 95<=mots<=175:E.append("%d mots dits : vise 95 à 175"%mots)
    x=json.dumps(d,ensure_ascii=False);m=re.search(INTERDIT,x,re.I)
    if m:E.append("formulation interdite : "+m.group(0))
    if len(d.get("hashtags",[]))not in range(3,6):E.append("3 à 5 hashtags")
    if not all(k in d.get("fiche",{}) for k in("retenir","question","reponse")):E.append("fiche : retenir, question, reponse")
    if d.get("chiffres_reels") and not d.get("sources"):E.append("chiffres réels sans sources")
    if len(vus.get(d.get("id"),[]))>1 and not os.environ.get("REFAIRE"):E.append("sujet déjà fait : "+vus[d["id"]][0])
    print("✗" if E else "✓",os.path.basename(f),mots,"mots",*["\n    - "+e for e in E]);bad|=bool(E)
sys.exit(bad)
