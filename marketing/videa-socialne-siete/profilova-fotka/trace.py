import numpy as np, potrace, sys
from PIL import Image, ImageFilter
def trace(img, thr, scale=4, crop=None):
    im=img
    if crop: im=im.crop(crop)
    if im.mode=='RGBA':
        g=np.array(im)[...,3].astype(float)/255*255
        g=255-g  # dark = ink
        im=Image.fromarray(g.astype('uint8'))
    else: im=im.convert('L')
    im=im.resize((im.width*scale,im.height*scale),Image.LANCZOS).filter(ImageFilter.GaussianBlur(scale*0.6))
    bm=potrace.Bitmap(np.array(im)>thr)
    p=bm.trace(turdsize=8*scale*scale//4, alphamax=1.0, opttolerance=0.2)
    d=[]
    for c in p:
        s=c.start_point; d.append(f"M{s.x:.1f},{s.y:.1f}")
        for seg in c.segments:
            if seg.is_corner: d.append(f"L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}")
            else: d.append(f"C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}")
        d.append("Z")
    return " ".join(d), im.width, im.height
