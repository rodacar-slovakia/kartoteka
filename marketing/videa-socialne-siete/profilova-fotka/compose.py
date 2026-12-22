import json,subprocess,numpy as np
from PIL import Image, ImageDraw
P=json.load(open('paths.json'))
def bbox(k):
    d,w,h=P[k]
    open('t.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><path d="{d}" fill-rule="evenodd"/></svg>')
    subprocess.run(['rsvg-convert','t.svg','-o','t.png'],check=True)
    a=np.array(Image.open('t.png'))[...,3]>20; ys,xs=np.where(a)
    return xs.min(),ys.min(),xs.max(),ys.max()
B={k:bbox(k) for k in ['pict','rod','slo']}
S=1080
def place(k,width,cx,top):
    x0,y0,x1,y1=B[k]; s=width/(x1-x0)
    return f'<path transform="translate({cx-width/2:.1f},{top:.1f}) scale({s:.4f}) translate({-x0},{-y0})" d="{P[k][0]}" fill-rule="evenodd"/>', (y1-y0)*s
def build(name,bg,ink,ring):
    pw,rw,sw=560,610,430
    # heights
    _,ph=place('pict',pw,0,0); _,rh=place('rod',rw,0,0); _,sh=place('slo',sw,0,0)
    g1,g2=46,14
    total=ph+g1+rh+g2+sh; top=(S-total)/2+6
    a,_=place('pict',pw,S/2+8,top)
    b,_=place('rod',rw,S/2,top+ph+g1)
    c,_=place('slo',sw,S/2+20,top+ph+g1+rh+g2)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">
<defs><radialGradient id="g" cx="50%" cy="42%" r="62%"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></radialGradient></defs>
<rect width="{S}" height="{S}" fill="url(#g)"/>
<circle cx="540" cy="540" r="506" fill="none" stroke="{ring}" stroke-width="12"/>
<circle cx="540" cy="540" r="484" fill="none" stroke="{ring}" stroke-opacity="0.35" stroke-width="3"/>
<g fill="{ink}">{a}{b}{c}</g></svg>'''
    open(name+'.svg','w').write(svg)
    subprocess.run(['rsvg-convert',name+'.svg','-o',name+'.png'],check=True)
build('profil_A_biela',('#ffffff','#e6edf8'),'#1f3774','#1f3774')
build('profil_B_modra',('#2f5bb0','#13285a'),'#ffffff','#ffffff')
# preview: both as circles, big and small, side by side on gray
pv=Image.new('RGB',(1400,620),'#f2f2f2'); d=ImageDraw.Draw(pv)
for i,n in enumerate(['profil_A_biela','profil_B_modra']):
    im=Image.open(n+'.png').convert('RGB')
    for size,(x,y) in [(420,(60+i*700,60)),(150,(520+i*700,190)),(64,(560+i*700,380))]:
        t=im.resize((size,size),Image.LANCZOS); m=Image.new('L',(size*4,size*4),0)
        ImageDraw.Draw(m).ellipse((0,0,size*4-1,size*4-1),fill=255); m=m.resize((size,size),Image.LANCZOS)
        pv.paste(t,(x,y),m)
    d.text((60+i*700,520),['A – biela','B – modrá'][i],fill='#333',font=__import__('PIL.ImageFont',fromlist=['x']).truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',40))
pv.save('nahlad.png')
