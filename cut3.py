"""Ground replacement for the product photographs.

The studio ground is already within a few levels of the page ivory; what shows
on the page is its own low-frequency shading (vignette, cast shadow). So the
ground is modelled as a smooth field and divided out, which makes every
background pixel land on the page ivory exactly, with no mask edge and no
seam. The garment keeps its own pixels: the only thing it sees is the same
sub-percent white-balance the whole frame gets.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

IVORY = np.array([243., 238., 226.])
FLAT = np.array([242., 238., 226.])


def box1d(x, r, axis):
    if r < 1:
        return x
    n = x.shape[axis]
    pad = [(0, 0)] * x.ndim
    pad[axis] = (r, r)
    xp = np.pad(x, pad, mode='edge')
    c = np.cumsum(xp, axis=axis)
    z = list(c.shape)
    z[axis] = 1
    c = np.concatenate([np.zeros(z), c], axis=axis)
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return (hi - lo) / (2 * r + 1)


def blur(x, sigma):
    r = max(1, int(round(sigma * 0.85)))
    y = x.astype(float)
    for _ in range(3):
        y = box1d(y, r, 0)
        y = box1d(y, r, 1)
    return y


def ground_field(a, sigma=18.0, tol=5.0):
    """Smooth backdrop field from pixels that are certainly backdrop."""
    h, w, _ = a.shape
    d = np.abs(a - FLAT).max(axis=2)
    m = (d < tol).astype(float)
    num = np.stack([blur(a[..., c] * m, sigma) for c in range(3)], axis=2)
    den = blur(m, sigma)
    fallback = np.median(a[d < tol], axis=0) if (d < tol).any() else FLAT
    B = num / np.maximum(den, 1e-4)[:, :, None]
    B = np.where((den < 0.03)[:, :, None], fallback, B)
    return B, den, m


def replace_ground(a, sigma=18.0, tol=5.0, snap=2.0, passes=2, verbose=True, tag=''):
    h, w, _ = a.shape
    B, den, m = ground_field(a, sigma=sigma, tol=tol)
    B = np.maximum(B, 8.0)
    out = a * (IVORY / B)
    out = np.clip(out, 0, 255)
    for _ in range(passes - 1):
        num = np.stack([blur(out[..., c] * m, sigma) for c in range(3)], axis=2)
        dn = blur(m, sigma)
        B = np.where((dn < 0.03)[:, :, None], B, num / np.maximum(dn, 1e-4)[:, :, None])
        B = np.maximum(B, 8.0)
        out = np.clip(out * (IVORY / B), 0, 255)

    # where the frame is certainly bare ground, land it on the exact page value
    bare = (m > 0.5) & (np.abs(a - FLAT).max(axis=2) < snap)
    out[bare] = IVORY

    if verbose:
        res = np.abs(out - IVORY).max(axis=2)
        bare_frac = bare.mean()
        tint = np.abs(out - a).max(axis=2)
        print('  %-18s bare=%.1f%%  bg_resid=%.1f  max_tint=%.1f' %
              (tag, 100 * bare_frac, res[bare].max() if bare.any() else 0,
               np.percentile(tint, 99.5)))
    return out, B, m
