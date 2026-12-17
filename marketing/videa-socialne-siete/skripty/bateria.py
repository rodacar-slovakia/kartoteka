#!/usr/bin/env python3
"""RODACAR – „Vedeli ste, že…“ o batérii VZV (grafika + 1 fotka). Výstup: out_bat/video_bez_zvuku.mp4"""
import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H, FPS = R.W, R.H, R.FPS
BLUE, YELLOW = R.BLUE, R.YELLOW
DARK = (12, 24, 66)
GREEN, RED, ORANGE = (46, 184, 92), (226, 60, 50), (245, 160, 30)
OUT = os.path.join(R.HERE, 'out_bat')
os.makedirs(OUT, exist_ok=True)
BRAND = Image.fromarray(R.brand_layer())

# pozadie (statické)
bg = Image.new('RGB', (W, H), DARK)
d0 = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    d0.line([(0, y), (W, y)], fill=tuple(int(DARK[i] * (1 - t) + BLUE[i] * t) for i in range(3)))
bg.paste(BRAND, (0, 0), BRAND)


def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)


def text_c(d, y, txt, size, col='white', w=b'ExtraBold', maxw=W - 140, lh=None):
    f = R.font(size, w)
    lines = R.wrap(d, txt, f, maxw)
    lh = lh or int(size * 1.22)
    for i, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=f)) / 2, y + i * lh), ln, font=f, fill=col)
    return y + len(lines) * lh


def battery(d, cx, cy, level, scale=1.0, plug=0.0):
    """Batéria: telo, póly, náplň podľa úrovne (0–1), farba podľa zóny; plug 0–1 = kábel sa zasúva."""
    bw, bh = int(360 * scale), int(560 * scale)
    x0, y0 = cx - bw // 2, cy - bh // 2
    for px in (x0 + bw * 0.25, x0 + bw * 0.75):
        d.rounded_rectangle([px - 34 * scale, y0 - 40 * scale, px + 34 * scale, y0 + 6], 8, fill=(200, 205, 215))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], int(36 * scale), fill=(30, 40, 80), outline='white', width=int(10 * scale))
    col = GREEN if level > 0.3 else (ORANGE if level >= 0.2 else RED)
    pad = int(26 * scale)
    fill_h = int((bh - 2 * pad) * level)
    if fill_h > 0:
        d.rounded_rectangle([x0 + pad, y0 + bh - pad - fill_h, x0 + bw - pad, y0 + bh - pad], int(18 * scale), fill=col)
    f = R.font(int(96 * scale))
    t = f'{round(level * 100)} %'
    d.text((cx - d.textlength(t, font=f) / 2, cy - 60 * scale), t, font=f, fill='white')
    if plug > 0:  # kábel nabíjačky zľava
        px = x0 - 260 * scale + 230 * scale * ease(plug)
        y = y0 - 20 * scale
        d.line([(0, y), (px, y)], fill=YELLOW, width=int(14 * scale))
        d.rounded_rectangle([px - 10, y - 30 * scale, px + 60 * scale, y + 30 * scale], 10, fill=YELLOW)


def counter(d, y, val, label='cyklov'):
    f = R.font(150); fl = R.font(52, b'Bold')
    t = f'{val:,}'.replace(',', ' ')
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=YELLOW)
    d.text(((W - d.textlength(label, font=fl)) / 2, y + 175), label, font=fl, fill='white')


K = 1.6  # spomalenie animácií (1.6× dlhšie)


def scene(name, dur, draw, anim=None):
    """anim = dĺžka animácie (pri tempe K); zvyšok scény drží posledný obraz, aby sa text dal prečítať a pochopiť."""
    path = os.path.join(OUT, name)
    p = R.ffmpeg_out(path + '.tmp.mp4')
    n = int(round(dur * FPS))
    for i in range(n):
        im = bg.copy(); d = ImageDraw.Draw(im)
        t = i / FPS if anim is None else min(i / FPS, anim)
        draw(d, t / K)
        p.stdin.write(np.array(im)[:, :, ::-1].tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.rename(path + '.tmp.mp4', path)
    return path


def s1(d, t):  # háčik
    a = ease(t / 0.5)
    f = R.font(int(120 * (0.7 + 0.3 * a)))
    tx = 'Vedeli ste, že…'
    d.text(((W - d.textlength(tx, font=f)) / 2, 300), tx, font=f, fill=YELLOW)
    if t > 0.6:
        text_c(d, 470, 'každé pripojenie k nabíjačke uberie batérii jeden cyklus?', 70)
    battery(d, W // 2, 1250, 0.6, 0.9, plug=(t - 1.0) / 0.8 if t > 1.0 else 0)
    if t > 1.8:
        v = 1500 if t < 2.3 else 1499
        f2 = R.font(90); s = f'{v:,}'.replace(',', ' ') + ' → ' if False else f'{v:,}'.replace(',', ' ')
        col = YELLOW if v == 1499 else 'white'
        d.text(((W - d.textlength(s, font=f2)) / 2, 1640), s, font=f2, fill=col)
        fl = R.font(44, b'Bold'); lb = 'cyklov'
        d.text(((W - d.textlength(lb, font=fl)) / 2, 1745), lb, font=fl, fill='white')


def s2(d, t):  # 1 500 cyklov
    text_c(d, 330, 'Nová trakčná batéria má asi', 72)
    v = int(1500 * ease(t / 1.4))
    counter(d, 560, v)
    if t > 1.6:
        text_c(d, 1000, 'Pri nabíjaní raz denne vydrží až 5 rokov.', 66, col='white')
    battery(d, W // 2, 1520, 1.0, 0.55)


def s3(d, t):  # dobíjanie po kúskoch
    text_c(d, 300, 'Dobíjanie po kúskoch počas dňa', 76, col=YELLOW)
    k = int(t / 0.55)  # každých 0,55 s jedno pripojenie
    ph = (t % 0.55) / 0.55
    lvl = 0.55 + 0.12 * (ph if ph < 0.5 else 1 - ph) * 2
    battery(d, W // 2, 1030, lvl, 0.8, plug=1.0 if ph < 0.6 else 0.0)
    counter(d, 1390, 1499 - k)
    if t > 1.5:
        text_c(d, 1680, '= viac cyklov = kratšia životnosť', 60)


def s4(d, t):  # nabíjať pri 20–30 %
    text_c(d, 290, 'Nabíjajte, keď klesne na', 70)
    text_c(d, 390, '20 – 30 %', 120, col=YELLOW)
    if t < 2.2:
        lvl = 1.0 - 0.75 * ease(t / 2.0); plug = 0
    else:
        lvl = 0.25 + 0.75 * ease((t - 2.4) / 1.4); plug = (t - 2.2) / 0.4
    battery(d, W // 2, 1100, lvl, 0.85, plug=plug)
    if t > 2.4:
        text_c(d, 1560, 'a nechajte ju nabiť úplne.', 70)


def endcard(path):
    R.endcard_png(path)
    im = Image.open(path); d = ImageDraw.Draw(im)
    # nadpis nad logom namiesto prázdneho miesta hore
    d.rectangle([0, 60, W, 220], fill='white')
    text_c(d, 110, 'Servis a výmena trakčných batérií', 46, col=R.BLUE, maxw=W - 80)
    im.save(path)


if __name__ == '__main__':
    # dĺžky podľa počtu slov: text na obrazovke tak dlho, aby sa dal pomaly prečítať dvakrát (cca 0,6 s/slovo + rezerva)
    files = [scene('b1.mp4', 8.5, s1, 3.4 * K), scene('b2.mp4', 10.0, s2, 3.8 * K), scene('b3.mp4', 8.0, s3, 4.2 * K), scene('b4.mp4', 10.0, s4, 4.4 * K)]
    sc = {'img': 'foto_bat/voda.jpg', 'dur': 7.5, 'cap_y': 560, 'text': 'Destilovanú vodu dolievajte až po nabití.',
          'zoom': [1.0, 1.08], 'c0': [0.68, 0.5], 'step': 'Platí pre olovené batérie', 'plain': True}
    f5 = os.path.join(OUT, 'b5.mp4'); R.render_photo(sc, f5, R.brand_layer()); files.append(f5)
    # poznámka do fotky
    png = os.path.join(OUT, 'endcard.png'); endcard(png)
    f6 = os.path.join(OUT, 'b6.mp4'); R.render_still(png, 8.0, f6); files.append(f6)
    with open(os.path.join(OUT, 'list.txt'), 'w') as fl:
        fl.writelines(f"file '{f}'\n" for f in files)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(OUT, 'list.txt'),
                    '-c', 'copy', os.path.join(OUT, 'video_bez_zvuku.mp4')], check=True)
    print('hotovo')
