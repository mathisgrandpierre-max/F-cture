#!/bin/bash
# fabriquer-histoire.sh histoires/NN-nom.json dossier_sortie [régions précises : ouest est sud nord ...]   (après installer.sh)
set -e
D="$(cd "$(dirname "$0")" && pwd)"; export OUTILS="${OUTILS:-/tmp/outils-video}"; P="$OUTILS/ve/bin/python"; S="$1"; b=$(basename "$1" .json); t="$2/travail/$b"; mkdir -p "$t"; shift 2
"$P" -c "import cv2" 2>/dev/null || "$OUTILS/ve/bin/pip" -q install opencv-python-headless
[ -d "$OUTILS/node_modules/@fontsource/caveat" ] || npm i --silent --no-audit --no-fund --prefix "$OUTILS" @fontsource/caveat @fontsource/barlow-condensed
[ -d "$OUTILS/carte/node_modules/world-atlas" ] || npm i --silent --no-audit --no-fund --prefix "$OUTILS/carte" world-atlas
"$P" "$D/preparer-carte.py" "$@"
"$P" "$D/son.py" "$S" "$t"; "$P" "$D/carte.py" "$S" "$t"
node "$D/histoire.mjs" "$S" "$t" planche; [ "$PLANCHES" = 1 ] && exit 0
node "$D/histoire.mjs" "$S" "$t"; mv "$t/video.mp4" "$t/../../$b.mp4"; ls -la "$t/../../$b.mp4"
