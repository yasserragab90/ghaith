#!/usr/bin/env python3
"""v5/v6 tile set, sharp.

Same ground replacement as before (the backdrop is modelled as a smooth field
and divided out, so the frame lands on the page ivory exactly), but now the
tiles are cut at 900x1125 and offered in three widths so a high-DPR phone gets
the large file and a 1x screen gets the small one.

Two grounds are produced from the same master:
  ivory  the page ivory itself (243,238,226) - the piece sits in the page
  deep   a slightly deeper warm surface (232,225,210) - the tile reads as a
         surface of its own, so a pale piece has something to sit against.
The deep ground is the ivory result scaled by DEEP/IVORY, which is what the
photograph would look like on a deeper seamless: the ground lands exactly on
DEEP, and everything else keeps its relationship to the ground.
"""
import json, io, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, '/workspace/ghaith')
from cut3 import replace_ground, IVORY

D = '/workspace/ghaith'
DEEP = np.array([232., 225., 210.])

SLUGS = ['heavyweight-tee', 'linen-shirt', 'denim-shirt', 'field-shirt', 'wool-knit',
         'rib-knit', 'straight-denim', 'leather-jacket', 'little-knit']

CROPS = {'straight-denim': (226, 0, 1000, 1500)}

MASTER_W, MASTER_H = 1200, 1500
WIDTHS = [600, 900]
# the 900 file is a6af608's tile exactly: quality 88, full chroma.
# the 600 file is what a 1x screen asks for; 4:2:0 is invisible at that size.
QSUB = {600: (88, 2), 900: (88, 0)}
HERO_W = [700, 1000]
HERO_QSUB = {700: (82, 0), 1000: (84, 0)}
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


def framed(path, crop=None, verbose=True, tag=''):
    """Ground replaced, cropped to 4:5 around the piece, at master size."""
    im = Image.open(path).convert('RGB')
    if crop:
        im = im.crop(crop)
    a = np.asarray(im).astype(float)
    out, B, m = replace_ground(a, verbose=verbose, tag=tag)
    x0, y0, x1, y1 = bbox(out)
    px = int((x1 - x0) * PAD) + 8
    py = int((y1 - y0) * PAD) + 8
    x0 = max(0, x0 - px); x1 = min(out.shape[1] - 1, x1 + px)
    y0 = max(0, y0 - py); y1 = min(out.shape[0] - 1, y1 + py)
    crop_a = out[y0:y1 + 1, x0:x1 + 1]
    h, w, _ = crop_a.shape
    if w / h > MASTER_W / MASTER_H:
        nh = int(w * MASTER_H / MASTER_W)
        canvas = np.ones((nh, w, 3), float) * IVORY
        canvas[(nh - h) // 2:(nh - h) // 2 + h] = crop_a
    else:
        nw = int(h * MASTER_W / MASTER_H)
        canvas = np.ones((h, nw, 3), float) * IVORY
        canvas[:, (nw - w) // 2:(nw - w) // 2 + w] = crop_a
    return np.clip(canvas, 0, 255)


def write(arr, outdir, name, widths, qsub):
    os.makedirs(outdir, exist_ok=True)
    im = Image.fromarray(arr.astype(np.uint8))
    total = 0
    for w in widths:
        h = int(round(w * im.size[1] / im.size[0]))
        r = im.resize((w, h), Image.LANCZOS)
        p = '%s/%s-%d.jpg' % (outdir, name, w)
        q, sub = qsub[w]
        r.save(p, 'JPEG', quality=q, optimize=True, progressive=True, subsampling=sub)
        total += os.path.getsize(p)
    return total


if __name__ == '__main__':
    slugs = sys.argv[1:] or SLUGS
    grand = 0
    for slug in slugs:
        for suf in ('', '-alt'):
            tag = slug + suf
            iv = framed('%s/flats/%s%s.jpg' % (D, slug, suf), CROPS.get(slug), tag=tag)
            dp = iv * (DEEP / IVORY)
            a = write(iv, '%s/img-src/ivory' % D, slug + suf, WIDTHS, QSUB)
            b = write(dp, '%s/img-src/deep' % D, slug + suf, WIDTHS, QSUB)
            grand += a + b
            if not suf:
                Image.fromarray(iv.astype(np.uint8)).resize((600, 750), Image.LANCZOS) \
                    .save('%s/shots/tile-%s.jpg' % (D, slug), quality=92)
        print('%-16s ivory+deep 3 widths done  (running %d KB)' % (slug, grand // 1024))
    print('tiles total %d KB' % (grand // 1024))
