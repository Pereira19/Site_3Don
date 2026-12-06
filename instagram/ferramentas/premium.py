"""Modelo de arte 'premium' da 3DOn (fundo escuro quente, brilho laranja, título com script, selos, recortes de detalhe)."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

SP = '/tmp/claude-0/-home-claude/86e24c64-323f-51c9-806a-298b31474566/scratchpad'
IMG = f'{SP}/site3/img'
TF = f'{SP}/trofeu/fonts'
RF = f'{SP}/reel_site/fonts'
W, H = 1080, 1350
OR = (241, 131, 47); OR2 = (255, 160, 70); INK = (22, 16, 12); WH = (255, 255, 255)

def F(name, size):
    p = {'black': f'{TF}/Montserrat-Black.ttf', 'xb': f'{TF}/Montserrat-ExtraBold.ttf', 'bold': f'{TF}/Montserrat-Bold.ttf',
         'semi': f'{TF}/Montserrat-SemiBold.ttf', 'script': f'{RF}/Kaushan.ttf'}[name]
    return ImageFont.truetype(p, size)

LOGO_D = Image.open(f'{IMG}/logo-3don-dark-v2.png').convert('RGBA')

def tracked(d, xy, text, font, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track
    return x

def tracked_len(d, text, font, track):
    return sum(d.textlength(c, font=font) + track for c in text) - track

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def rounded_mask(size, r):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], r, fill=255); return m

def cover(im, size, focus=(0.5, 0.5)):
    w, h = size; s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = int((im.width - w) * focus[0]); y = int((im.height - h) * focus[1])
    return im.crop((x, y, x + w, y + h))

def enhance(im, sharp=True, contrast=1.05, sat=1.06, bright=1.0, clahe=1.3, denoise=0):
    a = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    if denoise: a = cv2.fastNlMeansDenoisingColored(a, None, denoise, denoise, 7, 21)
    if clahe:
        L, A, B = cv2.split(cv2.cvtColor(a, cv2.COLOR_BGR2LAB))
        L = cv2.createCLAHE(clipLimit=clahe, tileGridSize=(8, 8)).apply(L)
        a = cv2.cvtColor(cv2.merge([L, A, B]), cv2.COLOR_LAB2BGR)
    p = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
    p = ImageEnhance.Contrast(p).enhance(contrast); p = ImageEnhance.Color(p).enhance(sat); p = ImageEnhance.Brightness(p).enhance(bright)
    return p.filter(ImageFilter.UnsharpMask(1.4, 60, 2)) if sharp else p

def cutout(path):
    """Recorta produto em fundo branco (flood fill a partir das bordas)."""
    im = Image.open(path).convert('RGB'); a = np.array(im).astype(int)
    near = ((a.min(2) > 236) & ((a.max(2) - a.min(2)) < 20)).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = (~bg).astype(np.uint8) * 255
    alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    alpha = cv2.erode(alpha, np.ones((2, 2), np.uint8)); alpha = cv2.GaussianBlur(alpha, (0, 0), 1.0)
    # remove o "chão" cinza-claro de sombra que sobra (componentes muito claros e baixos)
    out = enhance(im).convert('RGBA'); out.putalpha(Image.fromarray(alpha))
    return out.crop(out.getbbox())

# ---------------- ícones de linha ----------------
def icon(d, kind, cx, cy, s, col=WH, w=3):
    r = s / 2
    P = lambda pts: [(cx + x * r, cy + y * r) for x, y in pts]
    if kind == 'star':
        pts = [(math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45), math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45)) for i in range(10)]
        d.line(P(pts + [pts[0]]), fill=col, width=w, joint='curve')
    elif kind == 'diamond':
        d.line(P([(-1, -.35), (-.5, -.85), (.5, -.85), (1, -.35), (0, .95), (-1, -.35), (1, -.35)]), fill=col, width=w, joint='curve')
        d.line(P([(-.5, -.85), (-.25, -.35), (0, .95), (.25, -.35), (.5, -.85)]), fill=col, width=w - 1)
    elif kind == 'gift':
        d.rectangle(P([(-.85, -.3), (.85, .95)]), outline=col, width=w); d.rectangle(P([(-1, -.6), (1, -.3)]), outline=col, width=w)
        d.line(P([(0, -.6), (0, .95)]), fill=col, width=w)
        d.arc([cx - r * .6, cy - r * 1.05, cx, cy - r * .55], 180, 360, fill=col, width=w); d.arc([cx, cy - r * 1.05, cx + r * .6, cy - r * .55], 180, 360, fill=col, width=w)
    elif kind == 'trophy':
        d.line(P([(-.6, -.9), (.6, -.9)]), fill=col, width=w)
        d.arc([cx - r * .6, cy - r * 1.5, cx + r * .6, cy + r * .2], 0, 180, fill=col, width=w)
        d.line(P([(-.6, -.9), (-.6, -.65)]), fill=col, width=w); d.line(P([(.6, -.9), (.6, -.65)]), fill=col, width=w)
        d.arc([cx - r * .95, cy - r * .9, cx - r * .45, cy - r * .2], 90, 270, fill=col, width=w); d.arc([cx + r * .45, cy - r * .9, cx + r * .95, cy - r * .2], 270, 90, fill=col, width=w)
        d.line(P([(0, .2), (0, .6)]), fill=col, width=w); d.rectangle(P([(-.45, .6), (.45, .9)]), outline=col, width=w)
    elif kind == 'truck':
        d.rectangle(P([(-1, -.6), (.25, .45)]), outline=col, width=w)
        d.line(P([(.25, -.25), (.65, -.25), (1, .1), (1, .45), (.25, .45)]), fill=col, width=w, joint='curve')
        for x in (-.55, .62): d.ellipse([cx + x * r - r * .22, cy + r * .45 - r * .22, cx + x * r + r * .22, cy + r * .45 + r * .22], outline=col, width=w, fill=INK)
    elif kind == 'cart':
        d.line(P([(-1, -.8), (-.7, -.8), (-.4, .4), (.75, .4), (.95, -.45), (-.6, -.45)]), fill=col, width=w, joint='curve')
        for x in (-.3, .6): d.ellipse([cx + x * r - r * .14, cy + r * .72 - r * .14, cx + x * r + r * .14, cy + r * .72 + r * .14], outline=col, width=w)
    elif kind == 'check':
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w); d.line(P([(-.45, 0), (-.1, .35), (.5, -.35)]), fill=col, width=w + 1, joint='curve')
    elif kind == 'snow':
        for k in range(3):
            a = math.radians(90 + k * 60); dx, dy = math.cos(a), math.sin(a)
            d.line(P([(-dx, -dy), (dx, dy)]), fill=col, width=w)
            for sgn in (1, -1):
                bx, by = dx * .6 * sgn, dy * .6 * sgn
                for t in (35, -35):
                    b = a + math.radians(t) + (math.pi if sgn < 0 else 0)
                    d.line(P([(bx, by), (bx + math.cos(b) * .3, by + math.sin(b) * .3)]), fill=col, width=w - 1)
    elif kind == 'users':
        d.ellipse([cx - r * .5, cy - r * .95, cx + r * .1, cy - r * .35], outline=col, width=w)
        d.arc([cx - r * .95, cy - r * .2, cx + r * .55, cy + r * 1.3], 180, 360, fill=col, width=w)
        d.ellipse([cx + r * .25, cy - r * .7, cx + r * .75, cy - r * .2], outline=col, width=w)
        d.arc([cx + r * .05, cy - r * .05, cx + r * 1.05, cy + r * .95], 200, 340, fill=col, width=w)
    elif kind == 'chat':
        d.rounded_rectangle(P([(-1, -.8), (1, .45)]), int(r * .3), outline=col, width=w); d.line(P([(-.5, .45), (-.65, .95), (0, .45)]), fill=col, width=w)
        for x in (-.45, 0, .45): d.ellipse([cx + x * r - 3, cy - r * .18 - 3, cx + x * r + 3, cy - r * .18 + 3], fill=col)
    elif kind == 'eye':
        d.arc([cx - r, cy - r * .9, cx + r, cy + r * 1.1], 200, 340, fill=col, width=w); d.arc([cx - r, cy - r * 1.1, cx + r, cy + r * .9], 20, 160, fill=col, width=w)
        d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], outline=col, width=w)
    elif kind == 'tag':
        d.line(P([(-.95, -.95), (.05, -.95), (.95, -.05), (-.05, .95), (-.95, .05), (-.95, -.95)]), fill=col, width=w, joint='curve')
        d.ellipse([cx - r * .55 - 4, cy - r * .55 - 4, cx - r * .55 + 4, cy - r * .55 + 4], outline=col, width=w - 1)
    elif kind == 'wrench':
        d.line(P([(-.75, .75), (.2, -.2)]), fill=col, width=w + 3)
        d.arc([cx - r * .1, cy - r * 1.0, cx + r * .9, cy + r * .0], 120, 420 - 60, fill=col, width=w + 1)
    elif kind == 'heart':
        d.line(P([(0, .9), (-.85, 0), (-.95, -.4), (-.7, -.85), (-.25, -.85), (0, -.45), (.25, -.85), (.7, -.85), (.95, -.4), (.85, 0), (0, .9)]), fill=col, width=w, joint='curve')
    elif kind == 'bolt':
        d.line(P([(.2, -1), (-.55, .1), (0, .1), (-.2, 1), (.55, -.15), (0, -.15), (.2, -1)]), fill=col, width=w, joint='curve')
    elif kind == 'pin':
        d.ellipse([cx - r * .7, cy - r, cx + r * .7, cy + r * .35], outline=col, width=w); d.line(P([(-.6, -.05), (0, 1), (.6, -.05)]), fill=col, width=w, joint='curve')
        d.ellipse([cx - r * .22, cy - r * .55, cx + r * .22, cy - r * .1], outline=col, width=w - 1)

# ---------------- traço laranja (pincel) ----------------
def swoosh(c, p0, p1, p2, w0, w1, col=OR, n=120):
    lay = Image.new('RGBA', c.size); d = ImageDraw.Draw(lay)
    for i in range(n + 1):
        t = i / n; x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]; y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        r = (w0 + (w1 - w0) * t) * (math.sin(math.pi * min(1, t * 1.15)) ** .5 if t < .87 else 1) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(.6)))

# ---------------- fundos ----------------
def warm_bg(seed=1, glow=(360, 760), glow_r=520):
    rnd = random.Random(seed)
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([34, 22, 14]), np.array([9, 7, 6])
    base = (top * (1 - y[..., None]) + bot * y[..., None]) * np.ones((1, W, 1))
    c = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
    bok = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bok)
    for _ in range(26):
        x, yy, r = rnd.randint(-40, W + 40), rnd.randint(-40, 640), rnd.randint(18, 70)
        col = rnd.choice([(255, 170, 80), (255, 200, 120), (240, 120, 40), (255, 220, 160)])
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=col + (rnd.randint(25, 70),))
    c.alpha_composite(bok.filter(ImageFilter.GaussianBlur(14)))
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
    gd.ellipse([glow[0] - glow_r, glow[1] - glow_r * .8, glow[0] + glow_r, glow[1] + glow_r * .8], fill=OR + (120,))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(150)))
    return c

def table(c, y0=915):
    a = np.zeros((H - y0, W, 4), np.uint8); t = np.linspace(0, 1, H - y0)[:, None]
    col = np.array([92, 56, 30]) * (1 - t) + np.array([30, 19, 11]) * t
    a[..., :3] = (col[:, None, :] * np.ones((1, W, 1))).astype(np.uint8); a[..., 3] = 255
    rnd = np.random.default_rng(3); streak = (rnd.normal(0, 1, (H - y0, 1)) * 6).repeat(W, 1)
    streak = cv2.GaussianBlur(streak.astype(np.float32), (0, 0), sigmaX=40, sigmaY=1.2)
    a[..., :3] = np.clip(a[..., :3] + streak[..., None], 0, 255).astype(np.uint8)
    t_im = Image.fromarray(a, 'RGBA'); c.alpha_composite(t_im, (0, y0))
    d = ImageDraw.Draw(c); d.line([(0, y0), (W, y0)], fill=(140, 90, 50, 255), width=2)
    sh = Image.new('RGBA', (W, 60)); ImageDraw.Draw(sh).rectangle([0, 0, W, 60], fill=(0, 0, 0, 90)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, y0 - 6))

def coaster(c, cx, cy, rx, ry):
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - rx - 10, cy - ry + 18, cx + rx + 10, cy + ry + 34], fill=(0, 0, 0, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); c.alpha_composite(lay)
    d = ImageDraw.Draw(c)
    d.ellipse([cx - rx, cy - ry + 14, cx + rx, cy + ry + 14], fill=(70, 40, 20, 255))            # lateral
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(150, 98, 55, 255), outline=(95, 58, 30, 255), width=6)
    for k in range(1, 6):
        f = 1 - k * .15; d.ellipse([cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f], outline=(125, 80, 44, 255), width=2)

def place_product(c, prod, box, coaster_on=True):
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    s = min(bw / prod.width, bh / prod.height); p = prod.resize((int(prod.width * s), int(prod.height * s)), Image.LANCZOS)
    cx = (x0 + x1) // 2; by = y1
    if coaster_on: coaster(c, cx, by - 6, int(p.width * .58) + 30, 46)
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).ellipse([cx - p.width * .45, by - 22, cx + p.width * .45, by + 12], fill=(0, 0, 0, 170))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    c.alpha_composite(p, (cx - p.width // 2, by - p.height))

def photo_card(c, im, box, r=34, border=6, focus=(0.5, 0.5)):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 18, x1 + 8, y1 + 22], r, fill=(0, 0, 0, 170))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    ph = cover(im.convert('RGB'), (w, h), focus); c.paste(ph, (x0, y0), rounded_mask((w, h), r))
    ImageDraw.Draw(c).rounded_rectangle([x0, y0, x1, y1], r, outline=OR, width=border)

def detail_card(c, d, item, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 10, x1 + 4, y1 + 12], 26, fill=(0, 0, 0, 150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if item.get('num'):
        ImageDraw.Draw(c).rounded_rectangle([x0, y0, x1, y1], 26, fill=(36, 26, 19))
        d.text((x0 + 26, y0 + h / 2), item['num'], font=F('black', 96), fill=OR, anchor='lm')
        ly = y0 + h / 2 - 15 * len(wrap(d, item['text'], F('xb', 25), w - 120))
        for ln in wrap(d, item['text'], F('xb', 25), w - 120):
            d.text((x0 + 100, ly), ln, font=F('xb', 25), fill=WH); ly += 31
    else:
        im = item['img']; bx = item.get('box')
        if bx: im = im.crop((int(bx[0] * im.width), int(bx[1] * im.height), int(bx[2] * im.width), int(bx[3] * im.height)))
        ph = cover(im.convert('RGB'), (w, h), item.get('focus', (.5, .5))); c.paste(ph, (x0, y0), rounded_mask((w, h), 26))
    ImageDraw.Draw(c).rounded_rectangle([x0, y0, x1, y1], 26, outline=OR, width=5)
    if item.get('label'):
        f = F('xb', 19); t = item['label'].upper(); tw = d.textlength(t, font=f) + 34
        d.rounded_rectangle([x0 + (w - tw) / 2, y1 - 22, x0 + (w + tw) / 2, y1 + 14], 18, fill=OR)
        d.text((x0 + w / 2, y1 - 4), t, font=f, fill=INK, anchor='mm')

def fit_font(d, text, kind, maxw, start, minsz=40):
    s = start
    while s > minsz and d.textlength(text, font=F(kind, s)) > maxw: s -= 2
    return F(kind, s)

# ---------------- arte completa ----------------
def premium(out, *, top, script, sub, features, details, benefits, tagline, product=None, photo=None, photo_focus=(.5, .5),
            price=None, tag=None, seed=1, contact='loja3don.com.br  •  WhatsApp (33) 99703-2346  •  Frete grátis em Teófilo Otoni'):
    c = warm_bg(seed)
    if product is not None:
        table(c, 905)
    else:
        if photo is not None:
            bgp = cover(photo.convert('RGB'), (W, H)).filter(ImageFilter.GaussianBlur(38))
            bgp = ImageEnhance.Brightness(bgp).enhance(.38).convert('RGBA'); bgp.putalpha(150); c.alpha_composite(bgp)
    d = ImageDraw.Draw(c)
    # logo
    lw = 330; lg = LOGO_D.resize((lw, int(LOGO_D.height * lw / LOGO_D.width)), Image.LANCZOS); c.alpha_composite(lg, (44, 40))
    # título
    ft = fit_font(d, top, 'black', 640, 96)
    d.text((54, 168), top, font=ft, fill=WH)
    fs = fit_font(d, script, 'script', 650, 150, 60)
    sw = d.textlength(script, font=fs)
    sy = 168 + ft.size + 2
    swoosh(c, (70, sy + fs.size * 1.02), (70 + sw * .55, sy + fs.size * 1.16), (min(690, 80 + sw * 1.02), sy + fs.size * .86), 6, 22)
    d = ImageDraw.Draw(c)
    for dx, dy in ((4, 5),): d.text((48 + dx, sy + dy), script, font=fs, fill=(0, 0, 0, 120))
    d.text((48, sy), script, font=fs, fill=WH)
    fsub = F('semi', 24); y = sy + fs.size * 1.25
    lines = [sub.upper()]
    if tracked_len(d, lines[0], fsub, 6) > 640:
        words = lines[0].split(); half = len(words) // 2; lines = [' '.join(words[:half + 1]), ' '.join(words[half + 1:])]
    for ln in lines:
        tracked(d, (58, y), ln, fsub, WH, 6); y += 34
    hero_top = int(y + 26)
    # selos do topo direito
    d.line([(700, 52), (700, 300)], fill=OR, width=4)
    fy = 52
    for ic, txt in features:
        icon(d, ic, 752, fy + 34, 52)
        ly = fy + 34 - 14 * len(wrap(d, txt.upper(), F('semi', 22), 250))
        for ln in wrap(d, txt.upper(), F('semi', 22), 250): d.text((800, ly), ln, font=F('semi', 22), fill=WH); ly += 27
        fy += 86
    # herói
    if product is not None:
        place_product(c, product, (40, max(hero_top + 45, 500), 690, 1005))
    elif photo is not None:
        photo_card(c, photo, (40, max(hero_top, 480), 690, 1045), focus=photo_focus)
    d = ImageDraw.Draw(c)
    if price:
        px, py = 58, max(hero_top, 470) + 4
        if tag:
            ft2 = F('xb', 22); tw = d.textlength(tag.upper(), font=ft2) + 30
            d.rounded_rectangle([px, py, px + tw, py + 38], 19, fill=WH); d.text((px + tw / 2, py + 19), tag.upper(), font=ft2, fill=INK, anchor='mm'); py += 50
        fp = F('black', 44); pw = d.textlength(price, font=fp) + 48
        d.rounded_rectangle([px, py, px + pw, py + 70], 35, fill=OR); d.text((px + pw / 2, py + 35), price, font=fp, fill=WH, anchor='mm')
    elif tag:
        px, py = 62, max(hero_top, 480) + 22
        ft2 = F('xb', 24); tw = d.textlength(tag.upper(), font=ft2) + 36
        d.rounded_rectangle([px, py, px + tw, py + 46], 23, fill=OR); d.text((px + tw / 2, py + 23), tag.upper(), font=ft2, fill=WH, anchor='mm')
    # recortes de detalhe
    for i, it in enumerate(details):
        y0 = 345 + i * 232; detail_card(c, d, it, (722, y0, 1042, y0 + 200))
    # faixa de baixo
    sh = Image.new('RGBA', (W, 330)); a = np.linspace(0, 1, 330) ** 1.2
    sh.putalpha(Image.fromarray((a[:, None] * 225 * np.ones((1, W))).astype(np.uint8)));
    shc = Image.new('RGBA', (W, 330), (10, 7, 5, 255)); shc.putalpha(sh.getchannel('A')); c.alpha_composite(shc, (0, H - 330))
    d = ImageDraw.Draw(c)
    bx0, bw = 28, 196
    for i, (ic, txt) in enumerate(benefits):
        cx = bx0 + bw * i + bw / 2
        icon(d, ic, cx, 1112, 54)
        ly = 1158
        for ln in wrap(d, txt.upper(), F('semi', 19), bw - 24): d.text((cx, ly), ln, font=F('semi', 19), fill=WH, anchor='ma'); ly += 24
        if i < 2: d.line([(bx0 + bw * (i + 1), 1085), (bx0 + bw * (i + 1), 1225)], fill=OR, width=3)
    # frase final (script) girada
    t1, t2 = tagline
    lay = Image.new('RGBA', (420, 230)); ld = ImageDraw.Draw(lay)
    f1 = fit_font(ld, t1, 'script', 380, 56, 34); f2 = fit_font(ld, t2, 'script', 330, 74, 40)
    ld.text((20, 20), t1, font=f1, fill=WH); ld.text((70, 20 + f1.size * 1.05), t2, font=f2, fill=OR2)
    lay = lay.rotate(7, resample=Image.BICUBIC, expand=True); c.alpha_composite(lay, (W - lay.width + 18, 1050))
    # swoosh de baixo + contato
    swoosh(c, (-20, 1275), (500, 1240), (1100, 1150), 10, 4)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 1288, W, H], fill=(12, 9, 7))
    fc = fit_font(d, contact, 'semi', 1000, 23, 16)
    d.text((W / 2, 1319), contact, font=fc, fill=(235, 228, 220), anchor='mm')
    c.convert('RGB').save(out, quality=94); print(out)

def pcrop(path, box, pad=0.04):
    """Recorte relativo à caixa do produto (foto em fundo branco)."""
    im = Image.open(path).convert('RGB'); a = np.array(im).astype(int)
    m = ~((a.min(2) > 236) & ((a.max(2) - a.min(2)) < 20)); ys, xs = np.where(m)
    X0, X1, Y0, Y1 = xs.min(), xs.max(), ys.min(), ys.max(); w, h = X1 - X0, Y1 - Y0
    x0, y0, x1, y1 = box
    return enhance(im.crop((int(X0 + (x0 - pad) * w), int(Y0 + (y0 - pad) * h), int(X0 + (x1 + pad) * w), int(Y0 + (y1 + pad) * h))))
