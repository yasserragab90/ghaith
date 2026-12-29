import json, base64, io
import numpy as np
from PIL import Image, ImageFilter

BG = np.array([242, 238, 226], dtype=np.float32)
TW, TH = 4, 5

def bbox(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    d = np.abs(a - BG).sum(axis=2)
    col = (d > 16).sum(axis=0)
    row = (d > 16).sum(axis=1)
    def span(v, n):
        thr = max(4.0, v.max() * 0.06)
        idx = np.where(v > thr)[0]
        if len(idx) == 0:
            return 0, n - 1
        return int(idx[0]), int(idx[-1])
    x0, x1 = span(col, im.width)
    y0, y1 = span(row, im.height)
    return x0, y0, x1, y1

def treat(uri, out_w=900, out_h=1125):
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGB')
    x0, y0, x1, y1 = bbox(im)
    padx = int((x1 - x0) * 0.12) + 8
    pady = int((y1 - y0) * 0.12) + 8
    im = im.crop((max(0, x0 - padx), max(0, y0 - pady),
                  min(im.width, x1 + padx), min(im.height, y1 + pady)))
    w, h = im.size
    if w / h > TW / TH:
        nh = int(w * TH / TW)
        canvas = Image.new('RGB', (w, nh), tuple(BG.astype(int)))
        canvas.paste(im, (0, (nh - h) // 2))
    else:
        nw = int(h * TW / TH)
        canvas = Image.new('RGB', (nw, h), tuple(BG.astype(int)))
        canvas.paste(im, ((nw - w) // 2, 0))
    im = canvas.resize((out_w, out_h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    corner = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), axis=0)
    gain = np.clip(BG / np.maximum(corner, 1.0), 0.90, 1.10)
    a = np.clip(a * gain, 0, 255)
    d = np.abs(a - np.array([243, 238, 226], dtype=np.float32)).sum(axis=2)
    a[d < 7] = np.array([243, 238, 226], dtype=np.float32)
    a = a.astype(np.uint8)
    oi = Image.fromarray(a).filter(ImageFilter.UnsharpMask(radius=1.2, percent=42, threshold=3))
    buf = io.BytesIO()
    oi.save(buf, 'JPEG', quality=86, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()

src = json.load(open('art-v3.json'))
out = {}
for k, v in src.items():
    out[k] = {'flat': treat(v['flat']), 'alt': treat(v['alt'])}
    print(k, len(out[k]['flat']) // 1024, 'KB')
json.dump(out, open('art-v5.json', 'w'))
print('wrote art-v5.json')
