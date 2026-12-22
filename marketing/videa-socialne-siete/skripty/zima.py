#!/usr/bin/env python3
"""RODACAR – „Zima a vysokozdvižný vozík“ (grafika). Výstup: out_zima/video_bez_zvuku.mp4
Tempo: animácia, potom obraz drží, aby sa text dal prečítať a pochopiť (cca 0,6–1 s na slovo)."""
import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
import render as R
import bateria as B

W, H, FPS = R.W, R.H, R.FPS
BLUE, YELLOW, WHITE = R.BLUE, R.YELLOW, (255, 255, 255)
ICE = (150, 210, 255)
OUT = os.path.join(R.HERE, 'out_zima')
os.makedirs(OUT, exist_ok=True)
ease, text_c = B.ease, B.text_c


def snow(d, t, n=45):
    """Padajúci sneh (deterministický)."""
    rng = np.random.default_rng(7)
    xs = rng.uniform(0, W, n); sp = rng.uniform(40, 110, n); r = rng.uniform(2.5, 6, n); ph = rng.uniform(0, H, n)
    for i in range(n):
        y = (ph[i] + sp[i] * t) % (H + 40) - 20
        x = xs[i] + 18 * math.sin(t * 0.8 + i)
        d.ellipse([x - r[i], y - r[i], x + r[i], y + r[i]], fill=(160, 185, 230))


def thermometer(d, cx, cy, temp, scale=1.0):
    """Teplomer: temp od +30 do −20 °C."""
    h, w = 520 * scale, 70 * scale
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], int(w / 2), fill=(30, 40, 80), outline='white', width=int(8 * scale))
    d.ellipse([cx - 70 * scale, y0 + h - 40 * scale, cx + 70 * scale, y0 + h + 100 * scale], fill=(30, 40, 80), outline='white', width=int(8 * scale))
    frac = (temp + 20) / 50
    col = (226, 60, 50) if temp > 10 else ICE
    top = y0 + h - 20 * scale - (h - 60 * scale) * frac
    d.rounded_rectangle([cx - 18 * scale, top, cx + 18 * scale, y0 + h + 20 * scale], int(18 * scale), fill=col)
    d.ellipse([cx - 50 * scale, y0 + h - 20 * scale, cx + 50 * scale, y0 + h + 80 * scale], fill=col)
    f = R.font(int(70 * scale))
    t = f'{round(temp):+d} °C'.replace('+0', '0').replace('-', '−')
    d.text((cx + 70 * scale, cy - 40 * scale), t, font=f, fill='white')


def snowflake(d, cx, cy, s, col=ICE, wdt=10):
    for k in range(6):
        a = k * math.pi / 3
        x, y = cx + s * math.cos(a), cy + s * math.sin(a)
        d.line([(cx, cy), (x, y)], fill=col, width=wdt)
        for b in (-0.5, 0.5):
            bx, by = cx + 0.6 * s * math.cos(a), cy + 0.6 * s * math.sin(a)
            d.line([(bx, by), (bx + 0.3 * s * math.cos(a + b), by + 0.3 * s * math.sin(a + b))], fill=col, width=wdt)


def house(d, cx, cy, s, col=YELLOW):
    d.polygon([(cx - s, cy), (cx, cy - s * 0.8), (cx + s, cy)], outline=col, width=12)
    d.rectangle([cx - s * 0.75, cy, cx + s * 0.75, cy + s * 0.9], outline=col, width=12)


def drop(d, cx, cy, s, col):
    d.polygon([(cx, cy - s), (cx - s * 0.6, cy + s * 0.1), (cx + s * 0.6, cy + s * 0.1)], fill=col)
    d.ellipse([cx - s * 0.6, cy - s * 0.35, cx + s * 0.6, cy + s * 0.85], fill=col)


def tire(d, cx, cy, s, rot):
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=(25, 25, 30), outline='white', width=8)
    d.ellipse([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5], fill=(120, 125, 135))
    for k in range(12):
        a = rot + k * math.pi / 6
        d.line([(cx + s * 0.75 * math.cos(a), cy + s * 0.75 * math.sin(a)),
                (cx + s * 0.97 * math.cos(a), cy + s * 0.97 * math.sin(a))], fill=(70, 70, 80), width=18)


def scene(name, dur, draw, anim):
    path = os.path.join(OUT, name)
    p = R.ffmpeg_out(path + '.tmp.mp4')
    for i in range(int(round(dur * FPS))):
        t = i / FPS
        im = B.bg.copy(); d = ImageDraw.Draw(im)
        snow(d, t)                         # sneh beží stále
        draw(d, min(t, anim))              # animácia, potom drží
        p.stdin.write(np.array(im)[:, :, ::-1].tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.rename(path + '.tmp.mp4', path)
    return path


def z1(d, t):  # háčik: kapacita v mraze
    f = R.font(118)
    tx = 'Vedeli ste, že…'
    d.text(((W - d.textlength(tx, font=f)) / 2, 290), tx, font=f, fill=YELLOW)
    if t > 0.8:
        text_c(d, 450, 'pri −20 °C má olovená batéria len asi 55 % kapacity?', 70)
    temp = 30 - 50 * ease((t - 1.2) / 2.6)
    thermometer(d, 230, 1230, temp, 0.9)
    lvl = 1.0 - 0.45 * ease((t - 1.2) / 2.6)
    B.battery(d, 790, 1230, lvl, 0.75)


def z2(d, t):  # nabíjať v teple
    y = text_c(d, 290, 'Batériu nabíjajte v teple.', 84, col=YELLOW)
    if t > 0.8:
        text_c(d, y + 40, 'Studená batéria sa nemusí nabiť úplne. Nabíjanie môže skončiť predčasne.', 62)
    house(d, W // 2, 1150, 330)
    B.battery(d, W // 2, 1350, 0.3 + 0.7 * ease((t - 1.5) / 2.5), 0.55, plug=(t - 1.0) / 0.6 if t > 1.0 else 0)


def z3(d, t):  # LPG a diesel
    y = text_c(d, 290, 'LPG a diesel', 90, col=YELLOW)
    if t > 0.6:
        y2 = text_c(d, y + 40, 'Vypustiť kondenz z výparníka a vodu z odlučovača paliva.', 64)
        if t > 2.2:
            text_c(d, y2 + 40, 'Skontrolovať chladiacu zmes, aby nezamrzla.', 64)
    a = ease((t - 0.8) / 1.2)
    drop(d, 360, 1250, 130 * a, (90, 170, 255))
    snowflake(d, 740, 1250, 150 * ease((t - 2.2) / 1.0))


def z4(d, t):  # brzdy a pneumatiky
    y = text_c(d, 290, 'Brzdy a pneumatiky', 88, col=YELLOW)
    if t > 0.8:
        y2 = text_c(d, y + 40, 'Na mokrom a zamrznutom povrchu je brzdná dráha dlhšia.', 64)
        if t > 2.4:
            text_c(d, y2 + 40, 'Skontrolujte brzdy aj dezén pneumatík.', 64)
    tire(d, W // 2, 1300, 260, t * 1.5 if t < 2.4 else 3.6)
    # ľad pod kolesom
    d.rounded_rectangle([120, 1560, W - 120, 1600], 20, fill=ICE)


def z5(d, t):  # výzva – zimná servisná kontrola
    y = text_c(d, 270, 'Zimná servisná kontrola VZV', 84, col=YELLOW)
    text_c(d, y + 20, 'AKU, LPG aj diesel', 66)
    items = ['Motor a pohon', 'Batéria alebo LPG systém', 'Hydraulika a zdvih', 'Brzdy a prevodovka',
             'Riadenie a pneumatiky', 'Svetlá a bezpečnosť']
    f = R.font(56, b'Bold')
    for k, it in enumerate(items):
        tk = 0.6 + k * 0.45
        if t < tk: break
        y = 760 + k * 118
        d.rounded_rectangle([150, y, 210, y + 60], 12, outline=YELLOW, width=6)
        if t > tk + 0.2:
            d.line([(162, y + 30), (178, y + 46), (202, y + 12)], fill=YELLOW, width=9)
        d.text((240, y + 2), it, font=f, fill='white')
    if t > 3.6:
        text_c(d, 1520, 'Prídeme priamo k vám.', 74, col=YELLOW)


def endcard(path):
    R.endcard_png(path)
    im = Image.open(path); d = ImageDraw.Draw(im)
    d.rectangle([0, 60, W, 220], fill='white')
    text_c(d, 110, 'Zimná servisná kontrola VZV', 54, col=R.BLUE, maxw=W - 80)
    im.save(path)


if __name__ == '__main__':
    files = [scene('z1.mp4', 9.0, z1, 4.0), scene('z2.mp4', 9.5, z2, 4.0), scene('z3.mp4', 10.0, z3, 3.5),
             scene('z4.mp4', 9.5, z4, 3.0), scene('z5.mp4', 10.0, z5, 4.0)]
    png = os.path.join(OUT, 'endcard.png'); endcard(png)
    f6 = os.path.join(OUT, 'z6.mp4'); R.render_outro(png, 8.0, f6, 'iris'); files.append(f6)
    with open(os.path.join(OUT, 'list.txt'), 'w') as fl:
        fl.writelines(f"file '{f}'\n" for f in files)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(OUT, 'list.txt'),
                    '-c', 'copy', os.path.join(OUT, 'video_bez_zvuku.mp4')], check=True)
    print('hotovo')
