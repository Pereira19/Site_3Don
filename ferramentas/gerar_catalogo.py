"""Gera o catálogo em PDF da 3DOn: primeiro a parte para empresas (B2B), depois a loja.

Uso:
  python ferramentas/gerar_catalogo.py                 -> site/catalogo-3don.pdf (WhatsApp da loja)
                                                          e site/catalogo-socio.pdf (WhatsApp do sócio)
  python ferramentas/gerar_catalogo.py --so loja       -> só o da loja

Os produtos da loja vêm do feed do site (site/feed-google.xml). Brindes, kits e preços de empresa
ficam nas listas B2B abaixo. Imagens da parte de empresas: site/img/catalogo/.
"""
import argparse, io, json, os, datetime, urllib.parse
import xml.etree.ElementTree as ET
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, 'site')
FONTES = os.path.join(RAIZ, 'ferramentas', 'fontes')
for nome, arq in [('R', 'Poppins-Regular.ttf'), ('M', 'Poppins-Medium.ttf'), ('B', 'Poppins-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(nome, os.path.join(FONTES, arq)))

VERSOES = {  # arquivo: (whatsapp, origem para o rastreio)
    'catalogo-3don.pdf': ('5533997032346', 'catalogo'),
    'catalogo-socio.pdf': ('5533988128255', 'socio'),
}
ESCURO = (0.118, 0.102, 0.090)
ESCURO2 = (0.17, 0.15, 0.135)
LARANJA = (0.941, 0.541, 0.227)
CINZA = (0.42, 0.40, 0.38)
CLARO = (0.965, 0.953, 0.937)
BRANCO = (1, 1, 1)
W, H = A4
NS = '{http://base.google.com/ns/1.0}'
LOJA_ORDEM = ['Casa e utensílios', 'Natal', 'Religiosos', 'Chaveiros']   # sensoriais e articulados ficam fora
IMGC = os.path.join(SITE, 'img', 'catalogo')

# ---------- B2B: preços por quantidade (1-49 / 50-99 / 100+) ----------
BRINDES = [
    ('brinde-suporte_celular', 'Suporte de celular', 'Fica na mesa o ano todo, com a sua logo na frente.', (19.90, 17.90, 15.90)),
    ('brinde-chaveiro_tag', 'Chaveiro plaquinha', 'Logo completa em relevo, em até 3 cores.', (9.90, 8.90, 7.50)),
    ('brinde-chaveiro_seta', 'Chaveiro no formato da logo', 'O símbolo da sua marca recortado, com argola.', (7.90, 6.90, 5.90)),
    ('brinde-porta_copos', 'Porta-copos', 'Ø 95 mm, com logo e slogan. Ótimo para clientes.', (18.90, 16.90, 14.90)),
    ('brinde-enfeite', 'Enfeite de datas comemorativas', 'Natal, Páscoa, aniversário da empresa: com a sua marca.', (15.90, 13.90, 11.90)),
]
KITS = [
    ('Kit Colaborador', 'Chaveiro plaquinha + enfeite comemorativo', (22.90, 19.90, 17.90), ['brinde-chaveiro_tag', 'brinde-enfeite']),
    ('Kit Boas-vindas', 'Suporte de celular + chaveiro plaquinha', (26.90, 24.90, 21.90), ['brinde-suporte_celular', 'brinde-chaveiro_tag']),
    ('Kit Mesa de Trabalho', 'Suporte de celular + porta-copos', (34.90, 31.90, 27.90), ['brinde-suporte_celular', 'brinde-porta_copos']),
]
OCASIOES = [
    ('FIM DE ANO', 'Presente para toda a equipe', 'Kit Colaborador com a logo da empresa em cada peça.', 'a partir de R$ 17,90'),
    ('NOVOS COLABORADORES', 'Kit de boas-vindas', 'Suporte de celular e chaveiro com a marca: chegou, já faz parte.', 'a partir de R$ 21,90'),
    ('METAS E PREMIAÇÕES', 'Troféus e placas', 'Destaque do mês, melhor vendedor, campeonato interno.', 'sob orçamento'),
    ('CLIENTES ESPECIAIS', 'Lembrança que fica na mesa', 'Porta-copos e suportes com a sua logo para clientes e parceiros.', 'a partir de R$ 14,90'),
    ('DATAS COMEMORATIVAS', 'Dia da Mulher, Páscoa e aniversário', 'Lembrancinhas personalizadas para a data da sua empresa.', 'sob orçamento'),
    ('EVENTOS E CORRIDAS', 'Medalhas e troféus', 'Peças exclusivas para corridas, campeonatos e premiações.', 'sob orçamento'),
]
TRABALHOS = [
    ('busto-homenagem', 'Busto de homenagem', 'Busto a partir de uma foto, com placa de parabéns'),
    ('trofeu-moto-nanuque', 'Troféu Moto Nanuque', 'Troféu com escudo, moto em relevo e faixa'),
    ('busto-mascote', 'Busto do mascote', 'Mascote da marca em dourado, com base'),
]


def brl(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def img(caminho, lado=700):
    if not caminho or not os.path.exists(caminho):
        return None
    im = Image.open(caminho).convert('RGB'); im.thumbnail((lado, lado))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82, optimize=True); b.seek(0)
    return ImageReader(b)


def imgc(nome, lado=700):
    for ext in ('.jpg', '.png'):
        r = img(os.path.join(IMGC, nome + ext), lado)
        if r: return r
    return None


def produtos():
    r = ET.parse(os.path.join(SITE, 'feed-google.xml')).getroot()
    out = []
    for it in r.findall('.//item'):
        g = lambda k: (it.find(NS + k).text or '').strip() if it.find(NS + k) is not None else ''
        if g('availability') and g('availability') != 'in_stock':
            continue
        cat = g('product_type') or 'Outros'
        if cat not in LOJA_ORDEM:
            continue
        out.append(dict(id=g('id'), nome=g('title'), link=g('link'), img=g('image_link'), preco=float(g('price').split()[0]), cat=cat))
    ordem = list(LOJA_ORDEM)
    if datetime.date.today().month not in (11, 12):
        ordem.remove('Natal'); ordem.append('Natal')   # casa e decoracao sempre primeiro; Natal logo depois so em nov/dez
    out.sort(key=lambda p: (ordem.index(p['cat']), p['preco']))
    return out


def foto_site(url, lado=520):
    return img(os.path.join(SITE, urllib.parse.urlparse(url).path.lstrip('/')), lado)


def qr(c, txt, x, y, lado):
    w = QrCodeWidget(txt); b = w.getBounds()
    d = Drawing(lado, lado, transform=[lado / (b[2] - b[0]), 0, 0, lado / (b[3] - b[1]), 0, 0]); d.add(w)
    renderPDF.draw(d, c, x, y)


def botao(c, x, y, w, h, txt, url, cheio=True, tam=9.5):
    c.setFillColorRGB(*(LARANJA if cheio else BRANCO)); c.setStrokeColorRGB(*LARANJA); c.setLineWidth(1)
    c.roundRect(x, y, w, h, h / 2, fill=1, stroke=1)
    c.setFillColorRGB(*(BRANCO if cheio else LARANJA)); c.setFont('B' if h > 28 else 'M', tam)
    c.drawCentredString(x + w / 2, y + h / 2 - tam * 0.35, txt)
    c.linkURL(url, (x, y, x + w, y + h), relative=0)


def quebra(c, txt, x, y, larg, fonte, tam, max_l=3, cor=ESCURO, entre=3):
    c.setFont(fonte, tam); c.setFillColorRGB(*cor)
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if pdfmetrics.stringWidth(t, fonte, tam) <= larg: atual = t
        else: linhas.append(atual); atual = p
    linhas.append(atual)
    if len(linhas) > max_l: linhas = linhas[:max_l]; linhas[-1] = linhas[-1].rstrip('.,') + '…'
    for i, l in enumerate(linhas):
        c.drawString(x, y - i * (tam + entre), l)
    return len(linhas)


def fundo(c, cor):
    c.setFillColorRGB(*cor); c.rect(0, 0, W, H, fill=1, stroke=0)


def cabecalho(c, titulo, sub=''):
    c.setFillColorRGB(*ESCURO); c.rect(0, H - 56, W, 56, fill=1, stroke=0)
    c.setFillColorRGB(*LARANJA); c.rect(0, H - 60, W, 4, fill=1, stroke=0)
    c.setFillColorRGB(*BRANCO); c.setFont('B', 18); c.drawString(36, H - 36, titulo)
    c.setFont('R', 9); c.drawRightString(W - 36, H - 34, sub or '3DOn Impressões · loja3don.com.br')


def rodape(c, pagina, fone):
    c.setFont('R', 8.5); c.setFillColorRGB(*CINZA)
    c.drawCentredString(W / 2, 22, f'Página {pagina}  ·  WhatsApp {fone}  ·  loja3don.com.br')


def precos(c, x, y, valores, larg=108, alt=34):
    for i, (rot, v) in enumerate(zip(['1 a 49 un', '50 a 99 un', '100 ou mais'], valores)):
        xx = x + i * (larg + 8)
        c.setFillColorRGB(*(LARANJA if i == 2 else CLARO)); c.roundRect(xx, y, larg, alt, 8, fill=1, stroke=0)
        c.setFillColorRGB(*(BRANCO if i == 2 else CINZA)); c.setFont('M', 7.8); c.drawCentredString(xx + larg / 2, y + alt - 12, rot)
        c.setFillColorRGB(*(BRANCO if i == 2 else ESCURO)); c.setFont('B', 12); c.drawCentredString(xx + larg / 2, y + 7, brl(v))


def gerar(saida, whats, origem):
    utm = urllib.parse.urlencode(dict(utm_source='whatsapp', utm_medium='catalogo', utm_campaign=origem))
    wa = lambda msg: f'https://wa.me/{whats}?text=' + urllib.parse.quote(msg)
    site = f'https://loja3don.com.br/?{utm}'
    fone = f'({whats[2:4]}) {whats[4:9]}-{whats[9:]}'
    hoje = datetime.date.today().strftime('%d/%m/%Y')
    MOCK = wa('Olá, 3DOn! Quero um mockup grátis com a logo da minha empresa.')
    c = canvas.Canvas(saida, pagesize=A4)
    c.setTitle('Catálogo 3DOn Impressões – empresas e loja'); c.setAuthor('3DOn Impressões')
    pag = 1
    logo = os.path.join(SITE, 'img', 'logo-3don-dark-v2.png')

    # ===== 1. capa (empresas) =====
    fundo(c, ESCURO)
    if os.path.exists(logo):
        li = ImageReader(logo); lw, lh = li.getSize(); lg = 190
        c.drawImage(li, 40, H - 40 - lg * lh / lw, lg, lg * lh / lw, mask='auto')
    c.setFillColorRGB(*LARANJA); c.setFont('B', 10.5); c.drawString(40, H - 150, 'CATÁLOGO PARA EMPRESAS E PRESENTES')
    c.setFillColorRGB(*BRANCO)
    for i, l in enumerate(['Sua marca nas', 'mãos da sua equipe', 'e dos seus clientes.']):
        c.setFont('B', 31); c.drawString(40, H - 192 - i * 38, l)
    quebra(c, 'Brindes, troféus, bustos e kits impressos em 3D em Teófilo Otoni. Você manda a logo e a gente mostra o brinde pronto antes de produzir.',
           40, H - 318, 270, 'R', 11, 4, (0.85, 0.82, 0.78), entre=5)
    for i, t in enumerate(['Mockup grátis com a sua logo', 'A partir de R$ 5,90 por unidade', 'Entrega grátis em Teófilo Otoni']):
        y = H - 420 - i * 24
        c.setFillColorRGB(*LARANJA); c.circle(46, y + 4, 3.5, fill=1, stroke=0)
        c.setFillColorRGB(*BRANCO); c.setFont('M', 11.5); c.drawString(58, y, t)
    tiles = [('busto-homenagem', 335, H - 540, 220, 245), ('trofeu-moto-nanuque', 40, 140, 160, 165),
             ('busto-mascote', 210, 140, 115, 165), ('brinde-suporte_celular', 335, 140, 220, 165)]
    for nome, x, y, w, h in tiles:
        r = imgc(nome, 800)
        c.setFillColorRGB(*ESCURO2); c.roundRect(x, y, w, h, 12, fill=1, stroke=0)
        if r: c.drawImage(r, x + 4, y + 4, w - 8, h - 8, preserveAspectRatio=True, anchor='c')
    botao(c, 40, 82, 260, 38, 'Quero meu mockup grátis', MOCK, True, 12)
    c.setFont('R', 9.5); c.setFillColorRGB(0.75, 0.72, 0.68)
    c.drawString(330, 106, f'WhatsApp {fone}'); c.drawString(330, 91, 'loja3don.com.br  ·  @3don_impressoes')
    c.setFont('R', 8.5); c.drawString(40, 50, f'Preços válidos em {hoje}, sujeitos a alteração.')
    c.showPage(); pag += 1

    # ===== 2. ocasiões: surpreenda a equipe =====
    fundo(c, CLARO); cabecalho(c, 'Ideias para surpreender', 'Para empresas, lojas e escritórios')
    c.setFillColorRGB(*ESCURO); c.setFont('B', 19); c.drawString(36, H - 100, 'Cada momento da empresa pede um presente.')
    c.setFont('R', 10.5); c.setFillColorRGB(*CINZA)
    c.drawString(36, H - 120, 'Escolha a ocasião, mande a logo e receba a sugestão pronta no WhatsApp.')
    cw, ch = (W - 72 - 16) / 2, 134
    for i, (tag, tit, txt, pr) in enumerate(OCASIOES):
        x = 36 + (i % 2) * (cw + 16); y = H - 140 - (i // 2 + 1) * ch - (i // 2) * 12
        c.setFillColorRGB(*BRANCO); c.roundRect(x, y, cw, ch, 12, fill=1, stroke=0)
        c.setFillColorRGB(*LARANJA); c.rect(x, y + 14, 4, ch - 28, fill=1, stroke=0)
        c.setFont('B', 8.5); c.drawString(x + 18, y + ch - 24, tag)
        n = quebra(c, tit, x + 18, y + ch - 44, cw - 34, 'B', 13, 2)
        quebra(c, txt, x + 18, y + ch - 48 - n * 16, cw - 34, 'R', 9.5, 2 if n > 1 else 3, CINZA)
        c.setFillColorRGB(*ESCURO); c.setFont('B', 11); c.drawString(x + 18, y + 14, pr)
    by = 48
    c.setFillColorRGB(*ESCURO); c.roundRect(36, by, W - 72, 100, 14, fill=1, stroke=0)
    c.setFillColorRGB(*LARANJA); c.setFont('B', 10); c.drawString(56, by + 74, 'BÔNUS PARA A SUA EQUIPE')
    c.setFillColorRGB(*BRANCO); c.setFont('B', 14.5); c.drawString(56, by + 52, 'Pedido acima de R$ 500 ganha uma placa')
    c.drawString(56, by + 33, '"Destaque do Mês" com a sua logo.')
    c.setFont('R', 9.5); c.setFillColorRGB(0.8, 0.77, 0.73); c.drawString(56, by + 14, 'Para premiar quem mais se destacou no time.')
    botao(c, W - 36 - 165, by + 33, 145, 34, 'Quero o bônus', wa('Olá, 3DOn! Quero um orçamento de brindes com o bônus da placa Destaque do Mês.'))
    rodape(c, pag, fone); c.showPage(); pag += 1

    # ===== 3. brindes com a sua marca =====
    fundo(c, CLARO); cabecalho(c, 'Brindes com a sua marca', 'Preço por unidade, conforme a quantidade')
    rh = (H - 60 - 26 - 64) / 5
    for i, (nome, tit, txt, vals) in enumerate(BRINDES):
        y = H - 74 - (i + 1) * rh
        c.setFillColorRGB(*BRANCO); c.roundRect(36, y + 4, W - 72, rh - 8, 12, fill=1, stroke=0)
        r = imgc(nome, 600)
        if r: c.drawImage(r, 44, y + 10, (rh - 20) * 1.33, rh - 20, preserveAspectRatio=True, anchor='c')
        x = 44 + (rh - 20) * 1.33 + 12
        c.setFillColorRGB(*ESCURO); c.setFont('B', 14); c.drawString(x, y + rh - 32, tit)
        quebra(c, txt, x, y + rh - 48, W - 36 - x - 14, 'R', 9.5, 1, CINZA)
        precos(c, x, y + 16, vals, larg=(W - 36 - x - 14 - 16) / 3)
    c.setFont('R', 9); c.setFillColorRGB(*CINZA)
    c.drawCentredString(W / 2, 42, 'Imagens com uma logo de exemplo. O seu brinde vem com a sua logo e as cores da sua marca.')
    rodape(c, pag, fone); c.showPage(); pag += 1

    # ===== 4. kits + como funciona =====
    fundo(c, CLARO); cabecalho(c, 'Kits prontos para a equipe', 'Embalados e prontos para entregar')
    kh = 140
    for i, (tit, comp, vals, imgs) in enumerate(KITS):
        y = H - 80 - (i + 1) * kh - i * 10
        c.setFillColorRGB(*BRANCO); c.roundRect(36, y, W - 72, kh, 12, fill=1, stroke=0)
        for j, nome in enumerate(imgs):
            r = imgc(nome, 500)
            if r: c.drawImage(r, 44 + j * 110, y + 12, 104, kh - 24, preserveAspectRatio=True, anchor='c')
        x = 272
        c.setFillColorRGB(*ESCURO); c.setFont('B', 16); c.drawString(x, y + kh - 34, tit)
        c.setFont('R', 10); c.setFillColorRGB(*CINZA); c.drawString(x, y + kh - 52, comp)
        precos(c, x, y + 22, vals, larg=(W - 36 - x - 14 - 16) / 3)
    y0 = 222
    c.setFillColorRGB(*ESCURO); c.setFont('B', 16); c.drawString(36, y0, 'Como funciona')
    passos = [('1', 'Mande a logo', 'pelo WhatsApp'), ('2', 'Mockup grátis', 'em até 24 horas'), ('3', 'Você aprova', 'cores e quantidade'),
              ('4', 'Produzimos', 'e entregamos')]
    pw = (W - 72) / 4
    for i, (n, t1, t2) in enumerate(passos):
        cx = 36 + i * pw + pw / 2
        if i < 3:
            c.setStrokeColorRGB(*LARANJA); c.setLineWidth(1.2); c.setDash(3, 3); c.line(cx + 24, y0 - 42, cx + pw - 24, y0 - 42); c.setDash()
        c.setFillColorRGB(*LARANJA); c.circle(cx, y0 - 42, 18, fill=1, stroke=0)
        c.setFillColorRGB(*BRANCO); c.setFont('B', 15); c.drawCentredString(cx, y0 - 47, n)
        c.setFillColorRGB(*ESCURO); c.setFont('B', 11); c.drawCentredString(cx, y0 - 78, t1)
        c.setFont('R', 9.5); c.setFillColorRGB(*CINZA); c.drawCentredString(cx, y0 - 92, t2)
    botao(c, W / 2 - 150, 52, 300, 38, 'Pedir meu mockup grátis', MOCK, True, 12)
    rodape(c, pag, fone); c.showPage(); pag += 1

    # ===== 5. trabalhos entregues =====
    fundo(c, ESCURO)
    c.setFillColorRGB(*LARANJA); c.setFont('B', 10); c.drawString(36, H - 56, 'TRABALHOS ENTREGUES')
    c.setFillColorRGB(*BRANCO); c.setFont('B', 26); c.drawString(36, H - 88, 'Troféus e homenagens')
    c.setFont('R', 11); c.setFillColorRGB(0.8, 0.77, 0.73)
    c.drawString(36, H - 110, 'Peças únicas, feitas a partir de uma foto, de um desenho ou da sua logo.')
    tw = (W - 72 - 2 * 14) / 3; th = 270; y = H - 130 - th
    for i, (nome, tit, sub) in enumerate(TRABALHOS):
        x = 36 + i * (tw + 14)
        c.setFillColorRGB(*ESCURO2); c.roundRect(x, y, tw, th, 12, fill=1, stroke=0)
        r = imgc(nome, 800)
        if r: c.drawImage(r, x + 4, y + 4, tw - 8, th - 8, preserveAspectRatio=True, anchor='c')
        c.setFillColorRGB(*BRANCO); c.setFont('B', 11.5); c.drawString(x, y - 18, tit)
        quebra(c, sub, x, y - 33, tw, 'R', 9, 2, (0.75, 0.72, 0.68))
    try:
        tr = json.load(open(os.path.join(SITE, 'dados', 'trabalhos.json')))['trabalhos'][:2]
    except Exception:
        tr = []
    h2 = 175; y2 = y - 62 - h2; x = 36; w2 = (W - 72 - 14) / 2
    for t in tr:
        r = img(os.path.join(SITE, 'trabalhos', 'img', t.get('img', '')), 800)
        if not r: continue
        c.setFillColorRGB(*ESCURO2); c.roundRect(x, y2, w2, h2, 12, fill=1, stroke=0)
        c.drawImage(r, x + 4, y2 + 4, w2 - 8, h2 - 8, preserveAspectRatio=True, anchor='c')
        quebra(c, t['titulo'], x, y2 - 16, w2, 'B', 10.5, 1, BRANCO)
        x += w2 + 14
    botao(c, W / 2 - 150, 40, 300, 36, 'Quero um troféu ou homenagem', wa('Olá, 3DOn! Quero um orçamento de troféu/homenagem personalizada.'), True, 11)
    c.showPage(); pag += 1

    # ===== 6. loja: produtos (2 x 3 por página) =====
    ps = produtos()
    M, TOPO = 36, 80
    cw = (W - 2 * M - 18) / 2; ch = (H - TOPO - 60 - 2 * 16) / 3
    idx = 0
    while idx < len(ps):
        bloco = ps[idx:idx + 6]; idx += len(bloco)
        fundo(c, CLARO); cabecalho(c, 'Loja · ' + ' · '.join(dict.fromkeys(p['cat'] for p in bloco)))
        for i, p in enumerate(bloco):
            x = M + (i % 2) * (cw + 18); y = H - TOPO - (i // 2 + 1) * ch - (i // 2) * 16
            c.setFillColorRGB(*BRANCO); c.roundRect(x, y, cw, ch, 12, fill=1, stroke=0)
            c.setFont('M', 7.5); c.setFillColorRGB(*LARANJA); c.drawString(x + 14, y + ch - 18, p['cat'].upper())
            fi = foto_site(p['img'])
            if fi: c.drawImage(fi, x + 10, y + 86, cw - 20, ch - 110, preserveAspectRatio=True, anchor='c')
            quebra(c, p['nome'], x + 14, y + 70, cw - 110, 'M', 10.5, 2)
            c.setFillColorRGB(*LARANJA); c.setFont('B', 15); c.drawRightString(x + cw - 14, y + 66, brl(p['preco']))
            link = p['link'] + ('&' if '?' in p['link'] else '?') + utm
            bw = (cw - 38) / 2
            botao(c, x + 14, y + 12, bw, 26, 'Ver no site', link, False)
            botao(c, x + 24 + bw, y + 12, bw, 26, 'Pedir no WhatsApp', wa(f"Olá, 3DOn! Quero o {p['nome']} ({brl(p['preco'])}) do catálogo."), True)
        rodape(c, pag, fone); c.showPage(); pag += 1

    # ===== 7. contato =====
    fundo(c, ESCURO)
    if os.path.exists(logo):
        li = ImageReader(logo); lw, lh = li.getSize(); lg = 240
        c.drawImage(li, (W - lg) / 2, H - 200, lg, lg * lh / lw, mask='auto')
    c.setFillColorRGB(*BRANCO); c.setFont('B', 24); c.drawCentredString(W / 2, H - 270, 'Vamos criar o brinde da sua empresa?')
    c.setFont('R', 12); c.setFillColorRGB(0.85, 0.82, 0.78)
    c.drawCentredString(W / 2, H - 295, 'Mande a sua logo no WhatsApp e receba o mockup grátis.')
    botao(c, W / 2 - 160, H - 360, 320, 40, f'Chamar no WhatsApp {fone}', MOCK, True, 12)
    qr(c, site, W / 2 - 70, H - 560, 140)
    c.setFont('R', 9.5); c.setFillColorRGB(0.85, 0.82, 0.78); c.drawCentredString(W / 2, H - 578, 'Aponte a câmera para abrir a loja')
    c.linkURL(site, (W / 2 - 70, H - 560, W / 2 + 70, H - 420), relative=0)
    c.setFont('M', 12); c.setFillColorRGB(*BRANCO)
    for i, t in enumerate(['loja3don.com.br', 'Instagram @3don_impressoes', 'Teófilo Otoni (MG) · entrega grátis na cidade']):
        c.drawCentredString(W / 2, 170 - i * 22, t)
    c.setFont('R', 8.5); c.setFillColorRGB(0.6, 0.57, 0.53)
    c.drawCentredString(W / 2, 50, f'Catálogo atualizado em {hoje}. Preços sujeitos a alteração.')
    c.showPage(); c.save()
    print(f'{saida}: {len(ps)} produtos na loja, {pag} páginas, {os.path.getsize(saida) // 1024} KB, WhatsApp {fone}')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--so', choices=['loja', 'socio'])
    a.add_argument('--pasta', default=SITE)
    o = a.parse_args()
    for arq, (whats, origem) in VERSOES.items():
        if o.so == 'loja' and origem != 'catalogo': continue
        if o.so == 'socio' and origem != 'socio': continue
        gerar(os.path.join(o.pasta, arq), whats, origem)
