import numpy as np
from PIL import Image, ImageFilter
IVORY=np.array([243.,238.,226.])
CFG={'field-shirt':(16,16),'wool-knit':(13,13),'rib-knit':(13,13),'straight-denim':(0,16),
     'leather-jacket':(0,14),'little-knit':(0,13)}
def wipe(a,tol):
    h,w=a.shape[:2]; b=18
    ring=np.concatenate([a[:b,:].reshape(-1,3),a[-b:,:].reshape(-1,3),a[:,:b].reshape(-1,3),a[:,-b:].reshape(-1,3)])
    bg=np.median(ring,axis=0)
    close=(np.sqrt(((a-bg)**2).sum(axis=2))<tol)
    masks=[]
    for ax,rev in ((1,False),(1,True),(0,False),(0,True)):
        c=close if not rev else np.flip(close,axis=ax)
        pref=np.cumprod(c.astype(np.uint8),axis=ax).astype(bool)
        if rev: pref=np.flip(pref,axis=ax)
        masks.append(pref)
    m=np.zeros((h,w),float)
    for p in masks: m=np.maximum(m,p.astype(float))
    mi=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    return np.asarray(mi).astype(float)/255.0
def clean(im,mtol,wtol):
    a=np.asarray(im.convert('RGB')).astype(float)
    out=a
    if wtol:
        wm=wipe(a,wtol); out=out*(1-wm[:,:,None])+IVORY*wm[:,:,None]
    if mtol:
        h,w=a.shape[:2]; b=18
        ring=np.concatenate([a[:b,:].reshape(-1,3),a[-b:,:].reshape(-1,3),a[:,:b].reshape(-1,3),a[:,-b:].reshape(-1,3)])
        bg=np.median(ring,axis=0)
        t=np.clip(np.sqrt(((a-bg)**2).sum(axis=2))/mtol,0,1); al=t*t*(3-2*t)
        out=out*al[:,:,None]+IVORY*(1-al[:,:,None])
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
for s,(mt,wt) in CFG.items():
    for suf in ['','-alt']:
        p=f'flats/{s}{suf}.jpg'
        clean(Image.open(f'flats_prev/{s}{suf}.jpg'),mt,wt).save(p,quality=90,optimize=True)
print('ok')
