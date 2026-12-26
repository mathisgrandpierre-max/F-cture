"""deposer.py scripts/AAAA-MM-JJ dossier_des_mp4 [thème] [bilan.txt] : met la série dans l'appli, avec le bilan TikTok de la précédente.
Adresse et clé viennent des variables DEPOT_URL et DEPOT_CLE (jamais écrites dans ce dépôt public)."""
import json,sys,glob,os,subprocess,time,hashlib,urllib.request,urllib.parse,urllib.error
S,X=sys.argv[1].rstrip("/"),sys.argv[2];J=os.path.basename(S);U,K=os.environ["DEPOT_URL"],os.environ["DEPOT_CLE"]
def envoi(f,b):
    for i in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(U+"?f="+urllib.parse.quote(f,safe="/"),b,{"x-depot-cle":K,"content-type":"application/octet-stream"}),timeout=90).read().decode()
        except urllib.error.HTTPError as e:
            if e.code<500 or i==3:raise SystemExit("refusé %s : %s %s"%(f,e.code,e.read()[:200]))
        except OSError as e:
            if i==3:raise SystemExit("échec %s : %s"%(f,e))
        time.sleep(3*2**i)
L=[]
for s in sorted(glob.glob(S+"/*.json")):
    d=json.load(open(s,encoding="utf8"));n=os.path.basename(s)[:-5];m=X+"/"+n+".mp4"
    if not os.path.exists(m):print("absente :",n);continue
    os.makedirs(X+"/travail/"+n,exist_ok=True)
    if os.path.getsize(m)>14e6:  # copie légère pour l'appli (15 Mo au plus) ; l'original reste intact pour TikTok
        c=X+"/travail/"+n+"/appli.mp4";k=int(13e6*8/float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",m]))/1000)-100
        subprocess.run(["ffmpeg","-v","error","-y","-i",m,"-vf","scale=720:-2","-c:v","libx264","-preset","fast","-b:v","%dk"%min(k,1500),"-maxrate","%dk"%min(2*k,3000),"-bufsize","3000k","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-movflags","+faststart",c],check=True);m=c
    b=open(m,"rb").read();j=X+"/travail/"+n+"/une.jpg";subprocess.run(["ffmpeg","-v","error","-y","-ss","5.5" if d.get("format")=="histoire" else "1.3","-i",m,"-frames:v","1","-vf","scale=360:-2","-q:v","4",j],check=True)
    du=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",m]));k=d["fiche"]
    envoi(J+"/"+n+".mp4",b);envoi(J+"/"+n+".jpg",open(j,"rb").read());print("déposée :",n,flush=True)
    L.append({"n":n,"t":d["titre"],"l":d["legende"],"h":" ".join("#"+h.lstrip("#") for h in d["hashtags"]),"r":k["retenir"],"q":k["question"],"a":k["reponse"],"s":" ; ".join(d.get("sources",[])),"d":du,"v":hashlib.sha256(b).hexdigest()[:10]})
if not L:raise SystemExit("aucune vidéo")
print(envoi(J+"/nuit.json",json.dumps({"theme":sys.argv[3] if len(sys.argv)>3 else "","videos":L,"bilan":open(sys.argv[4],encoding="utf8").read().strip() if len(sys.argv)>4 else ""},ensure_ascii=False).encode()))
