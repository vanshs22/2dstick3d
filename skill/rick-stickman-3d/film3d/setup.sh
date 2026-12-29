#!/bin/bash
# Everything film.sh needs, on a machine that has nothing yet. Runs once (film.sh calls it), can be run again, stops with the name of what is missing.
#   needs already there: python3.11, python3, node + npm, ffmpeg, curl, network to PyPI, npm, Poly Haven, Hugging Face
#   STUDIO_HOME (default ~/.cache/film3d) holds the pythons, the voice and env.sh
set -e -o pipefail
H=${STUDIO_HOME:-$HOME/.cache/film3d}; F3D=$(cd "$(dirname "$0")" && pwd); SB=$F3D/../../rick-stickman-blender; KIT=$F3D/../../../experimental/mromi_style/kit; mkdir -p "$H"
trap 'echo "SETUP STOPPED at: $STEP"' ERR
for c in python3.11 python3 node npm ffmpeg curl; do STEP="$c is not installed"; command -v $c > /dev/null; done
STEP="python with bpy 4.2 (models)"; "$H/bpy/bin/python" -c "import bpy" 2> /dev/null || { python3.11 -m venv "$H/bpy"; "$H/bpy/bin/pip" install -q bpy==4.2.0 pillow; "$H/bpy/bin/python" -c "import bpy" 2> /dev/null || { STEP="system libraries of bpy (apt-get as root)"; apt-get install -y -q libxxf86vm1 libsm6 libice6 libgl1 libxi6 libxkbcommon0 libxfixes3 libxrender1 > /dev/null; "$H/bpy/bin/python" -c "import bpy"; }; }
STEP="python with embreex (light, gate, camera)"; "$H/geo/bin/python" -c "import embreex, scipy, numpy, PIL" 2> /dev/null || { python3 -m venv "$H/geo"; "$H/geo/bin/pip" install -q embreex scipy numpy pillow; }
STEP="python with earshot (sound effects, github.com/Leonxlnx/earshot, MIT). In a cloud session that may not reach it: attach that repository, then EARSHOT=<its folder> bash setup.sh"; "$H/sfx/bin/python" -c "import earshot" 2> /dev/null || { python3 -m venv "$H/sfx"; "$H/sfx/bin/pip" install -q "${EARSHOT:-git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05}"; }
STEP="numpy, pillow and piper for python3 (checks, voice)"; python3 -c "import numpy, PIL" 2> /dev/null && command -v piper > /dev/null || python3 -m pip install -q --break-system-packages numpy pillow piper-tts
STEP="faster-whisper (real word times for captions)"; python3 -c "import faster_whisper" 2> /dev/null || python3 -m pip install -q --break-system-packages faster-whisper "av<14"
STEP="packages of ricks-clips-check (measuring the film)"; python3 -c "import scipy, pandas" 2> /dev/null || python3 -m pip install -q --break-system-packages scipy pandas
STEP="voice model"; for f in en_US-ryan-high.onnx.json en_US-ryan-high.onnx; do [ -s "$H/$f" ] || { curl -sfL -o "$H/$f.part" "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/$f"; mv "$H/$f.part" "$H/$f"; }; done
STEP="npm packages of the character kit"; [ -d "$KIT/node_modules/three" ] || (cd "$KIT" && npm ci --silent --no-audit --no-fund)
STEP="playwright"; NODE_PATH=$(npm root -g) node -e "require('playwright')" 2> /dev/null || npm install -g --silent playwright
STEP="textures and sky pictures of the character kit (Poly Haven, CC0)"; python3 "$KIT/tools/fetch_pbr.py" "$KIT/public/pbr"
STEP="textures and models of Poly Haven (CC0)"; (cd "$SB" && python3 tools/cc0.py fetch | tail -1)
STEP="recorded sounds of OpenGameArt (CC0)"; (cd "$SB" && python3 tools/sfx_cc0.py | tail -1)
printf 'export BPY=${BPY:-%q} GEO=${GEO:-%q} SFX=${SFX:-%q} VOICE=${VOICE:-%q}\n' "$H/bpy/bin/python" "$H/geo/bin/python" "$H/sfx/bin/python" "$H/en_US-ryan-high.onnx" > "$H/env.sh"; echo "setup complete: $H/env.sh"
