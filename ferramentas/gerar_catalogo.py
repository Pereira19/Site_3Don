"""Gera o catálogo em PDF da 3DOn a partir do feed do site (site/feed-google.xml).

Uso:
  python ferramentas/gerar_catalogo.py                      -> site/catalogo-3don.pdf (WhatsApp da loja)
  python ferramentas/gerar_catalogo.py --whats 5533988128255 --origem socio --saida site/catalogo-3don-socio.pdf

Cada produto leva dois links: "Ver no site" (com rastreio utm) e "Pedir no WhatsApp" (mensagem pronta).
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

ESCURO = (0.118, 0.102, 0.090)      # #1E1A17
LARANJA = (0.941, 0.541, 0.227)     # #F08A3A
CINZA = (0.42, 0.40, 0.38)
CLARO = (0.965, 0.953, 0.937)
W, H = A4
NS = '{http://base.google.com/ns/1.0}'
ORDEM = ['Natal', 'Casa e decoração', 'Sensoriais', 'Articulados', 'Chaveiros', 'Religiosos']


def produtos():
    r = ET.parse(os.path.join(SITE, 'feed-google.xml')).getroot()
    out = []
    for it in r.findall('.//item'):
        g = lambda k: (it.find(NS + k).text or '').strip() if it.find(NS + k) is not None else ''
        if g('availability') and g('availability') != 'in_stock':
            continue
        out.append(dict(id=g('id'), nome=g('title'), link=g('link'), img=g('image_link'),
                        preco=float(g('price').split()[0]), cat=g('product_type') or 'Outros'))
    hoje = datetime.date.today()
    ordem = list(ORDEM)
    if not (hoje.month == 12 or (hoje.month == 11 and hoje.day >= 1)):
        ordem.remove('Natal'); ordem.append('Natal')      # Natal so vai na frente em nov/dez
    out.sort(key=lambda p: (ordem.index(p['cat']) if p['cat'] in ordem else 99, p['preco']))
    return out


def foto(url, lado=520):
    arq = os.path.join(SITE, urllib.parse.urlparse(url).path.lstrip('/'))
    if not os.path.exists(arq):
        return None
    im = Image.open(arq).convert('RGB'); im.thumbnail((lado, lado))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80, optimize=True); b.seek(0)
    return ImageReader(b)


def brl(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def qr(c, txt, x, y, lado):
    w = QrCodeWidget(txt); b = w.getBounds(); d = Drawing(lado, lado,
        transform=[lado / (b[2] - b[0]), 0, 0, lado / (b[3] - b[1]), 0, 0]); d.add(w)
    renderPDF.draw(d, c, x, y)


def botao(c, x, y, w, h, txt, url, cheio):
    c.setFillColorRGB(*(LARANJA if cheio else (1, 1, 1)))
    c.setStrokeColorRGB(*LARANJA); c.setLineWidth(1)
    c.roundRect(x, y, w, h, h / 2, fill=1, stroke=1)
    c.setFillColorRGB(*((1, 1, 1) if cheio else LARANJA)); c.setFont('M', 9.5)
    c.drawCentredString(x + w / 2, y + h / 2 - 3, txt)
    c.linkURL(url, (x, y, x + w, y + h), relative=0)


def texto_quebrado(c, txt, x, y, larg, fonte, tam, max_linhas=2, cor=ESCURO):
    c.setFont(fonte, tam); c.setFillColorRGB(*cor)
    palavras, linhas, atual = txt.split(), [], ''
    for p in palavras:
        t = (atual + ' ' + p).strip()
        if pdfmetrics.stringWidth(t, fonte, tam) <= larg: atual = t
        else: linhas.append(atual); atual = p
    linhas.append(atual)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]; linhas[-1] = linhas[-1].rstrip('.,') + '…'
    for i, l in enumerate(linhas):
        c.drawString(x, y - i * (tam + 3), l)
    return len(linhas)


def gerar(saida, whats, origem):
    ps = produtos()
    utm = urllib.parse.urlencode(dict(utm_source='whatsapp', utm_medium='catalogo', utm_campaign=origem))
    wa = lambda msg: f'https://wa.me/{whats}?text=' + urllib.parse.quote(msg)
    site = f'https://loja3don.com.br/?{utm}'
    fone = f'({whats[2:4]}) {whats[4:9]}-{whats[9:]}'
    hoje = datetime.date.today().strftime('%d/%m/%Y')
    c = canvas.Canvas(saida, pagesize=A4)
    c.setTitle('Catálogo 3DOn Impressões'); c.setAuthor('3DOn Impressões')

    # ---------- capa ----------
    c.setFillColorRGB(*ESCURO); c.rect(0, 0, W, H, fill=1, stroke=0)
    logo = os.path.join(SITE, 'img', 'logo-3don-dark-v2.png')
    if os.path.exists(logo):
        li = ImageReader(logo); lw, lh = li.getSize(); lg = 300
        c.drawImage(li, (W - lg) / 2, H - 250, lg, lg * lh / lw, mask='auto')
    c.setFillColorRGB(1, 1, 1); c.setFont('B', 34); c.drawCentredString(W / 2, H - 330, 'Catálogo de produtos')
    c.setFillColorRGB(*LARANJA); c.setFont('M', 14)
    c.drawCentredString(W / 2, H - 358, 'Peças impressas em 3D, feitas em Teófilo Otoni')
    # vitrine com 6 fotos
    tops = [p for p in ps if foto(p['img'])][:6]
    lado, gap = 130, 14; x0 = (W - 3 * lado - 2 * gap) / 2; y0 = H - 390 - lado
    for i, p in enumerate(tops):
        x = x0 + (i % 3) * (lado + gap); y = y0 - (i // 3) * (lado + gap)
        c.setFillColorRGB(1, 1, 1); c.roundRect(x, y, lado, lado, 10, fill=1, stroke=0)
        c.drawImage(foto(p['img']), x + 6, y + 6, lado - 12, lado - 12, preserveAspectRatio=True)
    y = y0 - lado - gap - 30
    c.setFont('M', 13)
    for i, t in enumerate(['Frete grátis em Teófilo Otoni', 'Pix, cartão ou boleto', 'Personalizamos com nome ou logo']):
        tw = pdfmetrics.stringWidth(t, 'M', 13)
        c.setFillColorRGB(*LARANJA); c.circle(W / 2 - tw / 2 - 10, y - i * 22 + 4, 3.2, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1); c.drawCentredString(W / 2, y - i * 22, t)
    c.setFont('R', 10); c.setFillColorRGB(0.75, 0.72, 0.68)
    c.drawCentredString(W / 2, 50, f'WhatsApp {fone}  ·  loja3don.com.br  ·  @3don_impressoes')
    c.drawCentredString(W / 2, 35, f'Preços válidos em {hoje}, sujeitos a alteração.')
    c.linkURL(wa('Olá, 3DOn! Vi o catálogo e quero fazer um pedido.'), (0, 25, W, 65), relative=0)
    c.showPage()

    # ---------- produtos: 2 colunas x 3 linhas ----------
    M, TOPO = 36, 80
    cw = (W - 2 * M - 18) / 2; ch = (H - TOPO - 60 - 2 * 16) / 3
    pagina, idx = 2, 0
    while idx < len(ps):
        bloco = ps[idx:idx + 6]; idx += len(bloco)
        cat = ' · '.join(dict.fromkeys(p['cat'] for p in bloco))
        c.setFillColorRGB(*CLARO); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColorRGB(*ESCURO); c.rect(0, H - 56, W, 56, fill=1, stroke=0)
        c.setFillColorRGB(*LARANJA); c.rect(0, H - 60, W, 4, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1); c.setFont('B', 18); c.drawString(M, H - 36, cat)
        c.setFont('R', 9); c.drawRightString(W - M, H - 34, '3DOn Impressões · loja3don.com.br')
        for i, p in enumerate(bloco):
            x = M + (i % 2) * (cw + 18); y = H - TOPO - (i // 2 + 1) * ch - (i // 2) * 16
            c.setFillColorRGB(1, 1, 1); c.roundRect(x, y, cw, ch, 12, fill=1, stroke=0)
            fi = foto(p['img']); im_h = ch - 92
            if fi: c.drawImage(fi, x + 10, y + 86, cw - 20, im_h - 4, preserveAspectRatio=True)
            c.setFont('M', 7.5); c.setFillColorRGB(*LARANJA); c.drawString(x + 14, y + ch - 18, p['cat'].upper())
            texto_quebrado(c, p['nome'], x + 14, y + 70, cw - 110, 'M', 10.5, 2)
            c.setFillColorRGB(*LARANJA); c.setFont('B', 15); c.drawRightString(x + cw - 14, y + 66, brl(p['preco']))
            link = p['link'] + ('&' if '?' in p['link'] else '?') + utm
            bw = (cw - 38) / 2
            botao(c, x + 14, y + 12, bw, 26, 'Ver no site', link, False)
            botao(c, x + 24 + bw, y + 12, bw, 26, 'Pedir no WhatsApp', wa(f"Olá, 3DOn! Quero o {p['nome']} ({brl(p['preco'])}) do catálogo."), True)
        c.setFont('R', 8.5); c.setFillColorRGB(*CINZA)
        c.drawCentredString(W / 2, 26, f'Página {pagina}  ·  Toque em "Pedir no WhatsApp" para falar com a gente: {fone}')
        c.showPage(); pagina += 1

    # ---------- empresas + contato ----------
    c.setFillColorRGB(*ESCURO); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColorRGB(*LARANJA); c.setFont('B', 28); c.drawString(50, H - 90, 'Para empresas e eventos')
    c.setFillColorRGB(1, 1, 1); c.setFont('R', 13)
    linhas = ['Brindes com o logo da sua empresa a partir de R$ 5,90',
              'Troféus, medalhas e placas para premiações e eventos',
              'Lembrancinhas para festas, escolas e datas comemorativas',
              'Você aprova a arte antes de imprimirmos',
              'Desconto progressivo a partir de 50 unidades']
    for i, t in enumerate(linhas):
        c.setFillColorRGB(*LARANJA); c.circle(56, H - 131 - i * 28 + 4, 3.2, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1); c.drawString(68, H - 131 - i * 28, t)
    try:
        tr = json.load(open(os.path.join(SITE, 'dados', 'trabalhos.json')))['trabalhos'][:3]
    except Exception:
        tr = []
    x = 50; lado = (W - 100 - 2 * 14) / 3; y = H - 300 - lado
    for t in tr:
        for pasta in ('img', os.path.join('trabalhos', 'img'), 'trabalhos'):
            arq = os.path.join(SITE, pasta, t.get('img', ''))
            if t.get('img') and os.path.exists(arq):
                im = Image.open(arq).convert('RGB'); im.thumbnail((500, 500)); b = io.BytesIO(); im.save(b, 'JPEG', quality=78); b.seek(0)
                c.drawImage(ImageReader(b), x, y, lado, lado, preserveAspectRatio=True)
                c.setFont('R', 8.5); c.setFillColorRGB(0.8, 0.77, 0.73)
                texto_quebrado(c, t['titulo'], x, y - 14, lado, 'R', 8.5, 2, (0.8, 0.77, 0.73))
                x += lado + 14; break
    botao(c, 50, y - 70, 240, 32, 'Pedir orçamento para empresa', wa('Olá, 3DOn! Quero um orçamento de brindes para a minha empresa.'), True)
    c.setFillColorRGB(1, 1, 1); c.setFont('B', 16); c.drawString(50, 170, 'Fale com a gente')
    c.setFont('R', 12); c.setFillColorRGB(0.85, 0.82, 0.78)
    for i, t in enumerate([f'WhatsApp: {fone}', 'Site: loja3don.com.br', 'Instagram: @3don_impressoes', 'Teófilo Otoni (MG) · entregamos na cidade e na região']):
        c.drawString(50, 145 - i * 20, t)
    qr(c, site, W - 170, 70, 120)
    c.setFont('R', 8.5); c.drawCentredString(W - 110, 58, 'Aponte a câmera para abrir a loja')
    c.linkURL(site, (W - 170, 70, W - 50, 190), relative=0)
    c.showPage(); c.save()
    print(f'{saida}: {len(ps)} produtos, {pagina} páginas, {os.path.getsize(saida) // 1024} KB')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--whats', default='5533997032346')
    a.add_argument('--origem', default='catalogo')
    a.add_argument('--saida', default=os.path.join(SITE, 'catalogo-3don.pdf'))
    o = a.parse_args()
    gerar(o.saida, o.whats, o.origem)
