"""Põe os quadros do site dentro de um celular, sobre o fundo da marca, com a legenda acima."""
import sys, glob, os, re
sys.argv = sys.argv[:1] + sys.argv[1:]
import premium as P
from premium import *
from film2 import CAPS, FPS
P.H = 1920
SRC = 'frames2'; OUT = 'frames2c'; os.makedirs(OUT, exist_ok=True)
SW, SH = 828, 1472; SX, SY = (1080 - SW) // 2, 400
bg = P.warm_bg(31, glow=(540, 1150), glow_r=760).convert('RGB')
# celular
ph = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(ph)
sh = Image.new('RGBA', (1080, 1920)); ImageDraw.Draw(sh).rounded_rectangle([SX - 22, SY - 4, SX + SW + 22, SY + SH + 40], 78, fill=(0, 0, 0, 200))
bgc = bg.convert('RGBA'); bgc.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
d.rounded_rectangle([SX - 18, SY - 18, SX + SW + 18, SY + SH + 18], 74, fill=(18, 16, 15, 255), outline=(70, 60, 52, 255), width=3)
bgc.alpha_composite(ph); bgc.alpha_composite(ph)
d2 = ImageDraw.Draw(bgc)
BASE = bgc
MASK = rounded_mask((SW, SH), 56)
fk = F('semi', 30); fc = F('xb', 58)
def caption_at(t):
    for a, z, txt in CAPS:
        if a <= t < z: return txt, max(0, min(1, (t - a) / .3, (z - t) / .25 if z < 34 else 1))
    return '', 0
files = sorted(glob.glob(f'{SRC}/f*.jpg'))
for f in files:
    i = int(re.findall(r'f(\d+)', f)[-1]); t = i / FPS
    c = BASE.copy(); scr = Image.open(f).convert('RGB')
    if scr.size != (SW, SH): scr = scr.resize((SW, SH), Image.LANCZOS)
    c.paste(scr, (SX, SY), MASK)
    txt, a = caption_at(t)
    lay = Image.new('RGBA', (1080, 400)); ld = ImageDraw.Draw(lay)
    tracked(ld, ((1080 - tracked_len(ld, 'LOJA ONLINE 3DON', fk, 8)) / 2, 70), 'LOJA ONLINE 3DON', fk, OR2, 8)
    if txt:
        lines = wrap(ld, txt, fc, 960); y = 128 + (2 - len(lines)) * 34
        tl = Image.new('RGBA', (1080, 400)); td = ImageDraw.Draw(tl)
        for ln in lines: td.text((540, y), ln, font=fc, fill=WH, anchor='ma'); y += 70
        tl.putalpha(tl.getchannel('A').point(lambda v: int(v * a)))
        lay.alpha_composite(tl, (0, int((1 - a) * 14)))
    c.alpha_composite(lay)
    c.convert('RGB').save(f'{OUT}/f{i:04d}.jpg', quality=92)
print(len(files))
