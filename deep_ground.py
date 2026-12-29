#!/usr/bin/env python3
"""Second ground option: the tiles sit on a slightly deeper warm surface than
the page, so a pale garment has something to sit against.

The garment keeps its own pixels: the ground shift is applied only outside the
piece, with a feathered edge. The piece's own cast shadow travels with the
ground, because a shadow is part of the ground's tone, not part of the garment.

Silhouette: the backdrop is flood-filled from the frame edge through pixels
that both match the modelled ground and carry no edge, so the fill stops at the
garment's outline and at the same time keeps any soft shadow on the ground side.
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, '/workspace/ghaith')
from cut3 import replace_ground, blur, IVORY

DEEP = np.array([232., 225., 210.])

# per-piece tuning where the default silhouette test needs it
CFG = {
    # slug: (close_rel, grad_thr, dilate, feather)
}


def silhouette(a, B, close_rel=0.28, grad_thr=3.0, dil=10, feather=5, tag=''):
    L = a.mean(2)
    Ls = blur(L, 2.0)
    gy, gx = np.gradient(Ls)
    G = blur(np.hypot(gx, gy), 3.0)
    rel = np.abs(a - B).max(2) / np.maximum(B.mean(2), 1.0)
    passable = (rel < close_rel) & (G < grad_thr)

    lab, n = ndimage.label(passable)
    border = np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])
    ids = np.unique(border[border > 0])
    bg = np.isin(lab, ids)
    g = ~bg
    g = ndimage.binary_opening(g, iterations=2)
    g = ndimage.binary_closing(g, iterations=4)
    g = ndimage.binary_fill_holes(g)
    lab2, n2 = ndimage.label(g)
    if n2:
        sizes = ndimage.sum(g, lab2, range(1, n2 + 1))
        keep = int(np.argmax(sizes)) + 1
        # keep the main body plus anything substantial next to it
        keep_mask = sizes > 0.02 * sizes.max()
        g = np.isin(lab2, np.where(keep_mask)[0] + 1)
    g = ndimage.binary_dilation(g, iterations=dil)
    g = ndimage.gaussian_filter(g.astype(float), feather)
    return np.clip(g, 0, 1)


def deepen(out_ivory, w_garment, deep=DEEP):
    """Shift only what surrounds the piece."""
    w_bg = (1.0 - w_garment)[:, :, None]
    deep_out = out_ivory + (deep - IVORY) * w_bg
    return np.clip(deep_out, 0, 255)


def process(path, crop=None, tag='', preview=None):
    im = Image.open(path).convert('RGB')
    if crop:
        im = im.crop(crop)
    a = np.asarray(im).astype(float)
    out, B, m = replace_ground(a, verbose=False)
    c = CFG.get(tag, (0.28, 3.0, 10, 5))
    wg = silhouette(a, B, close_rel=c[0], grad_thr=c[1], dil=c[2], feather=c[3], tag=tag)
    deep = deepen(out, wg)
    if preview:
        base = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGB')
        ov = np.asarray(base).copy()
        ov[wg < 0.5] = (ov[wg < 0.5] * 0.35 + np.array([200, 20, 20]) * 0.65).astype(np.uint8)
        Image.fromarray(ov).save(preview, quality=90)
        print('  %-18s garment=%.1f%% preview=%s' % (tag, 100 * (wg > 0.5).mean(), preview))
    return out, deep


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    slugs = sys.argv[2:] or ['linen-shirt', 'heavyweight-tee', 'leather-jacket', 'wool-knit',
                             'little-knit', 'denim-shirt', 'field-shirt', 'rib-knit', 'straight-denim']
    CROPS = {'straight-denim': (226, 0, 1000, 1500)}
    os.makedirs('/workspace/ghaith/shots/mask', exist_ok=True)
    for s in slugs:
        for suf in ('', '-alt'):
            tag = s + suf
            process('flats/%s%s.jpg' % (s, suf), crop=CROPS.get(s),
                    tag=tag, preview='/workspace/ghaith/shots/mask/%s.jpg' % tag)
