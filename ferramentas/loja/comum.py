"""Peças comuns a todas as páginas da loja: temas (cores e fontes), cabeçalho, busca, menu, carrinho, rodapé e cartão de produto.

Cada página escolhe um tema. O HTML e o JavaScript são os mesmos; só as variáveis de cor e fonte mudam.
"""
import datetime as dt, hashlib, html, json, os, re, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
SITE = os.path.join(RAIZ, "site")
URL = "https://loja3don.com.br"
WA = "5533997032346"
E = html.escape
NB = "\u00a0"
FRETE = json.load(open(os.path.join(SITE, "dados", "frete.json"), encoding="utf-8"))   # tabela de frete: a mesma do carrinho e do pagamento


def natal(d=None):
    """Natal só de 1/11 a 24/12. No resto do ano as peças de Natal saem da vitrine e as páginas delas continuam."""
    d = d or dt.date.today()
    return d.month == 11 or (d.month == 12 and d.day < 25)


def brl(v):
    return f"R${NB}{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def inteiro(v):
    return f"R${NB}{v:.0f}"


def wa(msg):
    return f"https://wa.me/{WA}?text={urllib.parse.quote(msg)}"


def versao(rel):
    """Marca do arquivo na URL: mudou o arquivo, o navegador baixa de novo."""
    return hashlib.md5(open(os.path.join(SITE, rel), "rb").read()).hexdigest()[:8]


# ---------------- fontes (arquivos próprios em site/loja/fontes, licença OFL) ----------------
_F = {  # nome: (arquivo, pesos, reserva local, ajuste da reserva)
    "Outfit": ("outfit", "400 800", "Arial Bold", "94.6%,105.7%,27.5%"),
    "Figtree": ("figtree", "400 800", "Arial", "101.2%,93.9%,24.7%"),
    "Gabarito": ("gabarito", "500 800", "Arial Bold", "94.1%,99.9%,27.6%"),
    "Onest": ("onest", "400 800", "Arial", "105.9%,91.6%,28.8%"),
    "Bagel Fat One": ("bagel", "400", "Arial Bold", "95%,122%,30.3%"),
    "Marcellus": ("marcellus", "400", "Times New Roman", "113.8%,85.6%,24.6%"),
    "Mulish": ("mulish", "400 800", "Arial", "104.5%,96.1%,23.9%"),
    "Archivo": ("archivo", "400 800", "Arial", "98%,89.6%,21.4%"),
    "Archivo Largo": ("archivo-largo", "800 900", "Arial Bold", "127.7%,68.8%,16.4%"),
}


def fontes(nomes):
    pre = css = ""
    for n in nomes:
        arq, w, res, aj = _F[n]; s, a, d = aj.split(",")
        u = f"/loja/fontes/{arq}.woff2"
        pre += f'<link rel="preload" href="{u}" as="font" type="font/woff2" crossorigin>'
        css += (f"@font-face{{font-family:'{n}';src:url({u}) format('woff2');font-weight:{w};font-display:swap}}"
                f"@font-face{{font-family:'{n} r';src:local('{res}'),local('{res.replace('Arial Bold', 'Arial-BoldMT')}'),local('{'Liberation Sans Bold' if 'Bold' in res else 'Liberation Serif' if 'Times' in res else 'Liberation Sans'}');"
                f"size-adjust:{s};ascent-override:{a};descent-override:{d};line-gap-override:0%}}")
    return pre, css


def _t(fd, fb, dw, **v):
    base = dict(sup="#F6F3EE", ln="#E4DED5", mu="#5C5750", r="14px", rb="10px", max="1280px", foco="#B4520B", ln2="#C9C1B5")
    base.update(v)
    serif = fd == "Marcellus"
    base["fd"] = f"'{fd}','{fd} r',{'serif' if serif else 'sans-serif'}"; base["fb"] = f"'{fb}','{fb} r',sans-serif"; base["dw"] = dw
    return {"fontes": [fd, fb], "css": ":root{" + ";".join(f"--{k}:{x}" for k, x in base.items()) + "}"}


# ink texto · bg fundo · ac/act botão · tb/tt topo · avb/avt faixa de aviso · pb/pt/ph rodapé · ib/it ícones do topo
TEMAS = {
    "loja": _t("Outfit", "Figtree", 700, ink="#1E1E21", bg="#fff", sup="#FFF6EC", ln="#EADFD2", mu="#5E564D", ac="#F1832F", act="#1E1E21",
               tb="#fff", tt="#1E1E21", bu="#1E1E21", avb="#1E1E21", avt="#fff", pb="#1E1E21", pt="#D9D3CB", ph="#F6A262", rb="12px", r="18px", cor="#1E1E21"),
    "casa": _t("Gabarito", "Onest", 800, ink="#14231F", bg="#fff", sup="#EDF3F1", ln="#D3DFDB", mu="#44524E", ac="#F1832F", act="#14231F",
               tb="#fff", tt="#14231F", bu="#14231F", avb="#14231F", avt="#fff", pb="#14231F", pt="#DDE8E4", ph="#fff", foco="#0E7C6B", cor="#0E7C6B"),
    "bichos": _t("Bagel Fat One", "Onest", 400, ink="#1C140D", bg="#fff", sup="#F7EFE4", ln="#E9DFD1", mu="#55493D", ac="#1C140D", act="#fff",
                 tb="#FFC91F", tt="#1C140D", bu="transparent", avb="#1C140D", avt="#fff", pb="#1C140D", pt="#F3E9DC", ph="#FFC91F", r="28px", rb="999px", foco="#1C140D", ib="#1C140D", it="#FFC91F", cor="#FFC91F", fp="'Onest','Onest r',sans-serif", pw="800"),
    "fe": _t("Marcellus", "Mulish", 400, ink="#12315A", bg="#fff", sup="#DDEFFB", ln="#C9DDEE", mu="#3C5273", ac="#12315A", act="#fff",
             tb="#fff", tt="#12315A", bu="#12315A", avb="#12315A", avt="#fff", pb="#12315A", pt="#DCE8F5", ph="#fff", r="6px", rb="4px", max="1240px", foco="#8A6212", cor="#79B6E6"),
    "empresas": _t("Archivo Largo", "Archivo", 800, ink="#1B1A1D", bg="#fff", sup="#ECEBE9", ln="#CFCDC9", mu="#55525A", ac="#F1832F", act="#1B1A1D",
                   tb="#F1832F", tt="#1B1A1D", bu="#1B1A1D", avb="#1B1A1D", avt="#fff", pb="#1B1A1D", pt="#DAD8DC", ph="#F1832F", r="0px", rb="0px", foco="#1B1A1D", cor="#F1832F"),
}
TEMA_DA_CAT = {"decor": "casa", "articulados": "bichos", "sensorial": "bichos", "fe": "fe", "chaveiros": "fe"}

# ---------------- ícones e logo ----------------
_I = {
    "busca": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>', "sacola": '<path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>', "x": '<path d="M6 6l12 12M18 6 6 18"/>', "seta": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "rel": '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>', "cam": '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="1.800"/><circle cx="17.500" cy="18" r="1.800"/>',
    "nota": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3z"/><path d="M9 8h6M9 12h6"/>', "volta": '<path d="M4 9h11a5 5 0 0 1 0 10h-4"/><path d="M8 5 4 9l4 4"/>',
    "foto": '<path d="M4 8h4l1.500-2.500h5L16 8h4v11H4z"/><circle cx="12" cy="13" r="3.500"/>',
    "wa": '<path d="m4 20 1.300-4A8 8 0 1 1 8.200 18.800L4 20z"/><path d="M9 9.500c0 3 2.500 5.500 5.500 5.500l1-1.800-2-1-1 .8c-.9-.4-1.600-1.100-2-2l.8-1-1-2L9 9.500z"/>',
    "mexe": '<path d="M3 9c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/><path d="M3 16c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/>', "pix": '<path d="M12 3l9 9-9 9-9-9z"/>',
    "caixa": '<path d="m4 8 8-4 8 4v8.500L12 21l-8-4.500V8z"/><path d="m4 8 8 4.500L20 8M12 12.500V21M8 6l8 4.300"/>',
}


def ic(n, s=22, w=1.8):
    return (f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round">{_I[n]}</svg>')


def logo(tipo, h=42):
    arq = {"claro": "logo-claro", "escuro": "logo-escuro", "preto": "logo-uma-cor"}[tipo]
    return f'<img src="/loja/{arq}.svg" alt="3DOn Impressões" width="{round(h * 598 / 172)}" height="{h}">'


def foto(p, s=480, **a):
    """Foto do produto em WebP (site/img/w), com a JPG original de reserva."""
    base = p["img"].rsplit(".", 1)[0]; w = f"img/w/{base}-{s}.webp"
    src = "/" + w if os.path.exists(os.path.join(SITE, w)) else "/img/" + p["img"]
    alt = E(a.pop("alt", p["name"])); at = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<img src="{src}" alt="{alt}" width="{s}" height="{s}"{at}>'


def rec(n, alt, sizes="50vw", cls="", eager=False, so_pc=False):
    """Recorte ou cena de site/loja/img em duas larguras. so_pc: aparece já na capa do computador e nem é baixada no celular."""
    from_ = os.path.join(SITE, "loja", "img")
    p, g = f"{n}-p.webp", f"{n}-g.webp"
    wp, hp = _dim(os.path.join(from_, p)); wg, hg = _dim(os.path.join(from_, g))
    c = f' class="{cls}"' if cls else ""
    load = ' fetchpriority="high"' if eager else "" if so_pc else ' loading="lazy" decoding="async"'
    img = f'<img{c} src="/loja/img/{g}" srcset="/loja/img/{p} {wp}w, /loja/img/{g} {wg}w" sizes="{sizes}" width="{wg}" height="{hg}" alt="{E(alt)}"{load}>'
    return f'<picture><source media="(max-width:760px)" srcset="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7">{img}</picture>' if so_pc else img


_DIM = {}


def _dim(arq):
    """Largura e altura de um WebP sem precisar do Pillow (o robô do GitHub não tem)."""
    if arq not in _DIM:
        b = open(arq, "rb").read(40); t = b[12:16]
        if t == b"VP8X":
            _DIM[arq] = (1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little"))
        elif t == b"VP8L":
            n = int.from_bytes(b[21:25], "little"); _DIM[arq] = ((n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1)
        else:
            _DIM[arq] = (int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF)
    return _DIM[arq]


# ---------------- cabeçalho ----------------
SECOES = [("Casa e utensílios", "/casa-e-utensilios/", "porta-esponja", "#0E7C6B"), ("Bichos que mexem", "/articulados-e-sensoriais-teofilo-otoni/", "polvo-articulado", "#FFC91F"),
          ("Artigos religiosos", "/artigos-religiosos-3d-teofilo-otoni/", "divino-espirito-santo", "#79B6E6"), ("Troféus e brindes", "/brindes-para-empresas/", "trofeu-moto", "#F1832F")]
_FX = FRETE["faixas"]
AVISO = f"Frete grátis a partir de R$ {_FX['se']['gratis']} em MG, SP, RJ e ES"
AVISO_PC = " e em qualquer compra em Teófilo Otoni"


def _nomes(ufs):
    return ", ".join(ufs[:-1]) + " e " + ufs[-1]


def frete_linhas():
    """Tabela de frete em texto, para as políticas e as perguntas frequentes."""
    li = ["Teófilo Otoni: grátis em qualquer compra, entrega própria."]
    for x in _FX.values():
        li.append(f"{_nomes(x['ufs'])}: {brl(x['preco'])}" + (f", grátis a partir de R$ {x['gratis']}" if x["gratis"] else "") + f". Transporte de {x['dias'][0]} a {x['dias'][1]} dias úteis.")
    return li


def frete_frase():
    a, b = _FX["se"], _FX["perto"]
    return (f"Em Teófilo Otoni a entrega é grátis. Em {_nomes(a['ufs'])} o frete é {brl(a['preco'])} e sai grátis a partir de R$ {a['gratis']}. Em {_nomes(b['ufs'])} é {brl(b['preco'])}. "
            "Para os outros estados, digite o CEP na página do produto e veja o valor e o prazo na hora.")


def nav_loja():
    return [(n, h, "") for n, h, _, _ in SECOES] + ([("Natal", "/natal/", "")] if natal() else []) + [("Peça sob medida", "/#personalizado", ""), ("Trabalhos entregues", "/trabalhos/", "")]


def topo(tema="loja", nav=None, duas=True, logo_t="claro", dica="Buscar na loja", aviso=True, extra="", cart_txt=True, atual=""):
    """duas=True: logo, busca, pedidos e carrinho em cima e categorias embaixo. duas=False: tudo numa linha só, com Meus pedidos só no ícone."""
    nav = nav_loja() if nav is None else nav
    ln = "".join(f'<a href="{h}"{" " + a if a else ""}{" aria-current=page" if h == atual else ""}>{E(n)}</a>' for n, h, a in nav)
    n1 = "" if duas else f'<nav class="t-nav" aria-label="Categorias">{ln}</nav>'
    n2 = f'<div class="t-nav2"><nav class="mx t-nav" aria-label="Categorias">{ln}</nav></div>' if duas else ""
    av = (f'<div class="aviso"><div class="mx"><span>{AVISO}<i>{AVISO_PC}</i></span><a href="{wa("Olá, 3DOn! Vim pelo site.")}" target="_blank" rel="noopener">WhatsApp (33) 99703-2346</a></div></div>' if aviso else "")
    return f"""<a class="pula" href="#conteudo">Ir para o conteúdo</a>{av}
<header class="topo{'' if duas else ' uma'}" data-fundo><div class="mx topo-g">
<button class="tb so-cel" type="button" data-abre="menu" aria-label="Abrir menu" aria-haspopup="dialog">{ic('menu', 26, 2)}</button>
<a class="t-logo" href="/" aria-label="3DOn, página inicial">{logo(logo_t)}</a>{n1}
<form class="t-busca" role="search" action="/" autocomplete="off"><div class="t-campo">{ic('busca')}<input type="search" name="busca" placeholder="{E(dica)}" aria-label="{E(dica)}" enterkeyhint="search"><button class="tb t-x" type="button" aria-label="Limpar busca" hidden>{ic('x', 20)}</button></div><div class="t-res" id="resultados" hidden></div><p class="vh" id="buscaDiz" role="status"></p></form>
<div class="t-ics"><button class="tb so-cel t-lupa" type="button" aria-label="Buscar">{ic('busca', 25, 2)}</button>{extra}<a class="tb t-ped" href="/meus-pedidos/"{'' if duas else ' aria-label="Meus pedidos" title="Meus pedidos"'}{' aria-current="page"' if atual == '/meus-pedidos/' else ''}>{ic('caixa', 24)}{'<span class="t-ct">Meus pedidos</span>' if duas else ''}</a><button class="tb t-cart" type="button" data-abre="carrinho" aria-label="Abrir carrinho" aria-haspopup="dialog">{ic('sacola', 24)}{'<span class="t-ct">Carrinho</span>' if cart_txt else ''}<b class="t-n" data-conta hidden>0</b></button></div>
</div></header><div class="t-vao"></div>{n2}"""


# ---------------- menu do celular, carrinho, aviso e WhatsApp ----------------
def paineis(tema="loja", nav=None):
    sec = "".join(f'<li><a href="{h}"><span class="m-f" style="background:{c}">{rec(im, "", "56px")}</span>{E(n)}</a></li>' for n, h, im, c in SECOES)
    da_pag = "".join(f'<li><a href="{h}"{" " + a if a else ""}>{E(n)}</a></li>' for n, h, a in nav) if nav else ""
    resto = [("Peça sob medida", "/#personalizado"), ("Trabalhos entregues", "/trabalhos/"), ("Lembrancinhas", "/lembrancinhas-personalizadas/")] + ([("Natal", "/natal/")] if natal() else [])
    ajuda = [("Meus pedidos", "/meus-pedidos/"), ("Entrega e retirada", "/politicas/#entrega"), ("Trocas e devoluções", "/politicas/#trocas"), ("Quem somos", "/politicas/#quem-somos")]
    li = lambda xs: "".join(f'<li><a href="{h}">{E(n)}</a></li>' for n, h in xs)
    return f"""<div class="veu" data-fecha></div>
<div class="painel menu" id="menu" role="dialog" aria-modal="true" aria-label="Menu" inert><div class="p-t">{logo('claro', 34)}<button class="tb" type="button" data-fecha aria-label="Fechar menu">{ic('x', 24, 2)}</button></div>
<nav aria-label="Menu">{f'<h2>Nesta página</h2><ul class="m-2">{da_pag}</ul>' if da_pag else ''}<h2>Comprar</h2><ul class="m-1">{sec}</ul><ul class="m-2">{li(resto)}</ul><h2>Pedidos e ajuda</h2><ul class="m-2">{li(ajuda)}</ul></nav>
<a class="b" href="{wa('Olá, 3DOn! Vim pelo site.')}" target="_blank" rel="noopener">{ic('wa')}Falar no WhatsApp</a></div>
<div class="painel gav" id="carrinho" role="dialog" aria-modal="true" aria-label="Carrinho" inert><div class="p-t"><h2 id="cTit">Seu carrinho</h2><button class="tb" type="button" data-fecha aria-label="Fechar carrinho">{ic('x', 24, 2)}</button></div>
<div class="c-i" id="cItens"></div><div class="c-l" id="cLeve" hidden></div>
<form class="c-f" id="cForm" novalidate hidden><div class="c-g" id="cFalta" hidden><p role="status"></p><i aria-hidden="true"></i></div>
<fieldset class="c-r"><legend>Como você quer receber?</legend><label><input type="radio" name="recv" value="entrega" checked><span><b>Entrega</b>Todo o Brasil</span></label><label><input type="radio" name="recv" value="retirada"><span><b>Retirada</b>Em Teófilo Otoni</span></label></fieldset>
<p class="c-d" id="cRet" hidden>Combinamos o local e o horário em Teófilo Otoni, pelo WhatsApp.</p>
<div class="c-c" id="cEnt"><label for="cep">CEP de entrega</label><input id="cep" inputmode="numeric" autocomplete="postal-code" placeholder="00000-000" maxlength="9"><p class="c-d" id="cFrete" role="status"></p></div>
<div class="c-c"><label for="pObs">Cor ou observação (opcional)</label><input id="pObs" maxlength="200" placeholder="Ex.: verde e branco"></div>
<div class="c-c" id="dadosPg" hidden><h3>Para quem é o pedido?</h3><label for="pNome">Nome</label><input id="pNome" autocomplete="name" maxlength="60"><label for="pZap">WhatsApp com DDD</label><input id="pZap" type="tel" inputmode="tel" autocomplete="tel-national" maxlength="19"><div id="pEndBox" class="c-c" hidden><label for="pEnd">Endereço</label><input id="pEnd" autocomplete="street-address" maxlength="140" placeholder="Rua, número e bairro"></div></div>
<dl class="c-s"><div><dt>Peças</dt><dd id="cSub"></dd></div><div><dt>Frete</dt><dd id="cFreteV"></dd></div></dl>
<p class="c-t"><span>Total</span><strong id="cTotal"></strong></p>
<button class="b" type="submit" id="pagar" hidden>Pagar com Pix ou cartão</button><button class="b b-l" type="button" id="checkout">Finalizar pelo WhatsApp</button>
<p class="c-d" id="pagarInfo" hidden>Pagamento pelo Mercado Pago: Pix, cartão em até 6x ou boleto.</p></form></div>
<div class="dica" id="dica" role="status"><span></span><button type="button" data-abre="carrinho" hidden>Ver carrinho</button></div>
<a class="zap" href="{wa('Olá, 3DOn!')}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{ic('wa', 28, 2)}</a>"""


def rodape(paginas=(), tema="loja"):
    li = lambda xs: "".join(f'<li><a href="{h}">{E(n)}</a></li>' for n, h in xs)
    compra = [(n, h) for n, h, _, _ in SECOES] + [("Peça sob medida", "/#personalizado"), ("Catálogo em PDF", "/catalogo-3don.pdf")]
    ja = {h for _, h in compra}
    mais = [(o["menu"], f"/{o['slug']}/") for o in paginas if f"/{o['slug']}/" not in ja] + [("Trabalhos entregues", "/trabalhos/"), ("Personalizados", "/personalizados/")]
    ajuda = [("Meus pedidos", "/meus-pedidos/"), ("Pagamento", "/politicas/#pagamento"), ("Entrega e retirada", "/politicas/#entrega"), ("Trocas e devoluções", "/politicas/#trocas"), ("Privacidade", "/politicas/#privacidade"), ("Quem somos", "/politicas/#quem-somos")]
    return f"""<footer class="pe" data-fundo><div class="mx"><div class="pe-g">
<div class="pe-m">{logo('escuro', 38)}<p>Impressão 3D em Teófilo Otoni, MG. Rua Levy de Castro Pires, 270, Ipiranga, CEP 39801-009.</p><p>Pix, cartão, boleto e nota fiscal em todo pedido.</p></div>
<div><h2>Comprar</h2><ul>{li(compra)}</ul></div><div><h2>Mais páginas</h2><ul>{li(mais)}</ul></div><div><h2>Ajuda</h2><ul>{li(ajuda)}</ul></div>
<div><h2>Contato</h2><ul><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp (33) 99703-2346</a></li><li><a href="https://wa.me/5533988128255" target="_blank" rel="noopener">WhatsApp (33) 98812-8255</a></li><li><a href="mailto:3donimpressoes@gmail.com">3donimpressoes@gmail.com</a></li><li><a href="https://www.instagram.com/3don_impressoes/" target="_blank" rel="noopener">@3don_impressoes</a></li></ul></div>
</div><p class="pe-f">© {dt.date.today().year} 3DOn Impressões, marca de Gomes de Oliveira Comunicação Ltda, CNPJ 65.297.972/0001-35.</p></div></footer>"""


# ---------------- cartão de produto e blocos ----------------
def cartao(p, eager=False, escondido=False, big=False):
    g = " ".join(x for x in (p.get("cat", ""), p.get("grupo", "")) if x)
    tag = f'<span class="pc-n">{E(p["tag"])}</span>' if p.get("tag") else ""
    load = {"fetchpriority": "high"} if eager else {"loading": "lazy", "decoding": "async"}
    return (f'<article class="pc{" big" if big else ""}" data-id="{p["id"]}" data-g="{g}" data-p="{p["price"]:.2f}"{" hidden" if escondido else ""}><a class="pc-f" href="/produto/{p["id"]}/" tabindex="-1" aria-hidden="true">{foto(p, 900 if big else 480, **load)}{tag}</a>'
            f'<h3><a href="/produto/{p["id"]}/">{E(p["name"])}</a></h3>{"<p class=pc-d>" + E(p["desc"]) + "</p>" if big else ""}<p class="pc-p">{brl(p["price"])}</p><button class="b b-p" type="button" data-add="{p["id"]}" aria-label="Adicionar {E(p["name"])} ao carrinho">Adicionar</button></article>')


CONF = [("rel", "Pronto em até 3 dias úteis", "Depois, some o prazo da entrega."), ("cam", "Enviamos para todo o Brasil", f"Grátis em Teófilo Otoni e a partir de R$ {_FX['se']['gratis']} em MG, SP, RJ e ES."),
        ("nota", "Nota fiscal em todo pedido", "Loja com CNPJ e endereço."), ("volta", "7 dias para desistir", "Devolvemos o valor e o frete.")]


def confianca():
    return '<ul class="conf">' + "".join(f'<li>{ic(i, 30)}<div><strong>{t}</strong><span>{s}</span></div></li>' for i, t, s in CONF) + "</ul>"


def faq_html(faq, titulo="Perguntas frequentes"):
    return f'<section class="mx faq"><h2>{titulo}</h2><div>' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq) + "</div></section>"


# ---------------- página ----------------
def css(*arqs):
    s = "".join(open(os.path.join(AQUI, "css", a), encoding="utf-8").read() for a in arqs)
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    svg = lambda m: "url(\"data:image/svg+xml," + urllib.parse.quote(open(os.path.join(SITE, m.group(1)), encoding="utf-8").read(), safe=" =:/'(),;.-") + "\")"
    s = re.sub(r"url\(/(loja/img/[a-z]+\.svg)\)", svg, s)   # desenho de fundo vai dentro da página: aparece junto com o texto
    return re.sub(r"\s*\n\s*", "", s)


def documento(caminho, titulo, descricao, miolo, tema="loja", folhas=(), imagem="/img/og-3don-casa.jpg", ld=(), tag="", cabeca="", pre="", noindex=False):
    t = TEMAS[tema]; fp, fc = fontes(t["fontes"]); url = f"{URL}/{caminho}"
    img = imagem if imagem.startswith("http") else URL + imagem
    lds = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in ld)
    miolo = re.sub(r"R\$ (?=\d)", "R$" + NB, miolo)
    return f"""<!doctype html>
<!-- Gerado por ferramentas/gerar_site.py. Textos e desenho: ferramentas/loja/. Produtos e preços: site/dados/catalogo.json. -->
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(titulo)}</title><meta name="description" content="{E(descricao)}"><link rel="canonical" href="{url}">{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="3DOn Impressões"><meta property="og:title" content="{E(titulo)}"><meta property="og:description" content="{E(descricao)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="{t['css'].split('--avb:')[1].split(';')[0]}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/img/icon-48.png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest">{cabeca}
{pre}{fp}<style>{fc}{t['css']}{css('base.css', *folhas)}</style>{lds}{tag}
<script src="/loja/produtos.js?v={versao('loja/produtos.js')}" defer></script><script src="/loja/loja.js?v={versao('loja/loja.js')}" defer></script></head>
<body data-tema="{tema}">{miolo}</body></html>
"""
