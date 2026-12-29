#!/usr/bin/env python3
"""Photographic product tiles v3 - no cutout.

Each photograph IS the tile: its plain background is flat-fielded to pure
white, the frame is cropped to 4:5 around the garment so every piece sits at
the same scale and centre, then the whole frame is multiplied onto the one
warm ivory ground. Same ground, same light, same scale, no edge artifacts.
"""
import os
import numpy as np
from PIL import Image

SRC = '/tmp/final'
OUT = '/workspace/ghaith/flats'
W, H = 1200, 1500
FILL = 0.78          # garment height as a share of the tile height

JOBS = [
    ('heavyweight-tee', dict(f='12039633.jpg',      crop=None, thresh=12)),
    ('linen-shirt',     dict(f='linen_alt.jpg',     crop=(0.0, 0.285, 1.0, 0.765), thresh=14, feather=240, gamma=1.18)),
    ('denim-shirt',     dict(f='p-denimshirt.webp', crop=(0.0, 0.245, 1.0, 1.0), thresh=18, feather=80,
                             masks=[(0.38, 0.0, 0.64, 0.055)])),
    ('field-shirt',     dict(f='p-fieldshirt.webp', crop=(0.0, 0.0, 0.87, 1.0), thresh=16, feather=110)),
    ('wool-knit',       dict(f='/workspace/ghaith/stock/knitC.jpg', crop=None, thresh=16, feather=70)),
    ('rib-knit',        dict(f='camel_alt.jpg',     crop=None, thresh=16, feather=90)),
    ('straight-denim',  dict(f='/workspace/ghaith/stock/jeans3.jpg', crop=None, thresh=18, feather=80)),
    ('leather-jacket',  dict(f='leather.jpg',       crop=(0.21, 0.03, 1.0, 1.0), thresh=20,
                             masks=[(0.0, 0.0, 0.07, 0.42)])),
    ('little-knit',     dict(f='p-woolknit.webp',   crop=(0.0, 0.345, 1.0, 1.0), thresh=16, wpct=96, feather=90,
                             masks=[(0.22, 0.0, 0.74, 0.075)])),
]


IVORY = np.array([0xF3, 0xEE, 0xE2], float)   # page background, exactly


def ground():
    return np.ones((H, W, 3), float) * IVORY



def _box1d(x, r, axis):
    if r < 1:
        return x
    n = x.shape[axis]
    pad = [(0, 0)] * x.ndim
    pad[axis] = (r, r)
    xp = np.pad(x, pad, mode='edge')
    c = np.cumsum(xp, axis=axis)
    z = list(c.shape); z[axis] = 1
    c = np.concatenate([np.zeros(z), c], axis=axis)
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return (hi - lo) / (2 * r + 1)


def _blur(x, sigma):
    r = max(1, int(sigma * 0.9))
    y = x.astype(float)
    for _ in range(3):
        y = _box1d(y, r, 0)
        y = _box1d(y, r, 1)
    return y


def flatten_bg(a):
    """Divide out the photo's own background gradient so the ground is uniform."""
    lum = a.min(axis=2)
    bg = lum > max(190, np.percentile(lum, 60))
    m = bg.astype(float)
    sigma = max(a.shape[:2]) / 14.0
    num = _blur(a * m[:, :, None], sigma)
    den = _blur(m, sigma)
    fallback = np.median(a[bg], axis=0) if bg.any() else np.array([250., 250., 250.])
    w = np.clip(den / 0.25, 0, 1)[:, :, None]
    model = num / np.maximum(den, 1e-4)[:, :, None]
    model = model * w + fallback * (1 - w)
    model = np.maximum(model, 25)
    out = a / model * np.median(model)
    wall = out.min(axis=2)[bg]
    target = np.median(wall) if wall.size else 250.0
    return np.clip(out * (250.0 / max(target, 1)), 0, 255)


def bbox_of(mask, min_count=3):
    rows = np.where(mask.sum(axis=1) > min_count)[0]
    cols = np.where(mask.sum(axis=0) > min_count)[0]
    if len(rows) == 0 or len(cols) == 0:
        return None
    return int(cols[0]), int(rows[0]), int(cols[-1] + 1), int(rows[-1] + 1)


def process(slug, cfg):
    fp = cfg['f']
    im = Image.open(fp if fp.startswith('/') else os.path.join(SRC, fp)).convert('RGB')
    crop = cfg.get('crop')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    a = np.asarray(im).astype(float)
    if cfg.get('masks'):
        h, w = a.shape[:2]
        b = 10
        edge = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3)])
        wall = np.median(edge, axis=0)
        for m in cfg['masks']:
            a[int(m[1] * h):int(m[3] * h), int(m[0] * w):int(m[2] * w)] = wall

    b = 14
    edge = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3),
                           a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    wall = np.maximum(np.median(edge, axis=0), 30)
    a = np.clip(a * (255.0 / wall), 0, 255)

    mask = (255.0 - a.min(axis=2)) > cfg.get('thresh', 18)
    bb = bbox_of(mask)
    if bb is None:
        raise SystemExit('no foreground for ' + slug)
    x0, y0, x1, y1 = bb
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    gh, gw = (y1 - y0), (x1 - x0)

    # crop box: 4:5, garment fills FILL of the height, never wider than 0.84 of width
    ah0, aw0 = a.shape[:2]
    ch = max(gh / FILL, gw / 0.84)
    cw = ch * 0.8
    # never crop outside the photograph: shrink the box instead of padding
    if ch > ah0:
        ch = float(ah0); cw = ch * 0.8
    if cw > aw0:
        cw = float(aw0); ch = cw / 0.8
    bx0 = int(round(min(max(cx - cw / 2, 0), aw0 - cw)))
    by0 = int(round(min(max(cy - ch / 2, 0), ah0 - ch)))
    bx1, by1 = bx0 + int(round(cw)), by0 + int(round(ch))

    # pad with the photo's own background colour where the box leaves the photo
    ah, aw = a.shape[:2]
    if bx0 < 0 or by0 < 0 or bx1 > aw or by1 > ah:
        bh = 12
        pedge = np.concatenate([a[:bh].reshape(-1, 3), a[-bh:].reshape(-1, 3),
                                a[:, :bh].reshape(-1, 3), a[:, -bh:].reshape(-1, 3)])
        light = pedge[pedge.min(axis=1) > 190]
        fill = np.median(light, axis=0) if light.size else np.array([255., 255., 255.])
        canvas = np.empty((by1 - by0, bx1 - bx0, 3), float)
        canvas[:, :] = fill
        sx0, sy0 = max(0, bx0), max(0, by0)
        sx1, sy1 = min(aw, bx1), min(ah, by1)
        canvas[sy0 - by0:sy1 - by0, sx0 - bx0:sx1 - bx0] = a[sy0:sy1, sx0:sx1]
        a = canvas
        bx0, by0, bx1, by1 = 0, 0, bx1 - bx0, by1 - by0

    piece = a[by0:by1, bx0:bx1]
    tile = np.asarray(Image.fromarray(np.clip(piece, 0, 255).astype(np.uint8))
                      .resize((W, H), Image.LANCZOS)).astype(float)
    tile = flatten_bg(tile)
    # make this tile's own background exactly white, so it takes the ground colour
    b = 40
    ring = np.concatenate([tile[:b].reshape(-1, 3), tile[-b:].reshape(-1, 3),
                           tile[:, :b].reshape(-1, 3), tile[:, -b:].reshape(-1, 3)])
    ring = ring[ring.min(axis=1) > 200] if (ring.min(axis=1) > 200).any() else ring
    wp = np.percentile(ring, float(cfg.get('wpct', 80)), axis=0)
    tile = np.clip(tile * (255.0 / np.maximum(wp, 40)), 0, 255)
    gm = float(cfg.get('gamma', 1.0))
    if gm != 1.0:
        tile = 255.0 * np.power(np.clip(tile / 255.0, 0, 1), gm)
    gnd = ground()
    out = tile * (gnd / 255.0)
    fb = int(cfg.get('feather', 0))
    if fb:
        m = np.ones((H, W), float)
        ramp = np.linspace(0.0, 1.0, fb)
        m[:fb, :] *= ramp[:, None]
        m[H - fb:, :] *= ramp[::-1][:, None]
        m[:, :fb] *= ramp[None, :]
        m[:, W - fb:] *= ramp[::-1][None, :]
        out = out * m[:, :, None] + gnd * (1 - m[:, :, None])

    os.makedirs(OUT, exist_ok=True)
    tile_img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    tile_img.save(os.path.join(OUT, slug + '.jpg'), quality=88, optimize=True)
    # detail crop of the same photograph, for the hover swap
    cw2, ch2 = int(W * 0.52), int(H * 0.52)
    cx2, cy2 = int(W * 0.5), int(H * 0.44)
    tile_img.crop((cx2 - cw2 // 2, cy2 - ch2 // 2, cx2 + cw2 // 2, cy2 + ch2 // 2)) \
        .resize((W, H), Image.LANCZOS).save(os.path.join(OUT, slug + '-alt.jpg'), quality=86, optimize=True)
    print(slug, 'crop', (bx1 - bx0, by1 - by0))


for slug, cfg in JOBS:
    process(slug, cfg)
