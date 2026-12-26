#!/bin/bash
# fabriquer-histoire.sh histoires/NN-nom.json dossier_sortie [régions précises : ouest est sud nord ...]   (après installer.sh)
set -e
D="$(cd "$(dirname "$0")" && pwd)"; export OUTILS="${OUTILS:-/tmp/outils-video}"; P="$OUTILS/ve/bin/python"; S="$1"; b=$(basename "$1" .json); t="$2/travail/$b"; mkdir -p "$t"; shift 2
"$P" -c "import cv2" 2>/dev/null || "$OUTILS/ve/bin/pip" -q install opencv-python-headless
[ -d "$OUTILS/node_modules/@fontsource/rajdhani" ] || npm i --silent --no-audit --no-fund --prefix "$OUTILS" @fontsource/rajdhani
Q="$OUTILS/vq/bin/python"   # narrateur Qwen3-TTS (Apache 2.0) : environnement à part, il réutilise les bibliothèques de ve
[ -x "$Q" ] || { python3 -m venv "$OUTILS/vq"; ls -d "$OUTILS"/ve/lib/python*/site-packages > "$(ls -d "$OUTILS"/vq/lib/python*/site-packages)/z-commun.pth"; "$OUTILS/vq/bin/pip" -q install qwen-tts==0.1.1; }
[ -f "$OUTILS/qwen-Base/model.safetensors" ] || HF_HUB_DISABLE_XET=1 "$Q" -c "from huggingface_hub import snapshot_download as s;s('Qwen/Qwen3-TTS-12Hz-1.7B-Base',local_dir='$OUTILS/qwen-Base')"
[ -d "$OUTILS/carte/node_modules/world-atlas" ] || npm i --silent --no-audit --no-fund --prefix "$OUTILS/carte" world-atlas
"$P" "$D/preparer-carte.py" "$@"
"$Q" "$D/son.py" "$S" "$t"; "$P" "$D/carte.py" "$S" "$t"
node "$D/histoire.mjs" "$S" "$t" planche; [ "$PLANCHES" = 1 ] && exit 0
node "$D/histoire.mjs" "$S" "$t"; mv "$t/video.mp4" "$t/../../$b.mp4"; ls -la "$t/../../$b.mp4"
