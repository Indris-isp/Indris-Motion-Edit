#!/bin/bash
# One-time setup for a fresh container. Safe to re-run.
set -e
K="$(cd "$(dirname "$0")/.." && pwd)"
python3 -c "import mediapipe" 2>/dev/null || pip install -q mediapipe
python3 -c "import faster_whisper" 2>/dev/null || pip install -q faster-whisper
python3 -c "import cv2, PIL, numpy" 2>/dev/null || pip install -q opencv-python-headless pillow numpy
ldconfig -p | grep -q libEGL.so.1 || apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1 || true   # mediapipe tasks need libEGL
# Whisper weights: the hub's xet CDN can be blocked by the session proxy; plain downloads work
HF_HUB_DISABLE_XET=1 python3 -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-large-v3')" >/dev/null 2>&1 || true
[ -f "$K/assets/multiclass.tflite" ] || curl -sfL -o "$K/assets/multiclass.tflite" \
  https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
if [ ! -f /usr/share/fonts/opentype/inter/Inter-Medium.otf ] && [ ! -f "$K/assets/fonts/Inter-Medium.otf" ]; then
  (apt-get install -y -q fonts-inter >/dev/null 2>&1) || {
    mkdir -p "$K/assets/fonts"; tmp=$(mktemp -d)
    curl -sfL -o "$tmp/inter.zip" https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip
    (cd "$tmp" && unzip -q inter.zip)
    for w in Regular Medium SemiBold Bold; do find "$tmp" -name "Inter-$w.otf" -path "*extras/otf*" -exec cp {} "$K/assets/fonts/" \; ; done
    rm -rf "$tmp"; }
fi
ls "$K/assets"; echo "setup ok"
