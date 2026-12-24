#!/bin/bash
# fabriquer.sh scripts/AAAA-MM-JJ dossier_sortie   ->   vidéos MP4 + planches de contrôle + LEGENDES.txt
D="$(cd "$(dirname "$0")" && pwd)"; export OUTILS="${OUTILS:-/tmp/outils-video}"; S="$1"; X="$2"; mkdir -p "$X/travail"
"$OUTILS/ve/bin/python" "$D/verifier.py" "$S" || { echo "Corrige les scripts d'abord."; exit 1; }
un(){ b=$(basename "$1" .json); t="$2/travail/$b"; { { [ "$t/temps.json" -nt "$1" ] && [ "$t/temps.json" -nt "$3/son.py" ]; } || "$OUTILS/ve/bin/python" "$3/son.py" "$1" "$t"; } && node "$3/image.mjs" "$1" "$t" planche && { [ "$PLANCHES" = 1 ] || { node "$3/image.mjs" "$1" "$t" && mv "$t/video.mp4" "$2/$b.mp4"; }; } || echo "ÉCHEC $b"; }
export -f un; ls "$S"/*.json | xargs -P 3 -I{} bash -c 'un "$@"' _ {} "$X" "$D"
python3 - "$S" "$X" <<'P'
import json,sys,glob,os
o=["LÉGENDES À COPIER-COLLER DANS TIKTOK\nAvant de poster : active « Contenu généré par IA » (voix de synthèse).\n"];q=["FICHE DE RÉVISION : réponds à voix haute AVANT de lire la réponse. Si tu bloques, ne poste pas encore cette vidéo.\n"]
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    d=json.load(open(f));n=os.path.basename(f)[:-5];o.append("▶ %s.mp4\n%s\n%s\nVoix de synthèse : Kyutai Pocket TTS (CC BY 4.0)\n"%(n,d["legende"]," ".join("#"+h.lstrip("#") for h in d["hashtags"])))
    k=d["fiche"];q.append("%s\nÀ retenir : %s\nQuestion : %s\nRéponse : %s%s\n"%(d["titre"],k["retenir"],k["question"],k["reponse"],"\nSources : "+" ; ".join(d["sources"]) if d.get("sources") else ""))
open(sys.argv[2]+"/LEGENDES.txt","w").write("\n".join(o));open(sys.argv[2]+"/FICHE.txt","w").write("\n".join(q))
P
ls -la "$X"/*.mp4 2>/dev/null | awk '{print $5,$9}'
