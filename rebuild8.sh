#!/bin/bash
set -e
cd /workspace/ghaith
pkill -f "http.server" 2>/dev/null || true
sleep 1
rm -rf v8
python3 mkv8.py
python3 patch_v8.py
PORT=$(python3 -c 'import random;print(random.randint(8100,9400))')
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
SRV=$!
sleep 2
google-chrome-stable --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --run-all-compositor-stages-before-draw --virtual-time-budget=25000 --force-device-scale-factor=1 \
  --window-size=390,2400 --screenshot=shots/v8e-pdp-390.png \
  "http://127.0.0.1:$PORT/v8/#/product/set-grey" >/dev/null 2>&1 || true
python3 - <<'PY'
from PIL import Image
im = Image.open('shots/v8e-pdp-390.png')
print('pdp', im.size)
im.save('shots/v8e-pdp-390-s.png')
PY
kill "$SRV" 2>/dev/null || true
echo done
