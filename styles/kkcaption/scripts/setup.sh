#!/bin/bash
# setup.sh : one-time per machine/session. Installs Python deps and downloads the Satoshi fonts,
# the RVM matting model and the YuNet face model into styles/kkcaption/.cache (git-ignored).
set -e
K=$(cd "$(dirname "$0")/.." && pwd); C=$K/.cache; mkdir -p "$C/fonts" "$C/models"
python3 -c "import faster_whisper, onnxruntime, cv2, numpy, PIL; cv2.CascadeClassifier" 2>/dev/null || pip install -q faster-whisper onnxruntime "opencv-python-headless<5" numpy pillow  # OpenCV 5 dropped CascadeClassifier (faces2.py)
node -e "require('playwright')" 2>/dev/null || { echo "Node playwright + chromium are required (npm i playwright && npx playwright install chromium)"; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is required"; exit 1; }
if [ ! -s "$C/fonts/Satoshi-Black.ttf" ]; then
  curl -sSL "https://api.fontshare.com/v2/css?f[]=satoshi@500,700,900&display=swap" > "$C/fonts/satoshi.css"
  python3 - "$C/fonts" <<'P'
import re,sys,subprocess
d=sys.argv[1]; css=open(f"{d}/satoshi.css").read(); names={"500":"Medium","700":"Bold","900":"Black"}
for block in re.findall(r"@font-face\s*{[^}]*}",css):
    w=re.search(r"font-weight:\s*(\d+)",block).group(1); u=re.search(r"url\('?([^')]+\.ttf)'?\)",block).group(1)
    if w in names: subprocess.run(["curl","-sSL","-o",f"{d}/Satoshi-{names[w]}.ttf",("https:"+u) if u.startswith("//") else u],check=True)
P
fi
[ -s "$C/models/rvm_mobilenetv3_fp32.onnx" ] || curl -sSL -o "$C/models/rvm_mobilenetv3_fp32.onnx" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
[ -s "$C/models/yunet.onnx" ] || curl -sSL -o "$C/models/yunet.onnx" https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx
sed "s#__FONTDIR__#$C/fonts#g" "$K/assets/line.html.tpl" > "$C/line.html"
ls -la "$C/fonts" "$C/models"; echo "KKCaption setup OK"
