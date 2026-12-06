import premium as P
from premium import *
P.H = 1920; VH = 1920
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
bg = P.warm_bg(21, glow=(540, 1000), glow_r=700)
lg = LOGO_D.resize((440, int(LOGO_D.height * 440 / LOGO_D.width)), Image.LANCZOS)

def intro(t):
    c = bg.copy(); d = ImageDraw.Draw(c)
    a = ease(t / .4); c.alpha_composite(lg, ((W - 440) // 2, int(230 - 30 * (1 - a))))
    # pill
    k = ease((t - .25) / .35)
    if k > 0:
        f = F('black', 46); tw = d.textlength('NOVIDADE', font=f) + 70; s = .6 + .4 * k
        lay = Image.new('RGBA', (int(tw) + 20, 110)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([10, 10, 10 + tw, 100], 45, fill=OR); ld.text((10 + tw / 2, 55), 'NOVIDADE', font=f, fill=WH, anchor='mm')
        lay = lay.resize((int(lay.width * s), int(lay.height * s))); lay.putalpha(lay.getchannel('A').point(lambda v: int(v * k)))
        c.alpha_composite(lay, ((W - lay.width) // 2, 620 - lay.height // 2))
    d = ImageDraw.Draw(c)
    k = ease((t - .45) / .4)
    if k > 0:
        lay = Image.new('RGBA', (W, 200)); ImageDraw.Draw(lay).text((W / 2, 100), 'Nossa loja', font=F('black', 132), fill=WH, anchor='mm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * k))); c.alpha_composite(lay, (0, int(700 + 40 * (1 - k))))
    k = ease((t - .7) / .45)
    if k > 0:
        fs = F('script', 250); sw = d.textlength('online', font=fs)
        if k > .3: swoosh(c, (W / 2 - sw / 2 + 10, 1210), (W / 2, 1265), (W / 2 + sw / 2 + 30, 1170), 8, 30 * min(1, (k - .3) / .7) + 1)
        lay = Image.new('RGBA', (W, 340)); ImageDraw.Draw(lay).text((W / 2, 150), 'online', font=fs, fill=WH, anchor='mm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * k))); c.alpha_composite(lay, (0, int(880 + 40 * (1 - k))))
    k = ease((t - 1.1) / .4)
    if k > 0:
        d = ImageDraw.Draw(c); col = tuple(int(255 * k) for _ in range(3))
        d.text((W / 2, 1360), 'Compre direto pelo site', font=F('semi', 50), fill=(235, 228, 220, int(255 * k)), anchor='mm')
        f = F('black', 54); tw = d.textlength('loja3don.com.br', font=f) + 80
        d.rounded_rectangle([(W - tw) / 2, 1450, (W + tw) / 2, 1550], 50, fill=(255, 255, 255, int(255 * k)))
        d.text((W / 2, 1500), 'loja3don.com.br', font=f, fill=INK, anchor='mm')
    return c.convert('RGB')

def end():
    c = bg.copy(); d = ImageDraw.Draw(c)
    c.alpha_composite(lg, ((W - 440) // 2, 230))
    d.text((W / 2, 620), 'Acesse agora', font=F('semi', 56), fill=(235, 228, 220), anchor='mm')
    f = F('black', 92); d.text((W / 2, 740), 'loja3don.com.br', font=f, fill=WH, anchor='mm')
    swoosh(c, (150, 820), (540, 860), (940, 800), 6, 22); d = ImageDraw.Draw(c)
    y = 960
    for ic, txt in [('snow', 'Decoração de Natal'), ('heart', 'Peças personalizadas'), ('truck', 'Frete grátis em Teófilo Otoni'), ('chat', 'WhatsApp (33) 99703-2346')]:
        icon(d, ic, 250, y + 30, 64); d.text((320, y + 30), txt, font=F('xb', 46), fill=WH, anchor='lm'); y += 120
    lay = Image.new('RGBA', (700, 260)); ld = ImageDraw.Draw(lay)
    ld.text((40, 20), 'Sua ideia', font=F('script', 100), fill=WH); ld.text((200, 125), 'em 3D!', font=F('script', 120), fill=OR2)
    lay = lay.rotate(6, resample=Image.BICUBIC, expand=True); c.alpha_composite(lay, ((W - lay.width) // 2, 1480))
    return c.convert('RGB')

for i in range(int(2.6 * 30)): intro(i / 30).save(f'vid/intro/f{i:03d}.jpg', quality=92)
end().save('vid/end.jpg', quality=94)
