#!/usr/bin/env python3
"""RODACAR – video z fotiek (9:16). Použitie: python3 render.py <scenar.json> <vystup_dir>"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BLUE = (31, 58, 147)       # modrá z loga
YELLOW = (255, 196, 0)
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_TXT = os.path.join(HERE, 'h/word/media/image1.png')     # „Rodacar Slovakia, s.r.o.“
LOGO_VZV = os.path.join(HERE, 'h/word/media/image2.jpeg')    # kresba vozíka
ENC = ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS)]


def font(size, weight=b'ExtraBold'):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def wrap(draw, text, f, maxw):
    lines, cur = [], ''
    import re
    text = re.sub(r'(?<=\s)([aiouszkvAIOUSZKV]) ', '\\1\u00a0', ' ' + text).strip()
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def caption_plain(text, step=None):
    """Titulok bez pozadia: modrý text s bielym obrysom (na svetlý podklad), poznámka menším písmom."""
    img = Image.new('RGBA', (W, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(84)
    lines = wrap(d, text, f, W - 160)
    y = 700 - 104 * len(lines) - 20
    for i, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + i * 104), ln, font=f, fill=BLUE,
               stroke_width=5, stroke_fill='white')
    if step:
        fs = font(46, b'Bold')
        d.text(((W - d.textlength(step, font=fs)) / 2, y - 80), step, font=fs, fill=(70, 70, 70),
               stroke_width=4, stroke_fill='white')
    return np.array(img)


def caption_layer(text, step=None):
    """Titulok: modrý pás s bielym textom, voliteľne žltý štítok s krokom."""
    img = Image.new('RGBA', (W, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(74)
    lines = wrap(d, text, f, W - 200)
    lh = 92
    box_h = lh * len(lines) + 70
    y0 = 700 - box_h - 20
    d.rounded_rectangle([50, y0, W - 50, y0 + box_h], 28, fill=BLUE + (235,))
    d.rectangle([50, y0 + 22, 62, y0 + box_h - 22], fill=YELLOW + (255,))
    for i, ln in enumerate(lines):
        d.text((100, y0 + 35 + i * lh), ln, font=f, fill='white')
    if step:
        fs = font(44)
        tw = d.textlength(step, font=fs)
        d.rounded_rectangle([50, y0 - 86, 50 + tw + 56, y0 - 14], 20, fill=YELLOW + (255,))
        d.text((78, y0 - 78), step, font=fs, fill=BLUE)
    return np.array(img)


def brand_layer():
    """Biely štítok hore: modrý piktogram VZV + logo z hlavičky CP."""
    vzv = Image.open(LOGO_VZV).convert('RGB')
    vh = 96
    vzv = vzv.resize((int(vzv.width * vh / vzv.height), vh), Image.LANCZOS)
    lg = Image.open(LOGO_TXT).convert('RGBA')
    lw = 560
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    pw = vzv.width + lw + 90
    img = Image.new('RGBA', (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0 = (W - pw) // 2
    d.rounded_rectangle([x0, 50, x0 + pw, 50 + vh + 30], 26, fill=(255, 255, 255, 240))
    img.paste(vzv, (x0 + 25, 65))
    img.alpha_composite(lg, (x0 + 45 + vzv.width, 65 + (vh - lg.height) // 2))
    return np.array(img)


def blend(frame, layer, y, a):
    if a <= 0: return
    h = layer.shape[0]
    rgb = layer[:, :, :3][:, :, ::-1].astype(np.float32)
    al = layer[:, :, 3:4].astype(np.float32) / 255 * a
    roi = frame[y:y + h].astype(np.float32)
    frame[y:y + h] = (roi * (1 - al) + rgb * al).astype(np.uint8)


def prep_photo(sc):
    im = cv2.imread(os.path.join(HERE, sc['img']))
    for (x0, y0, x1, y1) in sc.get('blur', []):
        im[y0:y1, x0:x1] = cv2.GaussianBlur(im[y0:y1, x0:x1], (0, 0), 25)
    return im


def ffmpeg_out(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                             '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + ENC + [path], stdin=subprocess.PIPE)


def render_photo(sc, path, brand):
    im = prep_photo(sc)
    ih, iw = im.shape[:2]
    # časť fotky, ktorá sa má ukázať: vyska v pomere (crop_h), stred (cx, cy) v pomere
    ch = sc.get('crop_h', 1.0) * ih
    base = H / ch
    z0, z1 = sc.get('zoom', [1.0, 1.08])
    cx0, cy0 = sc.get('c0', [0.5, 0.5]); cx1, cy1 = sc.get('c1', [cx0, cy0])
    capf = caption_plain if sc.get('plain') else caption_layer
    cap = capf(sc['text'], sc.get('step')) if sc.get('text') else None
    n = int(round(sc['dur'] * FPS))
    p = ffmpeg_out(path + '.tmp.mp4')
    for i in range(n):
        t = i / max(n - 1, 1)
        e = t * t * (3 - 2 * t)
        s = base * (z0 + (z1 - z0) * e)
        cx = (cx0 + (cx1 - cx0) * e) * iw; cy = (cy0 + (cy1 - cy0) * e) * ih
        # nedovoliť prázdne okraje
        cx = min(max(cx, W / 2 / s), iw - W / 2 / s); cy = min(max(cy, H / 2 / s), ih - H / 2 / s)
        M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
        fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        blend(fr, brand, 0, 1.0)
        if cap is not None:
            ts = i / FPS - 0.15
            a = min(max(ts / 0.35, 0), 1)
            yoff = int((1 - a) * 40)
            blend(fr, cap, sc.get('cap_y', H - 760) + yoff, a)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    assert p.returncode == 0
    os.rename(path + '.tmp.mp4', path)


def endcard_png(path):
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 26], fill=BLUE); d.rectangle([0, H - 26, W, H], fill=BLUE)
    vzv = Image.open(LOGO_VZV).convert('RGB')
    vzv = vzv.resize((520, int(vzv.height * 520 / vzv.width)), Image.LANCZOS)
    img.paste(vzv, ((W - 520) // 2, 230))
    lg = Image.open(LOGO_TXT).convert('RGBA')
    lg = lg.resize((960, int(lg.height * 960 / lg.width)), Image.LANCZOS)
    img.paste(lg, ((W - 960) // 2, 730), lg)
    y = 880

    def center(t, f, col, yy):
        d.text(((W - d.textlength(t, font=f)) / 2, yy), t, font=f, fill=col)
    center('Vysokozdvižné vozíky', font(64), BLUE, y)
    center('a manipulačná technika', font(64), BLUE, y + 80)
    d.rectangle([(W - 140) // 2, y + 190, (W + 140) // 2, y + 200], fill=YELLOW)
    fs = font(40, b'SemiBold')
    # služby vždy celým názvom (napr. „Školenia obsluhy“, nie „Školenia“)
    center('Predaj • Prenájom • Výkup • Servis • Preprava', fs, (60, 60, 60), y + 230)
    center('STK • Revízie LPG • Školenia obsluhy', fs, (60, 60, 60), y + 290)
    # kontaktný pás
    d.rounded_rectangle([70, y + 420, W - 70, y + 830], 34, fill=BLUE)
    center('+421 905 605 880', font(78), 'white', y + 470)
    center('servis@rodacar.sk', font(58, b'Bold'), YELLOW, y + 600)
    center('www.rodacar-slovakia.sk', font(52, b'Bold'), 'white', y + 700)
    img.save(path)


def render_still(png, dur, path):
    tmp = path + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', png, '-vf',
                    f'format=yuv420p,loop=-1:1,trim=duration={dur},fade=t=in:st=0:d=0.4'] + ENC + [tmp], check=True)
    os.rename(tmp, path)


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    brand = brand_layer()
    only = set(sys.argv[3:])           # voliteľne: len vybrané scény (čísla)
    files = []
    for k, sc in enumerate(spec['scenes']):
        f = os.path.join(out, f'sc{k:02d}.mp4'); files.append(f)
        if only and str(k) not in only and os.path.exists(f):
            continue
        if sc.get('endcard'):
            png = os.path.join(out, 'endcard.png'); endcard_png(png); render_still(png, sc['dur'], f)
        else:
            render_photo(sc, f, brand)
        print('hotové', f, flush=True)
    with open(os.path.join(out, 'list.txt'), 'w') as fl:
        fl.writelines(f"file '{os.path.abspath(f)}'\n" for f in files)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i',
                    os.path.join(out, 'list.txt'), '-c', 'copy', os.path.join(out, 'video_bez_zvuku.mp4')], check=True)


if __name__ == '__main__':
    main()


def render_outro(png, dur, path, effect='iris', out_len=1.8):
    """Koncová karta: najprv drží, posledných out_len s stmievanie. Efekty (striedať): 'iris' (zmenšujúci sa kruh),
    'fade' (stmavnutie), 'blinds' (pásy zhora nadol), 'zoom' (priblíženie + stmavnutie)."""
    base = cv2.imread(png)
    n = int(round(dur * FPS)); k0 = n - int(round(out_len * FPS))
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2).astype(np.float32)
    rmax = float(dist.max())
    p = ffmpeg_out(path + '.tmp.mp4')
    for i in range(n):
        if i < k0:
            fr = base if i >= 12 else cv2.convertScaleAbs(base, alpha=i / 12)   # krátky nábeh
        else:
            t = (i - k0) / max(n - k0 - 1, 1)
            e = t * t * (3 - 2 * t)
            if effect == 'iris':
                r = rmax * (1 - e)
                m = np.clip(r - dist, 0, 1)[..., None]
                fr = (base * m).astype(np.uint8)
            elif effect == 'blinds':
                fr = base.copy(); band = H // 12
                for b in range(12):
                    hcut = int(band * e)
                    fr[b * band:b * band + hcut] = 0
            elif effect == 'zoom':
                s = 1 + 0.25 * e
                M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
                fr = cv2.convertScaleAbs(cv2.warpAffine(base, M, (W, H)), alpha=1 - e)
            else:
                fr = cv2.convertScaleAbs(base, alpha=1 - e)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.rename(path + '.tmp.mp4', path)
