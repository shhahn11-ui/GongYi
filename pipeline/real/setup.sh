#!/bin/bash
# 한 번만: 렌더러·음성·합성기 설치
set -e; cd "$(dirname "$0")"
pip install -q --break-system-packages bpy==5.3.1 sherpa-onnx==2.0.4 soundfile OpenEXR scipy numpy pillow opencv-python-headless
M=~/real_models; D=sherpa-onnx-supertonic-3-tts-int8-2026-05-11
if [ ! -d $M/$D ]; then mkdir -p $M; curl -sL -o $M/st.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$D.tar.bz2; tar xjf $M/st.tar.bz2 -C $M; rm $M/st.tar.bz2; fi
ls /usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc >/dev/null 2>&1 || (apt-get update -q && apt-get install -y -q fonts-noto-cjk fonts-noto-cjk-extra) >/dev/null 2>&1 || echo "WARN: Noto CJK 폰트 설치 필요"
gcc -O3 -march=native -ffast-math -shared -fPIC warp.c -o warp.so -lm
python3 -c "import bpy,OpenEXR,cv2,sherpa_onnx,soundfile,scipy" && which ffmpeg >/dev/null && echo "setup ok"
