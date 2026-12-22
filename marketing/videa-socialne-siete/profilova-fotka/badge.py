import numpy as np, potrace, base64, io, math, subprocess, sys
from PIL import Image, ImageFilter, ImageFont
from scipy import ndimage
M='/home/claude/video/h/word/media/'
S=1080; C=540
def trace_alpha(al, sc=6):
    im=Image.fromarray(al).resize((al.shape[1]*sc,al.shape[0]*sc),Image.LANCZOS).filter(ImageFilter.GaussianBlur(sc*0.5))
    p=potrace.Bitmap(~(np.array(im)>128)).trace(turdsize=10, alphamax=1.0, opttolerance=0.2)
    d=[]
    for c in p:
        st=c.start_point; d.append(f"M{st.x/sc:.2f},{st.y/sc:.2f}")
        for g in c.segments:
            if g.is_corner: d.append(f"L{g.c.x/sc:.2f},{g.c.y/sc:.2f}L{g.end_point.x/sc:.2f},{g.end_point.y/sc:.2f}")
            else: d.append(f"C{g.c1.x/sc:.2f},{g.c1.y/sc:.2f} {g.c2.x/sc:.2f},{g.c2.y/sc:.2f} {g.end_point.x/sc:.2f},{g.end_point.y/sc:.2f}")
        d.append("Z")
    return " ".join(d)
a=np.array(Image.open(M+'image1.png'))[...,3]
lab,n=ndimage.label(a>20)
letters=[]
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    if xs.min()==506: continue  # comma
    al=np.where(lab==i,a,0).astype('uint8')
    xc=(xs.min()+xs.max())/2
    if xs.min() in (553,592,638):   # periods in s.r.o. -> perfect circles
        yc=(ys.min()+ys.max())/2; r=5.2
        letters.append((xc, f"M{xc-r},{yc} a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0 Z"))
        continue
    letters.append((xc, trace_alpha(al)))
xs_all=[x for x,_ in letters]; X0,X1=10,649; XM=(X0+X1)/2; YM=30
def top_text(r, sc, fill):
    out=[]
    for xc,d in letters:
        al=90+math.degrees((XM-xc)*sc/r)
        px,py=C+r*math.cos(math.radians(al)), C-r*math.sin(math.radians(al))
        out.append(f'<path transform="translate({px:.2f},{py:.2f}) rotate({90-al:.3f}) scale({sc}) translate({-xc},{-YM})" d="{d}" fill="{fill}" fill-rule="evenodd"/>')
    return "".join(out)
FONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def bottom_text(txt, r, size, fill, weight=600, track=1.5):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    adv=[f.getlength(ch)+track for ch in txt]; L=sum(adv)
    out=[]; s=-L/2
    for ch,w in zip(txt,adv):
        mid=s+w/2; s+=w
        if ch==' ': continue
        al=270+math.degrees(mid/r)
        px,py=C+r*math.cos(math.radians(al)), C-r*math.sin(math.radians(al))
        ch_x=ch.replace('&','&amp;')
        out.append(f'<text transform="translate({px:.2f},{py:.2f}) rotate({270-al:.3f})" text-anchor="middle" font-family="Montserrat" font-weight="{weight}" font-size="{size}" fill="{fill}">{ch_x}</text>')
    return "".join(out), math.degrees(L/r)
def pict_png(color, width):
    im=Image.open('/home/claude/profil/edsr4_fix2.png').convert('L')
    w=width; h=int(im.height*w/im.width)
    big=im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,80,1))
    L=np.array(big).astype(float)
    alpha=np.clip((222-L)/(222-150),0,1)**0.85*255
    rgb=np.zeros((h,w,4),'uint8'); rgb[...,:3]=color; rgb[...,3]=alpha.astype('uint8')
    b=io.BytesIO(); Image.fromarray(rgb,'RGBA').save(b,'PNG')
    return base64.b64encode(b.getvalue()).decode(), w, h
def star(al, fill, r=440, ro=24, ri=10):
    px,py=C+r*math.cos(math.radians(al)), C-r*math.sin(math.radians(al))
    pts=[]
    for k in range(10):
        rr=ro if k%2==0 else ri; t=math.radians(-90+36*k)
        pts.append(f"{rr*math.cos(t):.2f},{rr*math.sin(t):.2f}")
    return f'<polygon transform="translate({px:.1f},{py:.1f}) rotate({90-al:.1f})" points="{' '.join(pts)}" fill="{fill}"/>'
def gear(al, fill, r=440, n=8, ro=25, rr=18.5, hole=7.5):
    import math as m
    px,py=C+r*m.cos(m.radians(al)), C-r*m.sin(m.radians(al))
    pts=[]
    step=2*m.pi/n
    for k in range(n):
        t=k*step
        for f,rad in ((-0.30,rr),(-0.17,ro),(0.17,ro),(0.30,rr)):
            pts.append((rad*m.cos(t+f*step*1.6), rad*m.sin(t+f*step*1.6)))
    d='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)+' Z'
    d+=f' M{hole},0 a{hole},{hole} 0 1,0 {-2*hole},0 a{hole},{hole} 0 1,0 {2*hole},0 Z'
    return f'<path transform="translate({px:.1f},{py:.1f}) rotate({90-al+22.5:.1f})" d="{d}" fill="{fill}" fill-rule="evenodd"/>'
def nut(al, dark, r=440, R=26, k=0.55, h=13):
    import math as m
    px,py=C+r*m.cos(m.radians(al)), C-r*m.sin(m.radians(al))+2
    if dark: top,sides,hole,edge=('#ffffff',('#d6e1f7','#a9bde6','#c2d2f0'),'#1a346f','#ffffff')
    else:    top,sides,hole,edge=('#5d7fc8',('#2a4a96','#162c63','#223f84'),'url(#holeg)','#1f3774')
    V=[(R*m.cos(m.radians(a)), k*R*m.sin(m.radians(a))-h/2) for a in range(0,360,60)]
    out=[]
    for i,(a,b) in enumerate([(0,1),(1,2),(2,3)]):
        p=[V[a],V[b],(V[b][0],V[b][1]+h),(V[a][0],V[a][1]+h)]
        out.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in p)}" fill="{sides[i]}"/>')
    out.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in V)}" fill="{top}" stroke="{edge}" stroke-width="1.2" stroke-linejoin="round"/>')
    out.append(f'<ellipse cx="0" cy="{-h/2:.2f}" rx="{R*0.42:.2f}" ry="{k*R*0.42:.2f}" fill="{hole}"/>')
    return f'<g transform="translate({px:.1f},{py:.1f})">'+"".join(out)+'</g>'
def build(name, dark):
    bg=('#ffffff','#e6edf8') if not dark else ('#2f5bb0','#13285a')
    ink='#1f3774' if not dark else '#ffffff'
    ring=ink
    pc=(31,55,116) if not dark else (255,255,255)
    pw=575; b64,w,h=pict_png(pc,pw)
    tt=top_text(428, 1.95, ink)
    bt,span=bottom_text('Vysokozdvižné vozíky a manipulačná technika', 452, 48, ink, track=1.2)
    # side dots
    dots=''
    for al in (180-8, 8):
        pass
    gap=(360-130-span)/2
    for al in (205+0, 335):
        pass
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}">
<defs><radialGradient id="holeg" cx="50%" cy="65%" r="60%"><stop offset="0" stop-color="#f4f7fd"/><stop offset="1" stop-color="#d3def3"/></radialGradient><radialGradient id="g" cx="50%" cy="45%" r="62%"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></radialGradient></defs>
<rect width="{S}" height="{S}" fill="url(#g)"/>
<circle cx="540" cy="540" r="506" fill="none" stroke="{ring}" stroke-width="12"/>
{tt}{bt}{nut(183.5,dark)}{nut(-3.5,dark)}
<image x="{C-w/2+14}" y="{C-h/2+12}" width="{w}" height="{h}" href="data:image/png;base64,{b64}"/>
</svg>'''
    open(name+'.svg','w').write(svg); subprocess.run(['rsvg-convert',name+'.svg','-o',name+'.png'],check=True)
    return span
print(build('K_biela',False), build('K_modra',True))
