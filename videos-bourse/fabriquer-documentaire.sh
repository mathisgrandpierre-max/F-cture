#!/bin/bash
# fabriquer-documentaire.sh documentaires/NN-nom.json dossier_sortie   (PLANCHES=1 : s'arrête à l'image de contrôle)
set -e
D="$(cd "$(dirname "$0")" && pwd)"; export OUTILS="${OUTILS:-/tmp/outils-video}"; b=$(basename "$1" .json); t="$2/travail/$b"; mkdir -p "$t"
Q="$OUTILS/vq/bin/python"
[ -x "$Q" ] || { python3 -m venv "$OUTILS/vq"; ls -d "$OUTILS"/ve/lib/python*/site-packages > "$(ls -d "$OUTILS"/vq/lib/python*/site-packages)/z-commun.pth"; "$OUTILS/vq/bin/pip" -q install qwen-tts==0.1.1; }
[ -f "$OUTILS/qwen-Base/model.safetensors" ] || HF_HUB_DISABLE_XET=1 "$Q" -c "from huggingface_hub import snapshot_download as s;s('Qwen/Qwen3-TTS-12Hz-1.7B-Base',local_dir='$OUTILS/qwen-Base')"
"$Q" "$D/son.py" "$1" "$t"; "$Q" "$D/documentaire-son.py" "$1" "$t"
node "$D/documentaire.mjs" "$1" "$t" planche; [ "$PLANCHES" = 1 ] && exit 0
node "$D/documentaire.mjs" "$1" "$t" video; mv "$t/video.mp4" "$2/$b.mp4"; ls -la "$2/$b.mp4"
