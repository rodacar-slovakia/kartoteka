import json,sys,numpy as np,potrace
from PIL import Image, ImageFilter
thr=int(sys.argv[1]); bl=float(sys.argv[2])
im=Image.open('/home/claude/video/h/word/media/image2.jpeg').convert('L'); sc=6
im=im.resize((im.width*sc,im.height*sc),Image.LANCZOS).filter(ImageFilter.GaussianBlur(bl))
p=potrace.Bitmap(np.array(im)>thr).trace(turdsize=80, alphamax=1.15, opttolerance=0.4)
d=[]
for c in p:
    st=c.start_point; d.append(f"M{st.x:.1f},{st.y:.1f}")
    for seg in c.segments:
        if seg.is_corner: d.append(f"L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}")
        else: d.append(f"C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}")
    d.append("Z")
d=" ".join(d); P=json.load(open('paths.json')); P['pict']=[d,im.width,im.height]; json.dump(P,open('paths.json','w'))
open('pict.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{im.width}" height="{im.height}"><rect width="100%" height="100%" fill="#fff"/><path d="{d}" fill="#1f3774" fill-rule="evenodd"/></svg>')
