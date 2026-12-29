#!/usr/bin/env python3
"""v5 tile set, second pass: the studio ground is replaced rather than matched.

For every photograph the backdrop is modelled as a smooth field and divided
out, so the ground lands on the page ivory exactly. The garment keeps its own
pixels; no mask edge, no panel, no strip.
"""
import json, base64, io, sys
import numpy as np
from PIL import Image

sys.path.insert(0, '/workspace/ghaith')
from cut3 import replace_ground, IVORY

SLUGS = ['heavyweight-tee', 'linen-shirt', 'denim-shirt', 'field-shirt', 'wool-knit',
         'rib-knit', 'straight-denim', 'leather-jacket', 'little-knit']
W, H = 900, 1125
PAD = 0.12


def bbox(a, tol=7.0):
    d = np.abs(a - IVORY).max(axis=2)
    col = (d > tol).sum(axis=0)
    row = (d > tol).sum(axis=1)
    def span(v, n):
        thr = max(4.0, v.max() * 0.06)
        idx = np.where(v > thr)[0]
        return (int(idx[0]), int(idx[-1])) if len(idx) else (0, n - 1)
    x0, x1 = span(col, a.shape[1])
    y0, y1 = span(row, a.shape[0])
    return x0, y0, x1, y1


def treat(path, verbose=True, tag=''):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    out, B, m = replace_ground(a, verbose=verbose, tag=tag)
    x0, y0, x1, y1 = bbox(out)
    px = int((x1 - x0) * PAD) + 8
    py = int((y1 - y0) * PAD) + 8
    x0 = max(0, x0 - px); x1 = min(out.shape[1] - 1, x1 + px)
    y0 = max(0, y0 - py); y1 = min(out.shape[0] - 1, y1 + py)
    crop = out[y0:y1 + 1, x0:x1 + 1]
    h, w, _ = crop.shape
    if w / h > W / H:
        nh = int(w * H / W)
        canvas = np.ones((nh, w, 3), float) * IVORY
        canvas[(nh - h) // 2:(nh - h) // 2 + h] = crop
    else:
        nw = int(h * W / H)
        canvas = np.ones((h, nw, 3), float) * IVORY
        canvas[:, (nw - w) // 2:(nw - w) // 2 + w] = crop
    im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=88, optimize=True, progressive=True, subsampling=0)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), im


if __name__ == '__main__':
    art = json.load(open('/workspace/ghaith/art-v3.json'))
    total = 0
    for slug in SLUGS:
        for kind, suf in (('flat', ''), ('alt', '-alt')):
            uri, im = treat('/workspace/ghaith/flats/%s%s.jpg' % (slug, suf),
                            tag=slug + suf)
            art[slug][kind] = uri
            total += len(uri)
            if kind == 'flat':
                im.save('/workspace/ghaith/cut/tile-%s.jpg' % slug, quality=92)
    json.dump(art, open('/workspace/ghaith/art-v5.json', 'w'))
    import os
    print('tiles %d KB  file %d KB' % (total // 1024,
          os.path.getsize('/workspace/ghaith/art-v5.json') // 1024))
