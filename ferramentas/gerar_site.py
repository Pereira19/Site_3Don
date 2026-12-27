"""Gera as páginas do site que o Google indexa, a partir do catálogo da home e da galeria de trabalhos.

Roda no GitHub Actions a cada mudança no site e depois de cada post publicado no Instagram.
Saída (dentro de site/):
  produto/<id>/index.html   página de cada produto, com dados estruturados Product
  casa-e-utensilios/        categoria Casa e utensílios (destaque do ano todo)
  natal/index.html          categoria Natal (no menu e no feed só de 1/11 a 24/12, igual à home)
  personalizados/index.html troféus, placas, brindes e peças sob medida
  trabalhos/index.html      galeria de trabalhos entregues (dados/trabalhos.json + posts marcados com "galeria")
  sitemap.xml               todas as páginas, com imagens
  feed-google.xml           feed de produtos para o Google Merchant Center (vitrine grátis no Google Shopping)
"""
import json, os, re, html, shutil, datetime as dt, urllib.parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, "site")
URL = "https://loja3don.com.br"
WA = "5533997032346"
HOJE = dt.date.today().isoformat()
NATAL = dt.date.today().month == 11 or (dt.date.today().month == 12 and dt.date.today().day < 25)   # mesma regra da home
CAPA = "/img/og-3don-casa.jpg"
E = html.escape
try:
    PAGINAS = json.load(open(os.path.join(SITE, "dados", "paginas.json"), encoding="utf-8"))["paginas"]
except FileNotFoundError:
    PAGINAS = []


# ---------------- dados ----------------
def produtos():
    s = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
    bloco = s[s.index("const P=["):]
    bloco = bloco[:bloco.index("];")]
    out = []
    for obj in re.findall(r"\{id:'[^}]*\}", bloco):
        d = {}
        for k, v in re.findall(r"(\w+):('(?:[^'\\]|\\.)*'|[\d.]+|true|false)", obj):
            d[k] = v[1:-1].replace("\\'", "'") if v.startswith("'") else (float(v) if re.match(r"[\d.]+$", v) else v == "true")
        d["natal"] = bool(d.get("natal")) or d.get("cat") == "natal"
        out.append(d)
    return out


def trabalhos():
    t = json.load(open(os.path.join(SITE, "dados", "trabalhos.json"), encoding="utf-8"))["trabalhos"]
    fila = os.path.join(RAIZ, "instagram", "fila.json")
    if os.path.exists(fila):   # posts publicados marcados com "galeria": {...} entram sozinhos na galeria
        for p in json.load(open(fila, encoding="utf-8"))["posts"]:
            g = p.get("galeria")
            if p.get("status") == "publicado" and g and not any(x["id"] == p["id"] for x in t):
                src = os.path.join(RAIZ, "instagram", "midia", g.get("img") or p["midias"][0])
                if src.lower().endswith((".jpg", ".jpeg", ".png")) and os.path.exists(src):
                    nome = os.path.basename(src)
                    shutil.copy(src, os.path.join(SITE, "trabalhos", "img", nome))
                    t.append({"id": p["id"], "titulo": g["titulo"], "categoria": g.get("categoria", "Trabalhos"),
                              "data": (p.get("publicado_em") or HOJE)[:10], "img": nome, "texto": g.get("texto", ""),
                              "instagram": p.get("link", "")})
    return sorted(t, key=lambda x: x["data"], reverse=True)


def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def wa(msg):
    return f"https://wa.me/{WA}?text={urllib.parse.quote(msg)}"


# ---------------- página base ----------------
CSS = """
:root{--bg:#FAF7F2;--card:#fff;--ink:#1B1612;--mut:#6B6158;--or:#F1832F;--or2:#E06C17;--ln:#ECE4D9;--gr:#1F7A4C}
@media (prefers-color-scheme:dark){:root{--bg:#15110D;--card:#211A14;--ink:#F5EFE8;--mut:#B8AC9F;--ln:#3A2F25}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Figtree,system-ui,sans-serif}
a{color:inherit}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1080px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--ln)}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-block:10px}
header img{height:34px;width:auto}
nav{display:flex;gap:16px;flex-wrap:wrap;font:600 14px Outfit,sans-serif}nav a{text-decoration:none;color:var(--mut)}nav a:hover{color:var(--or)}
.crumbs{font-size:13px;color:var(--mut);padding-top:18px}.crumbs a{text-decoration:none}
h1,h2,h3{font-family:Outfit,sans-serif;line-height:1.15;letter-spacing:-.01em}
h1{font-size:clamp(30px,6vw,48px);margin:.4em 0 .3em}h2{font-size:clamp(22px,4vw,30px);margin:1.6em 0 .6em}
.lead{font-size:18px;color:var(--mut);max-width:720px}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--or);color:#fff;text-decoration:none;font:700 16px Outfit,sans-serif;padding:13px 22px;border-radius:999px}
.btn.alt{background:transparent;color:var(--ink);border:2px solid var(--ln)}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--ln);border-radius:20px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}
.card img{width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;background:#fff}.card .b{padding:12px 14px 16px}
.card h3{font-size:17px;margin:0 0 4px}.card .p{font:800 18px Outfit,sans-serif;color:var(--or2)}.card .m{font-size:13px;color:var(--mut)}
.prod{display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:start;margin-top:12px}
.prod img{width:100%;border-radius:24px;background:#fff;border:1px solid var(--ln)}
.price{font:800 34px Outfit,sans-serif;color:var(--or2);margin:8px 0}
.feat{list-style:none;padding:0;margin:16px 0;display:grid;gap:8px}.feat li:before{content:"✓ ";color:var(--gr);font-weight:800}
.faq details{background:var(--card);border:1px solid var(--ln);border-radius:14px;padding:12px 16px;margin-bottom:10px}
.faq summary{font-weight:700;cursor:pointer}
.passos li:before{content:none!important}.passos li{padding-left:4px}
.work{text-decoration:none;background:var(--card);border:1px solid var(--ln);border-radius:20px;overflow:hidden}
.work img{width:100%;aspect-ratio:4/5;object-fit:cover}.work .b{padding:14px 16px 18px}.work .c{font:700 12px Outfit;letter-spacing:.08em;text-transform:uppercase;color:var(--or2)}
footer{margin-top:56px;border-top:1px solid var(--ln);padding-block:28px;color:var(--mut);font-size:14px}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
@media (max-width:720px){.prod{grid-template-columns:1fr}nav{display:none}.grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px}.card h3,.work h3{font-size:15px}}
"""


def pagina(caminho, titulo, descricao, corpo, imagem=CAPA, jsonld=None, crumbs=None):
    url = f"{URL}/{caminho}" if caminho else f"{URL}/"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    if crumbs:
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{URL}{h}"} for i, (n, h) in enumerate(crumbs)]}
        ld += f'<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>'
        nav_c = ' › '.join(f'<a href="{h}">{E(n)}</a>' if i < len(crumbs) - 1 else E(n) for i, (n, h) in enumerate(crumbs))
        corpo = f'<p class="crumbs">{nav_c}</p>' + corpo
    img = imagem if imagem.startswith("http") else URL + imagem
    doc = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(titulo)}</title><meta name="description" content="{E(descricao)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="3DOn Impressões">
<meta property="og:title" content="{E(titulo)}"><meta property="og:description" content="{E(descricao)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#FAF7F2">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=Outfit:wght@600;700;800&display=swap">
<style>{CSS}</style>{ld}{tag_google()}</head><body>
<header><div class="wrap"><a href="/" aria-label="3DOn Impressões, página inicial"><img src="/img/logo-3don-v2.png" alt="3DOn Impressões" width="140" height="34"></a>
<nav><a href="/#loja">Loja</a><a href="/casa-e-utensilios/">Casa e utensílios</a>{'<a href="/natal/">Natal</a>' if NATAL else ''}<a href="/personalizados/">Personalizados</a><a href="/trabalhos/">Trabalhos</a><a href="/brindes-para-empresas/">Empresas</a></nav>
<a class="btn" style="padding:9px 16px;font-size:14px" href="{wa('Olá! Vim pelo site da 3DOn.')}" target="_blank" rel="noopener">WhatsApp</a></div></header>
<main class="wrap">{corpo}</main>
<footer><div class="wrap"><div style="display:flex;flex-wrap:wrap;gap:6px 16px;width:100%;font-weight:600"><a href="/casa-e-utensilios/" style="text-decoration:none">Casa e utensílios</a>{"".join(f'<a href="/{o["slug"]}/" style="text-decoration:none">{E(o["menu"])}</a>' for o in PAGINAS)}</div><span>© {dt.date.today().year} 3DOn Impressões · Impressão 3D em Teófilo Otoni, MG · Gomes de Oliveira Comunicação Ltda · CNPJ 65.297.972/0001-35</span>
<span><a href="/">loja3don.com.br</a> · <a href="/politicas/">Trocas e devoluções</a> · <a href="/politicas/#privacidade">Privacidade</a> · <a href="/politicas/#quem-somos">Quem somos</a> · <a href="https://www.instagram.com/3don_impressoes/" target="_blank" rel="noopener">@3don_impressoes</a> · WhatsApp (33) 99703-2346</span></div></footer>
</body></html>
"""
    pasta = os.path.join(SITE, caminho)
    os.makedirs(pasta, exist_ok=True)
    open(os.path.join(pasta, "index.html"), "w", encoding="utf-8").write(doc)
    return url


LOJA = {"@type": "Store", "@id": f"{URL}/#loja", "name": "3DOn Impressões", "url": f"{URL}/",
        "telephone": "+55-33-99703-2346", "image": f"{URL}{CAPA}",
        "address": {"@type": "PostalAddress", "addressLocality": "Teófilo Otoni", "addressRegion": "MG", "addressCountry": "BR"}}


def cartao_produto(p):
    return (f'<a class="card" href="/produto/{p["id"]}/"><img loading="lazy" src="/img/{p["img"]}" alt="{E(p["name"])}" width="400" height="400">'
            f'<div class="b"><h3>{E(p["name"])}</h3><div class="p">{brl(p["price"])}</div><div class="m">Frete grátis em Teófilo Otoni</div></div></a>')


FORM_EMPRESA = """<h2>Pedir orçamento</h2>
<form id="orc" class="card" style="padding:18px;gap:12px;max-width:560px" onsubmit="event.preventDefault();var f=this,m='Olá! Quero um orçamento de brindes personalizados.%0A'+['Empresa','Peça','Quantidade','Para quando'].map(function(k,i){return k+': '+encodeURIComponent(f.elements[i].value||'-')}).join('%0A');window.location.href='https://wa.me/WA_NUM?text='+m;">
<label>Empresa<br><input required name="empresa" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--ln);font:inherit"></label>
<label>Peça<br><select name="peca" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--ln);font:inherit"><option>Bottons</option><option>Chaveiros</option><option>Troféus ou placas</option><option>Display de balcão</option><option>Outra ideia</option></select></label>
<label>Quantidade<br><input name="qtd" inputmode="numeric" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--ln);font:inherit"></label>
<label>Para quando<br><input name="data" placeholder="ex.: 20/12" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--ln);font:inherit"></label>
<button class="btn" type="submit" style="border:0;cursor:pointer;justify-content:center">Enviar pelo WhatsApp</button>
<p class="m" style="margin:0">Abre o WhatsApp com a mensagem pronta. Mande a logo na conversa.</p></form>""".replace("WA_NUM", WA)


# ---------------- páginas ----------------
def tag_google():
    """Tag do Google (Analytics + conversão do Ads no clique do WhatsApp), lida de site/dados/google.json."""
    try:
        g = json.load(open(os.path.join(SITE, "dados", "google.json"), encoding="utf-8"))
    except Exception:
        return ""
    ids = [i for i in (g.get("ga4"), g.get("ads")) if i]
    meta = tag_meta(g.get("meta_pixel", ""))
    if not ids:
        return meta
    conv = f"{g['ads']}/{g['ads_rotulo']}" if g.get("ads") and g.get("ads_rotulo") else ""
    cfg = "".join(f"gtag('config','{i}');" for i in ids)
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={ids[0]}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());{cfg}"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*=\"wa.me\"],#checkout,#cSend');if(!a)return;"
            "gtag('event','whatsapp_click',{link_url:a.href||a.id});"
            + (f"gtag('event','conversion',{{send_to:'{conv}'}});" if conv else "") + "},true);</script>" + meta)


def tag_meta(pid):
    """Pixel da Meta: PageView em todas as páginas, ViewContent nas páginas de produto e Contact no clique do WhatsApp."""
    pid = str(pid or "").strip()
    if not pid.isdigit():
        return ""
    return ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
            "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
            "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
            f"fbq('init','{pid}');fbq('track','PageView');"
            "if(location.pathname.indexOf('/produto/')===0){fbq('track','ViewContent',{content_ids:[location.pathname.split('/')[2]],content_type:'product'});}"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*=\"wa.me\"],#checkout,#cSend');if(a)fbq('track','Contact');},true);</script>"
            f'<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={pid}&ev=PageView&noscript=1"></noscript>')


def instalar_tag_home(tag):
    p = os.path.join(SITE, "index.html"); s = open(p, encoding="utf-8").read()
    ini, fim = "<!--tag-google-->", "<!--/tag-google-->"
    bloco = ini + tag + fim
    if ini in s:
        s = s[:s.index(ini)] + bloco + s[s.index(fim) + len(fim):]
    else:
        s = s.replace("</head>", bloco + "\n</head>", 1)
    open(p, "w", encoding="utf-8").write(s)


def gerar():
    TAG = tag_google(); instalar_tag_home(TAG)
    P = [p for p in produtos() if p.get("img")]
    V = [p for p in P if NATAL or not p["natal"]]   # o que está na vitrine agora
    casa = [p for p in P if p.get("cat") == "decor"]
    T = trabalhos()
    urls = []  # (url, imagens)

    for p in P:
        nome, desc = p["name"], p.get("desc", "")
        ld = {"@context": "https://schema.org", "@type": "Product", "name": nome, "description": desc, "sku": p["id"],
              "image": [f"{URL}/img/{p['img']}"], "brand": {"@type": "Brand", "name": "3DOn Impressões"},
              "category": p.get("label", ""),
              "offers": {"@type": "Offer", "url": f"{URL}/produto/{p['id']}/", "priceCurrency": "BRL", "price": f"{p['price']:.2f}",
                         "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                         "seller": {"@id": f"{URL}/#loja"}}}
        fora = p["natal"] and not NATAL
        outros = casa[:4] if fora else [q for q in V if q["id"] != p["id"] and q.get("cat") == p.get("cat")][:4]
        pedir = wa('Olá! Quero o produto: ' + nome + ' (' + brl(p['price']) + ').')
        botoes = (f'<a class="btn" href="{pedir}" target="_blank" rel="noopener">Pedir pelo WhatsApp</a><a class="btn alt" href="/casa-e-utensilios/">Ver casa e utensílios</a>' if fora else
                  f'<a class="btn" href="/?comprar={p["id"]}#loja">Adicionar ao carrinho</a><a class="btn alt" href="{pedir}" target="_blank" rel="noopener">Pedir pelo WhatsApp</a>')
        volta = {"natal": "/natal/", "decor": "/casa-e-utensilios/"}.get(p.get("cat"), "/#loja")
        corpo = f"""<div class="prod"><img src="/img/{p['img']}" alt="{E(nome)}" width="900" height="900">
<div><p class="m" style="font:700 13px Outfit;letter-spacing:.1em;text-transform:uppercase;color:var(--or2)">{E(p.get('label',''))} · impresso em 3D</p>
<h1>{E(nome)}</h1><p class="lead">{E(desc)}</p><div class="price">{brl(p['price'])}</div>
<ul class="feat"><li>Feito por encomenda na nossa produção em Teófilo Otoni</li><li>Frete grátis em Teófilo Otoni; outras cidades pela tabela da transportadora</li>
<li>Retire com a gente ou receba em casa</li><li>Nota fiscal em todos os pedidos</li></ul>
<div class="cta">{botoes}</div></div></div>
{'<h2>Você também pode gostar</h2><div class="grid">' + ''.join(cartao_produto(q) for q in outros) + '</div>' if outros else ''}"""
        urls.append((pagina(f"produto/{p['id']}/", f"{nome} | 3DOn Impressões Teófilo Otoni",
                            f"{nome} impresso em 3D por {brl(p['price'])}. {desc} Frete grátis em Teófilo Otoni.", corpo,
                            imagem=f"/img/{p['img']}", jsonld=[ld],
                            crumbs=[("Início", "/"), (p.get("label", "Loja"), volta), (nome, f"/produto/{p['id']}/")]),
                     [f"{URL}/img/{p['img']}"]))

    def faq_ld(faq):
        return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

    def lista_ld(ps):
        return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{URL}/produto/{p['id']}/"} for i, p in enumerate(ps)]}

    def faq_html(faq):
        return '<h2>Perguntas frequentes</h2><div class="faq">' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq) + "</div>"

    # categoria Casa e utensílios
    cozinha = [p for p in casa if p.get("sub") == "cozinha"]; resto = [p for p in casa if p.get("sub") != "cozinha"]
    menor = brl(min(p["price"] for p in casa)).replace(" ", "\u00a0")
    faq = [("Vocês enviam para outras cidades?", "Sim, enviamos para todo o Brasil. O frete segue a tabela da transportadora e é informado antes do pagamento. Em Teófilo Otoni a entrega é grátis."),
           ("Quanto tempo leva para ficar pronto?", "As peças do catálogo ficam prontas em até 3 dias úteis. Depois disso, some o prazo da entrega."),
           ("Posso escolher a cor?", "Sim. Diga a cor no WhatsApp ao fechar o pedido e a gente confirma as opções disponíveis."),
           ("Fazem uma peça na medida que eu preciso?", "Fazemos. Mande a foto do espaço e as medidas em “Peça do seu jeito” no site ou pelo WhatsApp e receba valor e prazo sem compromisso.")]
    corpo = f"""<h1>Utensílios e organizadores para casa em impressão 3D</h1>
<p class="lead">Porta-ovos, lava-legumes, escorredor de talheres, vasos e organizadores a partir de {menor}. Tudo impresso na nossa produção em Teófilo Otoni (MG), com nota fiscal e envio para todo o Brasil.</p>
<div class="cta"><a class="btn" href="/#casa">Comprar na loja</a><a class="btn alt" href="{wa('Olá! Vim pelo site e quero saber mais sobre os utensílios para casa.')}" target="_blank" rel="noopener">Falar no WhatsApp</a></div>
<h2>Cozinha e utensílios</h2><div class="grid">{''.join(cartao_produto(p) for p in cozinha)}</div>
<h2>Vasos, organização e decoração</h2><div class="grid">{''.join(cartao_produto(p) for p in resto)}</div>
{faq_html(faq)}"""
    urls.append((pagina("casa-e-utensilios/", "Utensílios e organizadores para casa em 3D | 3DOn Impressões",
                        f"Porta-ovos, lava-legumes, escorredor de talheres, vasos e organizadores impressos em 3D, a partir de {menor}. Enviamos para todo o Brasil, com nota fiscal.",
                        corpo, jsonld=[faq_ld(faq), lista_ld(cozinha + resto)], crumbs=[("Início", "/"), ("Casa e utensílios", "/casa-e-utensilios/")]),
                 [f"{URL}/img/{p['img']}" for p in cozinha + resto]))

    # categoria Natal (fora de época vira página de encomenda, sem ligação na home)
    nat = [p for p in P if p.get("cat") == "natal"]
    faq = [("Posso escolher a cor?", "Pode. Na loja você vê cada peça nas cores disponíveis; para cores especiais, fale com a gente no WhatsApp."),
           ("Fazem decoração personalizada com nome?", "Fazemos. Mande a ideia em “Peça do seu jeito” no site ou pelo WhatsApp e receba valor e prazo sem compromisso.")]
    if NATAL:
        faq.insert(0, ("Vocês entregam antes do Natal?", "Sim. As peças de Natal são produzidas em poucos dias. Pedidos em Teófilo Otoni têm frete grátis e podem ser retirados com a gente."))
        lead = "Árvores, luminárias, presépio, enfeites e peças para a mesa da ceia, feitos na nossa produção em Teófilo Otoni (MG). Escolha a cor, compre pelo site e receba em casa com frete grátis na cidade."
        cta = '<a class="btn" href="/#casa">Ver a coleção na loja</a>'
    else:
        lead = "Árvores, luminárias, presépio e enfeites feitos na nossa produção em Teófilo Otoni (MG). Fora da época de Natal, estas peças são feitas só por encomenda, pelo WhatsApp."
        cta = '<a class="btn" href="/casa-e-utensilios/">Ver casa e utensílios</a>'
    corpo = f"""<h1>Decoração de Natal impressa em 3D em Teófilo Otoni</h1>
<p class="lead">{lead}</p>
<div class="cta">{cta}<a class="btn alt" href="{wa('Olá! Quero ver a decoração de Natal da 3DOn.')}" target="_blank" rel="noopener">Falar no WhatsApp</a></div>
<div class="grid">{''.join(cartao_produto(p) for p in nat)}</div>
{faq_html(faq)}"""
    urls.append((pagina("natal/", "Decoração de Natal 3D em Teófilo Otoni | 3DOn Impressões",
                        "Decoração de Natal impressa em 3D em Teófilo Otoni: árvores, luminárias, presépio e enfeites. " + ("Compre online com frete grátis na cidade." if NATAL else "Feitos por encomenda."),
                        corpo, imagem="/img/arvores-espiral.jpg", jsonld=[faq_ld(faq), lista_ld(nat)], crumbs=[("Início", "/"), ("Decoração de Natal", "/natal/")]),
                 [f"{URL}/img/{p['img']}" for p in nat]))

    # personalizados (serviços)
    serv = [("Troféus e placas de homenagem", "Para premiações, eventos e empresas, com a sua logo, as suas cores e o nome de cada homenageado. Você aprova o projeto 3D antes da impressão."),
            ("Bottons e brindes com a sua logo", "Bottons, chaveiros e lembranças em quantidade para equipes, eventos, lojas e clientes."),
            ("Chaveiros com nome", "Chaveiros personalizados com nome ou frase, em várias cores."),
            ("Topo de bolo e festas", "Topos de bolo e enfeites de festa com nome, idade e o tema que você escolher."),
            ("Desenho em 3D", "Transformamos o desenho do seu filho ou a sua ideia em uma peça de verdade."),
            ("Peças técnicas e utilidades", "Suportes, organizadores e peças de reposição feitas sob medida.")]
    serv_ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Impressão 3D personalizada", "provider": LOJA,
               "areaServed": {"@type": "City", "name": "Teófilo Otoni"},
               "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Personalizados 3DOn", "itemListElement": [
                   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d}} for n, d in serv]}}
    destaque = T[:6]
    corpo = f"""<h1>Troféus, brindes e peças personalizadas em 3D</h1>
<p class="lead">Na 3DOn você manda a ideia (uma foto, um desenho ou a sua logo) e recebe o valor e o prazo pelo WhatsApp, sem compromisso. Atendemos empresas, escolas, eventos e quem quer um presente único em Teófilo Otoni e região.</p>
<div class="cta"><a class="btn" href="/#personalizado">Mandar minha ideia</a><a class="btn alt" href="{wa('Olá! Quero um orçamento de peça personalizada.')}" target="_blank" rel="noopener">Orçamento no WhatsApp</a></div>
<h2>O que fazemos</h2><div class="grid">{''.join(f'<div class="card"><div class="b"><h3>{E(n)}</h3><p class="m" style="font-size:15px">{E(d)}</p></div></div>' for n, d in serv)}</div>
<h2>Como funciona</h2><ol class="feat passos" style="list-style:decimal;padding-left:20px"><li>Você manda a foto, o desenho ou a logo pelo site ou WhatsApp.</li><li>A gente responde com valor, prazo e o projeto para você aprovar.</li><li>Imprimimos, conferimos e entregamos. Frete grátis em Teófilo Otoni.</li></ol>
{'<h2>Trabalhos recentes</h2><div class="grid">' + ''.join(f'<a class="work" href="/trabalhos/#{t["id"]}"><img loading="lazy" src="/trabalhos/img/{t["img"]}" alt="{E(t["titulo"])}"><div class="b"><div class="c">{E(t["categoria"])}</div><h3>{E(t["titulo"])}</h3></div></a>' for t in destaque) + '</div><p><a href="/trabalhos/">Ver todos os trabalhos →</a></p>' if destaque else ''}"""
    urls.append((pagina("personalizados/", "Troféus, brindes e personalizados em 3D | Teófilo Otoni | 3DOn",
                        "Troféus, placas de homenagem, bottons, chaveiros e brindes com a sua logo, impressos em 3D em Teófilo Otoni. Orçamento sem compromisso pelo WhatsApp.",
                        corpo, imagem=f"/trabalhos/img/{T[0]['img']}" if T else CAPA, jsonld=[serv_ld],
                        crumbs=[("Início", "/"), ("Personalizados", "/personalizados/")]),
                 [f"{URL}/trabalhos/img/{t['img']}" for t in destaque]))

    # galeria de trabalhos
    gal_ld = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "Trabalhos entregues pela 3DOn Impressões",
              "image": [{"@type": "ImageObject", "contentUrl": f"{URL}/trabalhos/img/{t['img']}", "name": t["titulo"], "description": t["texto"],
                         "datePublished": t["data"]} for t in T]}
    def data_br(s):
        y, m, d = s.split("-"); return f"{d}/{m}/{y}"
    itens = "".join(
        f'<article class="work" id="{t["id"]}"><img loading="lazy" src="/trabalhos/img/{t["img"]}" alt="{E(t["titulo"])}">'
        f'<div class="b"><div class="c">{E(t["categoria"])} · {data_br(t["data"])}</div><h3>{E(t["titulo"])}</h3><p class="m" style="font-size:15px">{E(t["texto"])}</p>'
        + (f'<a href="{E(t["instagram"])}" target="_blank" rel="noopener">Ver no Instagram</a>' if t.get("instagram") else "") + "</div></article>" for t in T)
    corpo = f"""<h1>Trabalhos entregues</h1><p class="lead">Peças que a 3DOn imprimiu para clientes de Teófilo Otoni e região: troféus, brindes com logo, decoração e projetos sob medida.</p>
<div class="cta"><a class="btn" href="/#personalizado">Quero uma peça assim</a></div><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">{itens}</div>"""
    urls.append((pagina("trabalhos/", "Trabalhos entregues | Impressão 3D em Teófilo Otoni | 3DOn",
                        "Galeria de trabalhos da 3DOn Impressões: troféus personalizados, bottons e brindes com logo, decoração e peças sob medida impressas em 3D.",
                        corpo, imagem=f"/trabalhos/img/{T[0]['img']}" if T else CAPA, jsonld=[gal_ld],
                        crumbs=[("Início", "/"), ("Trabalhos", "/trabalhos/")]),
                 [f"{URL}/trabalhos/img/{t['img']}" for t in T]))


    # páginas de busca local (site/dados/paginas.json)
    for pg in PAGINAS:
        precos = sorted(p["price"] for p in V) or [0]
        def sub(s):
            return (s.replace("{min}", brl(precos[0])).replace("{max}", brl(precos[-1])).replace("{n}", str(len(V))))
        corpo = [f"<h1>{E(pg['h1'])}</h1><p class=\"lead\">{E(sub(pg['lead']))}</p>",
                 f'<div class="cta"><a class="btn" href="{wa(pg["whatsapp"])}" target="_blank" rel="noopener">Orçamento grátis no WhatsApp</a>'
                 '<a class="btn alt" href="/#personalizado">Mandar minha ideia pelo site</a></div>']
        for s in pg.get("secoes", []):
            corpo.append(f"<h2>{E(s['h2'])}</h2>")
            if s.get("texto"):
                corpo.append(f"<p>{E(sub(s['texto']))}</p>")
            if s.get("itens"):
                corpo.append('<ul class="feat">' + "".join(f"<li>{E(i)}</li>" for i in s["itens"]) + "</ul>")
            if s.get("passos"):
                corpo.append('<ol class="feat passos" style="list-style:decimal;padding-left:20px">' + "".join(f"<li>{E(i)}</li>" for i in s["passos"]) + "</ol>")
        if pg.get("formulario"):
            corpo.append(FORM_EMPRESA)
        cats = pg.get("trabalhos")
        tt = T if cats == "todos" else [t for t in T if t["categoria"] in (cats or [])]
        if tt:
            corpo.append('<h2>Trabalhos que já entregamos</h2><div class="grid">' + "".join(
                f'<a class="work" href="/trabalhos/#{t["id"]}"><img loading="lazy" src="/trabalhos/img/{t["img"]}" alt="{E(t["titulo"])}">'
                f'<div class="b"><div class="c">{E(t["categoria"])}</div><h3>{E(t["titulo"])}</h3></div></a>' for t in tt[:6]) + "</div>")
        _pc = pg.get("produtos")
        pp = V if _pc == "todos" else [p for p in V if p.get("cat") in (_pc if isinstance(_pc, list) else [_pc])]
        if pp:
            corpo.append('<h2>Prontos para comprar agora</h2><div class="grid">' + "".join(cartao_produto(p) for p in pp[:pg.get("limite", 8)]) + "</div>")
        faq = pg.get("faq", [])
        if faq:
            corpo.append('<h2>Perguntas frequentes</h2><div class="faq">' + "".join(
                f"<details><summary>{E(q)}</summary><p>{E(sub(a))}</p></details>" for q, a in faq) + "</div>")
        outras = [o for o in PAGINAS if o["slug"] != pg["slug"]]
        corpo.append('<h2>Veja também</h2><p class="cta">' + "".join(
            f'<a class="btn alt" href="/{o["slug"]}/">{E(o["menu"])}</a>' for o in outras)
            + '<a class="btn alt" href="/casa-e-utensilios/">Casa e utensílios</a><a class="btn alt" href="/personalizados/">Personalizados</a><a class="btn alt" href="/trabalhos/">Trabalhos</a></p>')
        ld = [{"@context": "https://schema.org", "@type": "Service", "serviceType": pg.get("servico", pg["h1"]), "name": pg["h1"],
               "description": pg["descricao"], "provider": LOJA, "url": f"{URL}/{pg['slug']}/",
               "areaServed": [{"@type": "City", "name": "Teófilo Otoni"}, {"@type": "Country", "name": "Brasil"}]}]
        if faq:
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": sub(a)}} for q, a in faq]})
        imgs = [f"{URL}/trabalhos/img/{t['img']}" for t in tt[:6]] + [f"{URL}/img/{p['img']}" for p in pp[:8]]
        urls.append((pagina(f"{pg['slug']}/", pg["titulo"], sub(pg["descricao"]), "".join(corpo), imagem=pg.get("imagem", CAPA),
                            jsonld=ld, crumbs=[("Início", "/"), (pg["menu"], f"/{pg['slug']}/")]), imgs))

    # políticas da loja (exigidas pelo Google Merchant Center)
    corpo = f"""<h1>Pagamento, entrega, trocas e devoluções</h1>
<p class="lead">Como funcionam os pedidos da 3DOn Impressões, de Teófilo Otoni (MG). Qualquer dúvida, fale com a gente no WhatsApp (33) 99703-2346.</p>
<h2>Pagamento</h2><p>Aceitamos Pix, cartão de crédito, cartão de débito e boleto. O pedido entra em produção depois da confirmação do pagamento.</p>
<h2>Prazo de produção</h2><p>Peças do catálogo: até 3 dias úteis. Peças personalizadas: até 5 dias úteis depois que você aprova a prévia do projeto.</p>
<h2>Entrega e retirada</h2><ul class="feat"><li>Teófilo Otoni: frete grátis em qualquer valor de compra.</li><li>Retirada: combinada pelo WhatsApp, sem custo.</li><li>Outras cidades: frete pela tabela da transportadora, informado antes do pagamento.</li></ul>
<h2>Trocas e devoluções</h2>
<p><strong>Desistência:</strong> você pode desistir da compra em até 7 dias corridos depois de receber o produto, como prevê o Código de Defesa do Consumidor (art. 49). A peça deve voltar sem uso. Devolvemos o valor pago, incluindo o frete.</p>
<p><strong>Defeito:</strong> se a peça chegar com defeito, avise em até 30 dias depois de receber. Fazemos uma nova peça, trocamos por outra ou devolvemos o valor, como você preferir.</p>
<p><strong>Personalizados:</strong> são feitos conforme a prévia aprovada por você. Se a peça chegar com defeito ou diferente da prévia, refazemos sem custo ou devolvemos o valor.</p>
<p><strong>Como pedir:</strong> mande uma mensagem no WhatsApp (33) 99703-2346 ou para 3donimpressoes@gmail.com com o número do pedido e uma foto da peça. O reembolso é feito pelo mesmo meio de pagamento em até 7 dias úteis depois que recebemos a peça de volta.</p>
<h2 id="quem-somos">Quem somos</h2><p>A 3DOn Impressões é uma loja de impressão 3D de Teófilo Otoni (MG). Produzimos aqui mesmo, peça por peça, decoração, utilidades, brindes, troféus e peças personalizadas. Atendemos pessoas e empresas, com venda pelo site, pelo WhatsApp, pelo Instagram e pelo Mercado Livre. A 3DOn Impressões é uma marca da Gomes de Oliveira Comunicação Ltda (CNPJ 65.297.972/0001-35), que emite a nota fiscal de todas as vendas.</p>
<h2 id="privacidade">Política de privacidade</h2>
<p>Usamos seus dados (nome, telefone, e-mail e endereço de entrega) só para atender o seu pedido, emitir a nota e fazer a entrega. Não vendemos nem compartilhamos seus dados com terceiros, exceto com quem precisa deles para concluir o pedido (meio de pagamento e transportadora).</p>
<p>O site usa cookies do Google Analytics e do Google Ads para medir visitas e cliques. Você pode bloquear cookies no seu navegador. Para ver, corrigir ou apagar seus dados, como prevê a LGPD (Lei 13.709/2018), escreva para 3donimpressoes@gmail.com.</p>
<h2>Contato</h2><ul class="feat"><li>WhatsApp (33) 99703-2346 e (33) 98812-8255</li><li>E-mail 3donimpressoes@gmail.com</li><li>Instagram @3don_impressoes</li><li>Rua Levy de Castro Pires, 270, Ipiranga, Teófilo Otoni, MG, CEP 39801-009</li><li>Gomes de Oliveira Comunicação Ltda, CNPJ 65.297.972/0001-35</li></ul>"""
    urls.append((pagina("politicas/", "Pagamento, entrega, trocas e devoluções | 3DOn Impressões",
                        "Formas de pagamento, prazos de produção, frete grátis em Teófilo Otoni, trocas e devoluções da 3DOn Impressões.",
                        corpo, crumbs=[("Início", "/"), ("Políticas da loja", "/politicas/")]), []))

    # sitemap com imagens
    home_imgs = [f"{URL}/img/{p['img']}" for p in V]
    todas = [(f"{URL}/", home_imgs)] + urls
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u, imgs in todas:
        sm.append(f"  <url><loc>{u}</loc><lastmod>{HOJE}</lastmod>" + "".join(f"<image:image><image:loc>{i}</image:loc></image:image>" for i in imgs[:20]) + "</url>")
    sm.append("</urlset>")
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")

    # feed do Google Merchant Center (produtos grátis no Google Shopping)
    it = []
    for p in V:
        it.append(f"""<item><g:id>{p['id']}</g:id><g:title>{E(p['name'])}</g:title><g:description>{E(p.get('desc','') + ' Impresso em 3D em Teófilo Otoni.')}</g:description>
<g:link>{URL}/produto/{p['id']}/</g:link><g:image_link>{URL}/img/{p['img']}</g:image_link><g:availability>in_stock</g:availability>
<g:price>{p['price']:.2f} BRL</g:price><g:condition>new</g:condition><g:brand>3DOn Impressões</g:brand><g:identifier_exists>no</g:identifier_exists>
<g:google_product_category>696</g:google_product_category><g:product_type>{E(p.get('label','Decoração'))}</g:product_type></item>""")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>3DOn Impressões</title><link>{URL}/</link><description>Produtos impressos em 3D</description>
{chr(10).join(it)}
</channel></rss>
"""
    open(os.path.join(SITE, "feed-google.xml"), "w", encoding="utf-8").write(feed)

    # preços para o pagamento no site (site/api/checkout.js lê daqui, nunca do navegador)
    precos = {"_leia": "Gerado pelo ferramentas/gerar_site.py a partir da lista P do index.html. Não edite à mão.",
              "produtos": {p["id"]: {"nome": p["name"], "preco": round(float(p["price"]), 2), "img": p.get("img", "")} for p in P if p.get("price")}}
    json.dump(precos, open(os.path.join(SITE, "dados", "precos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(P)} produtos ({len(V)} na vitrine), {len(T)} trabalhos, {len(todas)} páginas no sitemap")


if __name__ == "__main__":
    gerar()
