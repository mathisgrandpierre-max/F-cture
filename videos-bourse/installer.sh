#!/bin/bash
# Prépare la machine (environ 1 minute). Relançable sans risque.
set -e
D="$(cd "$(dirname "$0")" && pwd)"; O="${OUTILS:-/tmp/outils-video}"; mkdir -p "$O"; cd "$O"
[ -x ve/bin/python ] || python3 -m venv ve
ve/bin/python -c "import piper,numpy" 2>/dev/null || ve/bin/pip -q install piper-tts==1.9.2 numpy
[ -d node_modules/@napi-rs/canvas ] || npm i --silent --no-audit --no-fund --prefix "$O" @napi-rs/canvas
R=https://huggingface.co/rhasspy/piper-voices/resolve/6f75de497640247e030d7607ac2a5fe335b6f8e9/fr/fr_FR/upmc/medium/fr_FR-upmc-medium.onnx
[ -f voix.onnx.json ] || curl -sfL -o voix.onnx.json "$R.json"
if ! echo "5fb1f33170653efe62f5d209d7c89743c5402e24e6010cb0b66cd39ec836e315  voix.onnx" | sha256sum -c --status 2>/dev/null; then curl -sfL -o voix.onnx "$R"; echo "5fb1f33170653efe62f5d209d7c89743c5402e24e6010cb0b66cd39ec836e315  voix.onnx" | sha256sum -c --status; fi
command -v ffmpeg >/dev/null || { echo "ffmpeg manque"; exit 1; }
echo "prêt : $O"
