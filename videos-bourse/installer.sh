#!/bin/bash
# Prépare la machine (environ 3 minutes). Relançable sans risque.
set -e
O="${OUTILS:-/tmp/outils-video}"; mkdir -p "$O"; cd "$O"; export HF_HUB_DISABLE_XET=1
[ -x ve/bin/python ] || python3 -m venv ve
ve/bin/python -c "import pocket_tts,faster_whisper,num2words" 2>/dev/null || ve/bin/pip -q install pocket-tts==4.0.1 faster-whisper==1.2.1 num2words==0.5.14 "tokenizers<0.23" torch==2.16.0
[ -d node_modules/lucide-static ] || npm i --silent --no-audit --no-fund --prefix "$O" @napi-rs/canvas lucide-static@1.96.0
# oreille : réécoute la voix pour contrôler les mots et caler les sous-titres
[ -f oreille/model.bin ] || ve/bin/python -c "from huggingface_hub import snapshot_download as s;s('Systran/faster-whisper-small',local_dir='oreille')"
# voix : Pocket TTS de Kyutai (CC BY 4.0), voix « estelle » (CC0)
ve/bin/python -c "
from pocket_tts import TTSModel
m=TTSModel.load_model(language='french');m.get_state_for_audio_prompt('estelle')" 2>/dev/null
command -v ffmpeg >/dev/null || { echo "ffmpeg manque"; exit 1; }
[ -f /usr/share/fonts/opentype/inter/InterDisplay-Bold.otf ] || { apt-get -qq update && apt-get -qq install -y fonts-inter; } >/dev/null 2>&1 || { echo "police fonts-inter manque"; exit 1; }
echo "prêt : $O"
