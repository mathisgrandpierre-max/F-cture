"""Contrôle un script avant fabrication. Usage : verifier.py dossier"""
import json,sys,glob,re,os
T={"accroche","texte","chiffre","barres","courbe","duel","liste","formule","parts","quiz","fin"};bad=0
INTERDIT=r"\b(ach[eè]te[sz]? (maintenant|vite|cette action)|vends vite|gains? garantis?|sans risque|devenir riche|argent facile|100 ?% s[uû]r|lien en bio|code promo|parrainage)\b"
vus={}
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scripts/*/*.json"))):
    d=json.load(open(f,encoding="utf8"));vus.setdefault(d["id"],[]).append(f)
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    E=[]
    try:d=json.load(open(f,encoding="utf8"))
    except Exception as e:print("✗",f,"JSON illisible :",e);bad=1;continue
    for k in("id","titre","couleur","legende","hashtags","fiche","scenes"):
        if k not in d:E.append("champ manquant : "+k)
    S=d.get("scenes",[])
    if not 7<=len(S)<=11:E.append("il faut 7 à 11 scènes (%d)"%len(S))
    if S and(S[0].get("type")!="accroche" or S[-1].get("type")!="fin"):E.append("première scène « accroche », dernière « fin »")
    if len({s.get("type") for s in S})<6:E.append("moins de 6 types de scènes : varie")
    mots=0
    for i,s in enumerate(S):
        t=s.get("type");n="scène %d (%s) : "%(i+1,t);say=s.get("say");L=say if isinstance(say,list) else [say]
        if t not in T:E.append(n+"type inconnu")
        if not say or not all(L):E.append(n+"say manque");continue
        mots+=sum(len(x.split()) for x in L)
        if any(len(x.split())>24 for x in L):E.append(n+"phrase de plus de 24 mots")
        I=s.get("items",[])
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
