"""v3 tile set: pale garments get a slightly deeper ground, and every tile is
recompressed smaller. Same photographs, same framing."""
import json, base64, io
import numpy as np
from PIL import Image, ImageFilter

IVORY = np.array([243., 238., 226.])
DEEP  = np.array([236., 230., 214.])      # slightly deeper ivory, pale pieces only
PALE  = ['heavyweight-tee', 'linen-shirt', 'little-knit', 'wool-knit']
SLUGS = ['heavyweight-tee','linen-shirt','denim-shirt','field-shirt','wool-knit',
         'rib-knit','straight-denim','leather-jacket','little-knit']
W, H = 900, 1125

def matte(a, bg, tol):
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    t = np.clip(d / tol, 0, 1)
    return t * t * (3 - 2 * t)

def deepen(im):
    """Smooth photographic falloff: the ground under a pale piece darkens toward
    the middle of the frame and returns to page ivory at the edges. No plate."""
    a = np.asarray(im.convert('RGB')).astype(float)
    h, w = a.shape[:2]
    yy = np.linspace(-1, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    r = np.sqrt((xx * 0.82) ** 2 + (yy * 0.82) ** 2)
    v = np.clip(1.0 - r, 0, 1) ** 1.35          # 1 at centre, 0 at corners
    k = 0.042
    out = a * (1.0 - k * v[:, :, None])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

art = json.load(open('/workspace/ghaith/art.json'))
total = 0
for slug in SLUGS:
    for kind, q in (('flat', 76), ('alt', 74)):
        im = Image.open(f'/workspace/ghaith/flats/{slug}{"" if kind=="flat" else "-alt"}.jpg')
        if kind == 'flat' and slug in PALE:
            im = deepen(im)
        im = im.resize((W, H), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
        b = buf.getvalue()
        total += len(b)
        art[slug][kind] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
json.dump(art, open('/workspace/ghaith/art-v3.json', 'w'))
print('art-v3.json tiles', total // 1024, 'KB  file', __import__('os').path.getsize('/workspace/ghaith/art-v3.json') // 1024, 'KB')
