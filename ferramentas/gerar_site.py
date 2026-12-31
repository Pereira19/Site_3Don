"""Gera o site inteiro: página inicial, produtos, seções, páginas de busca local, busca da loja, sitemap e feed do Google.

Roda no GitHub Actions a cada mudança no site e depois de cada post publicado no Instagram.
De onde vem cada coisa:
  site/dados/catalogo.json   produtos e preços (fonte única)
  site/dados/frete.json      tabela de frete (página de produto, carrinho, pagamento e políticas); a conta está em site/loja/frete.js
  site/dados/paginas.json    textos das páginas de busca local
  site/dados/trabalhos.json  galeria de trabalhos entregues (+ posts marcados com "galeria")
  ferramentas/loja/          desenho das páginas: comum.py (topo, carrinho, rodapé), home.py, produto.py, temas e css/
  site/loja/loja.js          carrinho, busca, menu e pagamento no navegador
  site/loja/meus-pedidos.js  consulta do cliente em /meus-pedidos/
O que sai (dentro de site/): index.html, produto/<id>/, seções e páginas, loja/produtos.js, sitemap.xml, feed-google.xml e dados/precos.json.
"""
import hashlib, json, os, re, shutil, sys, datetime as dt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loja.comum import *   # noqa: E402
from loja import bichos, casa as tema_casa, empresas, fe, home, pedidos, produto, trofeus   # noqa: E402

HOJE = dt.date.today().isoformat()
NATAL = natal()
CAPA = "/img/og-3don-casa.jpg"
try:
    PAGINAS = json.load(open(os.path.join(SITE, "dados", "paginas.json"), encoding="utf-8"))["paginas"]
except FileNotFoundError:
    PAGINAS = []


# ---------------- dados ----------------
def produtos():
    out = json.load(open(os.path.join(SITE, "dados", "catalogo.json"), encoding="utf-8"))["produtos"]
    for d in out:
        d["natal"] = bool(d.get("natal")) or d.get("cat") == "natal"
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


# ---------------- página ----------------
PAGINAS_FEITAS = []   # (url, imagens, conteúdo): alimenta o sitemap


def pagina(caminho, titulo, descricao, corpo, imagem=CAPA, jsonld=None, crumbs=None, tema="loja", folhas=("paginas.css",), miolo=None, corpo_attr="", imagens=(), nav="", cabeca="", noindex=False):
    ld = list(jsonld or [])
    if crumbs:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{URL}{h}"} for i, (n, h) in enumerate(crumbs)]})
    if miolo is None:
        miolo = (f'{topo(tema, atual=nav or "/" + caminho, logo_t="preto" if tema in ("bichos", "empresas") else "claro")}<main id="conteudo" class="mx pg">'
                 + (f'<nav class="crumbs" aria-label="Você está em">{migalha(crumbs)}</nav>' if crumbs else "") + f"{corpo}</main>{rodape(PAGINAS)}{paineis()}")
    doc = documento(caminho, titulo, descricao, miolo, tema=tema, folhas=folhas, imagem=imagem, ld=ld, tag=re.sub(r"gtag\('config','(G-[A-Z0-9]+)'\)", rf"gtag('config','\1',{{content_group:'Tema {tema}'}})", TAG), cabeca=cabeca, noindex=noindex)
    if corpo_attr:
        doc = doc.replace("<body ", f"<body {corpo_attr} ", 1)
    pasta = os.path.join(SITE, caminho)
    os.makedirs(pasta, exist_ok=True)
    open(os.path.join(pasta, "index.html"), "w", encoding="utf-8").write(doc)
    url = f"{URL}/{caminho}"
    if not noindex:
        PAGINAS_FEITAS.append((url, list(imagens), miolo))
    return url


def migalha(crumbs):
    return " <span aria-hidden=\"true\">›</span> ".join(f'<a href="{h}">{E(n)}</a>' if i < len(crumbs) - 1 else f"<span>{E(n)}</span>" for i, (n, h) in enumerate(crumbs))


LOJA = {"@type": "Store", "@id": f"{URL}/#loja", "name": "3DOn Impressões", "url": f"{URL}/",
        "telephone": "+55-33-99703-2346", "image": f"{URL}{CAPA}",
        "address": {"@type": "PostalAddress", "streetAddress": "Rua Levy de Castro Pires, 270, Ipiranga", "postalCode": "39801-009", "addressLocality": "Teófilo Otoni", "addressRegion": "MG", "addressCountry": "BR"}}


def grade(ps):
    return f'<div class="grade">{"".join(cartao(p) for p in ps)}</div>'


def obra(t):
    return (f'<a class="work" href="/trabalhos/#{t["id"]}"><img loading="lazy" decoding="async" src="/trabalhos/img/{t["img"]}" alt="{E(t["titulo"])}" width="600" height="750">'
            f'<div class="c">{E(t["categoria"])}</div><h3>{E(t["titulo"])}</h3></a>')


FORM_EMPRESA = f"""<h2 id="orcamento">Pedir orçamento</h2>
<form class="orc" data-orcamento="Olá! Quero um orçamento de brindes personalizados."><label>Empresa<input required name="Empresa" autocomplete="organization"></label>
<label>Peça<select name="Peça"><option>Bottons</option><option>Chaveiros</option><option>Troféus ou placas</option><option>Display de balcão</option><option>Outra ideia</option></select></label>
<label>Quantidade<input name="Quantidade" inputmode="numeric"></label><label>Para quando<input name="Para quando" placeholder="Ex.: 20 de março"></label>
<button class="b" type="submit">{ic('wa')}Enviar pelo WhatsApp</button><p>Abre o WhatsApp com a mensagem pronta. Mande a logo na conversa.</p></form>"""


# ---------------- medição ----------------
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
    compra = f"{g['ads']}/{g['ads_compra']}" if g.get("ads") and g.get("ads_compra") else ""
    cfg = "".join(f"gtag('config','{i}');" for i in ids)
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={ids[0]}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());{cfg}{f"window.CONV3D='{conv}';" if conv else ''}{f"window.COMPRA3D='{compra}';" if compra else ''}"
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


TAG = ""


def gravar(rel, txt):
    open(os.path.join(SITE, rel), "w", encoding="utf-8").write(txt)


def produtos_js(P):
    """Lista enxuta que o navegador usa no carrinho e na busca. z: fora da vitrine; x: Natal."""
    xs = [{"id": p["id"], "n": p["name"], "p": p["price"], "l": p.get("label", ""), "c": p["cat"], "f": p["img"].rsplit(".", 1)[0], "k": p.get("busca", ""), "d": p.get("desc", ""),
           **({"z": 1} if p.get("fora") else {}), **({"x": 1} if p["natal"] else {})} for p in P]
    pg = [{"t": "Casa e utensílios", "u": "/casa-e-utensilios/", "k": "cozinha organizador vaso decoracao casa"}, {"t": "Trabalhos entregues", "u": "/trabalhos/", "k": "portfolio fotos"},
          {"t": "Peça sob medida", "u": "/#personalizado", "k": "personalizado encomenda desenho ideia logo medida reposicao"}]
    chaves = {"trofeus-personalizados-teofilo-otoni": "trofeu trofeus placa homenagem medalha campeonato premiacao", "brindes-para-empresas": "brinde empresa logo botton chaveiro corporativo",
              "lembrancinhas-personalizadas": "lembrancinha festa aniversario casamento batizado nome", "presentes-personalizados-teofilo-otoni": "presente nome miniatura foto",
              "articulados-e-sensoriais-teofilo-otoni": "bicho articulado fidget sensorial brinquedo", "artigos-religiosos-3d-teofilo-otoni": "religioso santo imagem catolico"}
    pg += [{"t": o["menu"], "u": f"/{o['slug']}/", "k": chaves[o["slug"]]} for o in PAGINAS if o["slug"] in chaves]
    fr = {k: v for k, v in FRETE.items() if k in ("producao", "peso_kg", "acrescimo", "faixas")}   # a tabela e a conta do frete vão no mesmo arquivo, para não abrir outra conexão
    gravar("loja/produtos.js", "/* Gerado por ferramentas/gerar_site.py a partir de site/dados/catalogo.json, site/dados/frete.json e site/loja/frete.js. */\nwindow.FR3D=" + json.dumps(fr, ensure_ascii=False, separators=(",", ":")) + ";\n" + open(os.path.join(SITE, "loja", "frete.js"), encoding="utf-8").read() + "window.P3D=" + json.dumps(xs, ensure_ascii=False, separators=(",", ":")) + ";\nwindow.PG3D=" + json.dumps(pg, ensure_ascii=False, separators=(",", ":")) + ";\n")


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def lista_ld(ps):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{URL}/produto/{p['id']}/"} for i, p in enumerate(ps)]}


def gerar():
    global TAG
    TAG = tag_google()
    P = [p for p in produtos() if p.get("img")]
    V = [p for p in P if (NATAL or not p["natal"]) and not p.get("fora")]   # o que está na vitrine e no feed agora
    casa = [p for p in V if p.get("cat") == "decor"]
    T = trabalhos()
    produtos_js(P)
    foto_url = lambda p: f"{URL}/img/{p['img']}"

    # página inicial
    loja_ld = {"@context": "https://schema.org", "@graph": [
        {**LOJA, "logo": f"{URL}/img/icon-512.png", "description": "Peças impressas em 3D sob encomenda: casa e utensílios, articulados, religiosos, chaveiros e personalizados.", "email": "3donimpressoes@gmail.com", "priceRange": "R$",
         "areaServed": [{"@type": "City", "name": "Teófilo Otoni"}, {"@type": "Country", "name": "Brasil"}], "sameAs": ["https://www.instagram.com/3don_impressoes/"], "currenciesAccepted": "BRL", "paymentAccepted": "Pix, cartão de crédito, cartão de débito, boleto",
         "contactPoint": [{"@type": "ContactPoint", "telephone": "+55-33-99703-2346", "contactType": "customer service", "availableLanguage": "Portuguese"}, {"@type": "ContactPoint", "telephone": "+55-33-98812-8255", "contactType": "sales", "availableLanguage": "Portuguese"}]},
        {"@type": "WebSite", "@id": f"{URL}/#site", "url": f"{URL}/", "name": "3DOn Impressões", "inLanguage": "pt-BR", "publisher": {"@id": f"{URL}/#loja"},
         "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": f"{URL}/?busca={{search_term_string}}"}, "query-input": "required name=search_term_string"}}]}
    pagina("", "3DOn Impressões · Impressão 3D em Teófilo Otoni",
           "Utensílios de cozinha, organizadores, vasos e decoração impressos em 3D em Teófilo Otoni (MG). Também fazemos brindes com logo e peças personalizadas. Enviamos para todo o Brasil.",
           "", imagem="/img/og-loja.jpg", jsonld=[loja_ld], folhas=("home.css",), miolo=home.miolo(P, V, T, PAGINAS), imagens=[foto_url(p) for p in V])

    # produtos
    for p in P:
        nome, desc = p["name"], p.get("desc", "")
        ld = {"@context": "https://schema.org", "@type": "Product", "name": nome, "description": desc, "sku": p["id"], "material": "PLA",
              "image": [foto_url(p)], "brand": {"@type": "Brand", "name": "3DOn Impressões"}, "category": p.get("label", ""),
              "offers": {"@type": "Offer", "url": f"{URL}/produto/{p['id']}/", "priceCurrency": "BRL", "price": f"{p['price']:.2f}",
                         "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition", "seller": {"@id": f"{URL}/#loja"},
                         "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "BR", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 7, "returnMethod": "https://schema.org/ReturnByMail", "returnFees": "https://schema.org/FreeReturn"}}}
        encomenda = p["natal"] and not NATAL
        irmaos = casa if encomenda else [q for q in V if q["id"] != p["id"] and TEMA_DA_CAT.get(q["cat"], "loja") == TEMA_DA_CAT.get(p["cat"], "loja")]
        irmaos = sorted(irmaos, key=lambda q: (q["cat"] != p["cat"], not set(q.get("grupo", "").split()) & set(p.get("grupo", "").split())))[:4]
        tema = "loja" if p["cat"] == "natal" else TEMA_DA_CAT.get(p["cat"], "loja")
        volta = {"natal": "/natal/", "casa": "/casa-e-utensilios/", "bichos": "/articulados-e-sensoriais-teofilo-otoni/", "fe": "/artigos-religiosos-3d-teofilo-otoni/"}["natal" if p["cat"] == "natal" else tema]
        crumbs = [("Início", "/"), (p.get("label", "Loja"), volta), (nome, f"/produto/{p['id']}/")]
        pagina(f"produto/{p['id']}/", f"{p['titulo']} | 3DOn" if p.get("titulo") else f"{nome} em impressão 3D | 3DOn",
               f"{nome} impresso em 3D por {brl(p['price'])}. {desc} Enviamos para todo o Brasil, com frete grátis a partir de R${NB}{FRETE['faixas']['se']['gratis']} em MG, SP, RJ e ES.", "",
               imagem=f"/img/{p['img']}", jsonld=[ld], crumbs=crumbs, tema=tema, folhas=("produto.css",), corpo_attr=f'data-produto="{p["id"]}"',
               miolo=produto.miolo(p, irmaos, PAGINAS, tema, migalha(crumbs), encomenda), imagens=[foto_url(p)])

    # seção Casa e utensílios (tema Casa)
    menor = brl(min(p["price"] for p in casa))
    pagina("casa-e-utensilios/", "Utensílios e organizadores para casa em 3D | 3DOn Impressões",
           f"Porta-ovos, lava-legumes, escorredor de talheres, vasos e organizadores impressos em 3D, a partir de {menor}. Enviamos para todo o Brasil, com nota fiscal.",
           "", jsonld=[faq_ld(tema_casa.FAQ), lista_ld(casa)], crumbs=[("Início", "/"), ("Casa e utensílios", "/casa-e-utensilios/")], imagem="/img/og-casa.jpg", tema="casa", folhas=("casa.css",), miolo=tema_casa.miolo(casa, PAGINAS), imagens=[foto_url(p) for p in casa])

    # Natal (fora de época vira página de encomenda, sem ligação na página inicial)
    nat = [p for p in P if p.get("cat") == "natal" and not p.get("fora")]
    faq = [("Posso escolher a cor?", "Pode. Escreva a cor no carrinho ou no WhatsApp ao fechar o pedido e a gente confirma as opções disponíveis."),
           ("Fazem decoração personalizada com nome?", "Fazemos. Mande a ideia em “Peça sob medida” no site ou pelo WhatsApp e receba valor e prazo sem compromisso.")]
    if NATAL:
        faq.insert(0, ("Vocês entregam antes do Natal?", "Sim. As peças de Natal são produzidas em poucos dias. Pedidos em Teófilo Otoni têm frete grátis e podem ser retirados com a gente."))
        lead = "Árvores, luminárias, presépio, enfeites e peças para a mesa da ceia, feitos na nossa produção em Teófilo Otoni (MG). Escolha a cor, compre pelo site e receba em casa com frete grátis na cidade."
        cta = ""
    else:
        lead = "Árvores, luminárias, presépio e enfeites feitos na nossa produção em Teófilo Otoni (MG). Fora da época de Natal, estas peças são feitas só por encomenda, pelo WhatsApp."
        cta = '<a class="b" href="/casa-e-utensilios/">Ver casa e utensílios</a>'
    corpo = f"""<h1>Decoração de Natal impressa em 3D em Teófilo Otoni</h1><p class="lead">{lead}</p>
<p class="cta">{cta}<a class="b b-l" href="{wa('Olá! Quero ver a decoração de Natal da 3DOn.')}" target="_blank" rel="noopener">Falar no WhatsApp</a></p>
<h2>Peças de Natal</h2>{grade(nat) if NATAL else grade(nat).replace('type="button" data-add=', 'type="button" hidden data-add=')}{faq_html(faq)}"""
    pagina("natal/", "Decoração de Natal 3D em Teófilo Otoni | 3DOn Impressões",
           "Decoração de Natal impressa em 3D em Teófilo Otoni: árvores, luminárias, presépio e enfeites. " + ("Compre online com frete grátis na cidade." if NATAL else "Feitos por encomenda."),
           corpo, imagem="/img/arvores-espiral.jpg", jsonld=[faq_ld(faq), lista_ld(nat)], crumbs=[("Início", "/"), ("Decoração de Natal", "/natal/")], imagens=[foto_url(p) for p in nat])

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
<p class="cta"><a class="b" href="/#personalizado">Mandar minha ideia</a><a class="b b-l" href="{wa('Olá! Quero um orçamento de peça personalizada.')}" target="_blank" rel="noopener">Orçamento no WhatsApp</a></p>
{'<h2>Trabalhos recentes</h2><div class="obras">' + ''.join(obra(t) for t in destaque) + '</div><p><a href="/trabalhos/">Ver todos os trabalhos</a></p>' if destaque else ''}
<h2>O que fazemos</h2><div class="serv">{''.join(f'<div><h3>{E(n)}</h3><p>{E(d)}</p></div>' for n, d in serv)}</div>
<h2>Como funciona</h2><ol class="feat passos"><li>Você manda a foto, o desenho ou a logo pelo site ou WhatsApp.</li><li>A gente responde com valor, prazo e o projeto para você aprovar.</li><li>Imprimimos, conferimos e entregamos. Frete grátis em Teófilo Otoni.</li></ol>"""
    pagina("personalizados/", "Troféus, brindes e personalizados em 3D | 3DOn",
           "Troféus, placas de homenagem, bottons, chaveiros e brindes com a sua logo, impressos em 3D em Teófilo Otoni. Orçamento sem compromisso pelo WhatsApp.",
           corpo, imagem=f"/trabalhos/img/{T[0]['img']}" if T else CAPA, jsonld=[serv_ld], crumbs=[("Início", "/"), ("Personalizados", "/personalizados/")],
           imagens=[f"{URL}/trabalhos/img/{t['img']}" for t in destaque])

    # galeria de trabalhos
    gal_ld = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "Trabalhos entregues pela 3DOn Impressões",
              "image": [{"@type": "ImageObject", "contentUrl": f"{URL}/trabalhos/img/{t['img']}", "name": t["titulo"], "description": t["texto"], "datePublished": t["data"]} for t in T]}
    data_br = lambda x: "/".join(reversed(x.split("-")))
    itens = "".join(f'<article class="work" id="{t["id"]}"><img loading="lazy" decoding="async" src="/trabalhos/img/{t["img"]}" alt="{E(t["titulo"])}" width="600" height="750">'
                    f'<div class="c">{E(t["categoria"])}, {data_br(t["data"])}</div><h2 style="margin:0;font-size:21px">{E(t["titulo"])}</h2><p>{E(t["texto"])}</p>'
                    + (f'<a href="{E(t["instagram"])}" target="_blank" rel="noopener">Ver no Instagram</a>' if t.get("instagram") else "") + "</article>" for t in T)
    corpo = f"""<h1>Trabalhos entregues</h1><p class="lead">Peças que a 3DOn imprimiu para clientes de Teófilo Otoni e região: troféus, brindes com logo, decoração e projetos sob medida.</p>
<p class="cta" style="margin-bottom:36px!important"><a class="b" href="/#personalizado">Quero uma peça assim</a></p><div class="obras">{itens}</div>"""
    pagina("trabalhos/", "Trabalhos entregues em impressão 3D | 3DOn Teófilo Otoni",
           "Galeria de trabalhos da 3DOn Impressões: troféus personalizados, bottons e brindes com logo, decoração e peças sob medida impressas em 3D.",
           corpo, imagem=f"/trabalhos/img/{T[0]['img']}" if T else CAPA, jsonld=[gal_ld], crumbs=[("Início", "/"), ("Trabalhos", "/trabalhos/")], imagens=[f"{URL}/trabalhos/img/{t['img']}" for t in T])

    # páginas de busca local (site/dados/paginas.json)
    precos = sorted(p["price"] for p in V) or [0]
    sub = lambda x: x.replace("{min}", brl(precos[0])).replace("{max}", brl(precos[-1])).replace("{n}", str(len(V)))
    for pg in PAGINAS:
        if pg.get("tema") in ("bichos", "fe", "empresas"):   # seções com desenho próprio
            t = pg["tema"]; ps = [p for p in V if p["cat"] in (pg.get("produtos") or [])]
            faq = [(q, sub(a)) for q, a in pg["faq"]]; pg = {**pg, "faq": faq}
            meio = {"bichos": lambda: bichos.miolo(ps, pg, PAGINAS), "fe": lambda: fe.miolo(ps, pg, PAGINAS), "empresas": lambda: empresas.miolo(pg, T, PAGINAS), "trofeus": lambda: trofeus.miolo(pg, T, PAGINAS)}[pg.get("modelo", t)]()
            serv = {"@context": "https://schema.org", "@type": "Service", "serviceType": pg.get("servico", pg["h1"]), "name": pg["h1"], "description": pg["descricao"], "provider": LOJA, "url": f"{URL}/{pg['slug']}/",
                    "areaServed": [{"@type": "City", "name": "Teófilo Otoni"}, {"@type": "Country", "name": "Brasil"}]}
            tt = [x for x in T if x["categoria"] in (pg.get("trabalhos") or [])]
            pagina(f"{pg['slug']}/", pg["titulo"], sub(pg["descricao"]), "", imagem=pg["imagem"] if pg.get("modelo") else f"/img/og-{t}.jpg", jsonld=([lista_ld(ps)] if ps else [serv]) + [faq_ld(faq)], crumbs=[("Início", "/"), (pg["menu"], f"/{pg['slug']}/")],
                   tema=t, folhas=(f"{t}.css",), miolo=meio, imagens=[foto_url(p) for p in ps] + [f"{URL}/trabalhos/img/{x['img']}" for x in tt])
            continue
        corpo = [f"<h1>{E(pg['h1'])}</h1><p class=\"lead\">{E(sub(pg['lead']))}</p>",
                 f'<p class="cta"><a class="b" href="{"#orcamento" if pg.get("formulario") else wa(pg["whatsapp"])}"{"" if pg.get("formulario") else " target=_blank rel=noopener"}>Orçamento grátis no WhatsApp</a>'
                 '<a class="b b-l" href="/#personalizado">Mandar minha ideia pelo site</a></p>']
        cats = pg.get("trabalhos")
        tt = T if cats == "todos" else [t for t in T if t["categoria"] in (cats or [])]
        if tt:
            corpo.append('<h2>Trabalhos que já entregamos</h2><div class="obras">' + "".join(obra(t) for t in tt[:6]) + "</div>")
        for x in pg.get("secoes", []):
            corpo.append(f"<h2>{E(x['h2'])}</h2>")
            if x.get("texto"):
                corpo.append(f"<p>{E(sub(x['texto']))}</p>")
            if x.get("itens"):
                corpo.append('<ul class="feat">' + "".join(f"<li>{E(i)}</li>" for i in x["itens"]) + "</ul>")
            if x.get("passos"):
                corpo.append('<ol class="feat passos">' + "".join(f"<li>{E(i)}</li>" for i in x["passos"]) + "</ol>")
        if pg.get("formulario"):
            corpo.append(FORM_EMPRESA)
        _pc = pg.get("produtos")
        pp = V if _pc == "todos" else [p for p in V if p.get("cat") in (_pc if isinstance(_pc, list) else [_pc])]
        if pp:
            corpo.append("<h2>Prontos para comprar agora</h2>" + grade(pp[:pg.get("limite", 8)]))
        faq = [(q, sub(a)) for q, a in pg.get("faq", [])]
        if faq:
            corpo.append(faq_html(faq))
        corpo.append('<h2>Veja também</h2><p class="fil">' + "".join(f'<a href="/{o["slug"]}/">{E(o["menu"])}</a>' for o in PAGINAS if o["slug"] != pg["slug"])
                     + '<a href="/casa-e-utensilios/">Casa e utensílios</a><a href="/personalizados/">Personalizados</a><a href="/trabalhos/">Trabalhos</a></p>')
        ld = [{"@context": "https://schema.org", "@type": "Service", "serviceType": pg.get("servico", pg["h1"]), "name": pg["h1"],
               "description": pg["descricao"], "provider": LOJA, "url": f"{URL}/{pg['slug']}/",
               "areaServed": [{"@type": "City", "name": "Teófilo Otoni"}, {"@type": "Country", "name": "Brasil"}]}]
        if faq:
            ld.append(faq_ld(faq))
        pagina(f"{pg['slug']}/", pg["titulo"], sub(pg["descricao"]), "".join(corpo), imagem=pg.get("imagem", CAPA), jsonld=ld, crumbs=[("Início", "/"), (pg["menu"], f"/{pg['slug']}/")],
               tema=pg.get("tema", "loja"), imagens=[f"{URL}/trabalhos/img/{t['img']}" for t in tt[:6]] + [foto_url(p) for p in pp[:8]])

    # políticas da loja (exigidas pelo Google Merchant Center)
    corpo = f"""<h1>Pagamento, entrega, trocas e devoluções</h1>
<p class="lead">Como funcionam os pedidos da 3DOn Impressões, de Teófilo Otoni (MG). Qualquer dúvida, fale com a gente no WhatsApp (33) 99703-2346.</p>
<h2 id="pagamento">Pagamento</h2><p>Aceitamos Pix, cartão de crédito, cartão de débito e boleto. No site, o pagamento é feito na página do Mercado Pago: a 3DOn não vê nem guarda os dados do seu cartão. Se preferir, feche o pedido pelo WhatsApp. O pedido entra em produção depois da confirmação do pagamento.</p>
<h2 id="prazo">Prazo de produção</h2><p>Peças do catálogo: até 3 dias úteis. Peças personalizadas: até 5 dias úteis depois que você aprova a prévia do projeto.</p>
<h2 id="entrega">Entrega e retirada</h2><ul class="feat">{"".join(f"<li>{E(x)}</li>" for x in frete_linhas())}<li>Retirada em Teófilo Otoni: combinada pelo WhatsApp, sem custo.</li></ul><p style="margin-top:16px">O valor é para até 3 peças. Pedidos maiores têm um acréscimo pelo peso, que aparece no carrinho antes do pagamento. O prazo de transporte conta depois da produção, de até 3 dias úteis.</p><p>Comprou no site? Acompanhe em <a href="/meus-pedidos/">Meus pedidos</a>.</p>
<h2 id="trocas">Trocas e devoluções</h2>
<p><strong>Desistência:</strong> você pode desistir da compra em até 7 dias corridos depois de receber o produto, como prevê o Código de Defesa do Consumidor (art. 49). A peça deve voltar sem uso. Devolvemos o valor pago, incluindo o frete.</p>
<p><strong>Defeito:</strong> se a peça chegar com defeito, avise em até 30 dias depois de receber. Fazemos uma nova peça, trocamos por outra ou devolvemos o valor, como você preferir.</p>
<p><strong>Personalizados:</strong> são feitos conforme a prévia aprovada por você. Se a peça chegar com defeito ou diferente da prévia, refazemos sem custo ou devolvemos o valor.</p>
<p><strong>Como pedir:</strong> mande uma mensagem no WhatsApp (33) 99703-2346 ou para 3donimpressoes@gmail.com com o número do pedido e uma foto da peça. O reembolso é feito pelo mesmo meio de pagamento em até 7 dias úteis depois que recebemos a peça de volta.</p>
<h2 id="quem-somos">Quem somos</h2><p>A 3DOn Impressões é uma loja de impressão 3D de Teófilo Otoni (MG). Produzimos aqui mesmo, peça por peça, decoração, utilidades, brindes, troféus e peças personalizadas. Atendemos pessoas e empresas, com venda pelo site, pelo WhatsApp, pelo Instagram e pelo Mercado Livre. A 3DOn Impressões é uma marca da Gomes de Oliveira Comunicação Ltda (CNPJ 65.297.972/0001-35), que emite a nota fiscal de todas as vendas.</p>
<h2 id="privacidade">Política de privacidade</h2>
<p>Usamos seus dados (nome, telefone, e-mail e endereço de entrega) só para atender o seu pedido, emitir a nota e fazer a entrega. Não vendemos nem compartilhamos seus dados com terceiros, exceto com quem precisa deles para concluir o pedido (Mercado Pago e transportadora).</p>
<p>Em <a href="/meus-pedidos/">Meus pedidos</a>, a compra só aparece para quem informa o WhatsApp do pedido junto com o CEP da entrega ou o número do pedido. Nome, telefone e endereço não são mostrados. Para proteger seus dados, contamos as consultas erradas por 15 minutos.</p>
<p>As peças que você põe no carrinho ficam guardadas só no seu navegador, por até 30 dias. As fotos enviadas em “Peça sob medida” ficam em um serviço de imagens (Cloudinary) para a gente analisar o seu pedido.</p>
<p>O site usa cookies do Google Analytics, do Google Ads e da Meta (Facebook e Instagram) para medir visitas e cliques. Você pode bloquear cookies no seu navegador. Para ver, corrigir ou apagar seus dados, como prevê a LGPD (Lei 13.709/2018), escreva para 3donimpressoes@gmail.com.</p>
<h2 id="contato">Contato</h2><ul class="feat"><li>WhatsApp (33) 99703-2346 e (33) 98812-8255</li><li>E-mail 3donimpressoes@gmail.com</li><li>Instagram @3don_impressoes</li><li>Rua Levy de Castro Pires, 270, Ipiranga, Teófilo Otoni, MG, CEP 39801-009</li><li>Gomes de Oliveira Comunicação Ltda, CNPJ 65.297.972/0001-35</li></ul>"""
    pagina("politicas/", "Pagamento, entrega, trocas e devoluções | 3DOn Impressões",
           "Formas de pagamento, prazos de produção, frete grátis em Teófilo Otoni, trocas e devoluções da 3DOn Impressões.",
           corpo, crumbs=[("Início", "/"), ("Políticas da loja", "/politicas/")])

    # meus pedidos: consulta do cliente, fora do Google e do sitemap
    pagina("meus-pedidos/", "Meus pedidos | 3DOn Impressões", "Acompanhe o pagamento, a produção e a entrega do seu pedido na 3DOn Impressões.",
           pedidos.corpo(), crumbs=[("Início", "/"), ("Meus pedidos", "/meus-pedidos/")], folhas=("paginas.css", "pedidos.css"), cabeca=pedidos.cabeca(), noindex=True)

    # sitemap com imagens; a data de cada página só muda quando o conteúdo dela muda
    arq = os.path.join(SITE, "dados", "sitemap-datas.json")
    datas = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    novas = {}
    for u, imgs, txt in PAGINAS_FEITAS:
        h = hashlib.md5(txt.encode()).hexdigest()[:10]; ant = datas.get(u, {})
        novas[u] = ant if ant.get("h") == h else {"h": h, "d": HOJE}
        sm.append(f"  <url><loc>{u}</loc><lastmod>{novas[u]['d']}</lastmod>" + "".join(f"<image:image><image:loc>{i}</image:loc></image:image>" for i in imgs[:20]) + "</url>")
    sm.append("</urlset>")
    gravar("sitemap.xml", "\n".join(sm) + "\n")
    json.dump(novas, open(arq, "w", encoding="utf-8"), indent=0)

    # feed do Google Merchant Center (produtos grátis no Google Shopping)
    # título: "titulo" do catálogo, com as palavras que as pessoas buscam. categoria: só onde Decoração (696) está certa; no resto o Google escolhe.
    # rótulos: tema e faixa de preço, para dar lances diferentes na campanha de Shopping.
    # frete no feed: vale mais que o da conta. Um valor por estado, a mesma conta do site para 1 peça (site/loja/frete.js).
    def frete_feed(preco):
        linhas = []
        for x in FRETE["faixas"].values():
            v = 0 if x["gratis"] and preco >= x["gratis"] else x["preco"]
            prazo = f'<g:min_handling_time>1</g:min_handling_time><g:max_handling_time>{FRETE["producao"]}</g:max_handling_time><g:min_transit_time>{x["dias"][0]}</g:min_transit_time><g:max_transit_time>{x["dias"][1]}</g:max_transit_time>'
            linhas += [f'<g:shipping><g:country>BR</g:country><g:region>{uf}</g:region><g:price>{v:.2f} BRL</g:price>{prazo}</g:shipping>' for uf in x["ufs"]]
        return "\n".join(linhas)
    it = []
    for p in V:
        boneco = p["cat"] in ("articulados", "sensorial")
        texto = " ".join([p.get("desc", ""), "Peça de plástico para colecionar e decorar, indicada para maiores de 14 anos." if boneco else "", "Peça em PLA, impressa em 3D na nossa produção em Teófilo Otoni (MG), pronta em até 3 dias úteis.",
                          "Escolha a cor ao fazer o pedido. Enviamos para todo o Brasil, com nota fiscal."])
        cat = "<g:google_product_category>696</g:google_product_category>" if p["cat"] == "fe" or set(p.get("grupo", "").split()) & {"decoracao", "plantas"} else ""
        nivel = "ate-25" if p["price"] < 25 else "25-a-35" if p["price"] < 35 else "35-ou-mais"
        it.append(f"""<item><g:id>{p['id']}</g:id><g:title>{E(p.get('titulo', p['name']) + ', impressão 3D')}</g:title><g:description>{E(re.sub(' +', ' ', texto))}</g:description>
<g:link>{URL}/produto/{p['id']}/</g:link><g:image_link>{foto_url(p)}</g:image_link><g:availability>in_stock</g:availability>
<g:price>{p['price']:.2f} BRL</g:price><g:condition>new</g:condition><g:brand>3DOn Impressões</g:brand><g:identifier_exists>no</g:identifier_exists>
{frete_feed(p['price'])}{cat}<g:product_type>{E(p.get('label','Decoração'))}</g:product_type><g:custom_label_0>{TEMA_DA_CAT.get(p['cat'], 'loja')}</g:custom_label_0><g:custom_label_1>{nivel}</g:custom_label_1></item>""")
    gravar("feed-google.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>3DOn Impressões</title><link>{URL}/</link><description>Produtos impressos em 3D</description>
{chr(10).join(it)}
</channel></rss>
""")

    # preços para o pagamento no site (site/api/checkout.js lê daqui, nunca do navegador)
    precos = {"_leia": "Gerado pelo ferramentas/gerar_site.py a partir de site/dados/catalogo.json. Não edite à mão.",
              "produtos": {p["id"]: {"nome": p["name"], "preco": round(float(p["price"]), 2), "img": p.get("img", "")} for p in P if p.get("price")}}
    json.dump(precos, open(os.path.join(SITE, "dados", "precos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(P)} produtos ({len(V)} na vitrine), {len(T)} trabalhos, {len(PAGINAS_FEITAS)} páginas no sitemap")


if __name__ == "__main__":
    gerar()
