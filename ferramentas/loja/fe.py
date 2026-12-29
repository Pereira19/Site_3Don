"""Tema Fé: oratório de nichos no azul-celeste, escolha pela ocasião do presente."""
import math
from .comum import *

NICHO = {"nossa-senhora-aparecida": "Para oratório, mesa ou presente.", "divino-espirito-santo": "Pomba com raios, para a parede.", "porta-terco-parede": "Com cruz em relevo.", "placa-tudo-posso": "Dá para fazer com outra frase.",
         "chaveiro-sagrado-coracao": "Acabamento dourado.", "chaveiro-medalha-sao-bento": "Medalha em relevo.", "marcador-de-biblia": "Detalhe em relevo na ponta."}
FUNDO = {"nossa-senhora-aparecida": "az", "divino-espirito-santo": "az", "porta-terco-parede": "cl", "placa-tudo-posso": "ou", "chaveiro-sagrado-coracao": "cl", "chaveiro-medalha-sao-bento": "az", "marcador-de-biblia": "ou"}
OCASIAO = {"batizado": ("Batizado", "chaveiro-sagrado-coracao", ["chaveiro-sagrado-coracao", "chaveiro-medalha-sao-bento", "divino-espirito-santo"]), "comunhao": ("Primeira comunhão", "porta-terco-parede", ["porta-terco-parede", "chaveiro-sagrado-coracao", "placa-tudo-posso"]),
           "crisma": ("Crisma", "chaveiro-medalha-sao-bento", ["divino-espirito-santo", "chaveiro-medalha-sao-bento", "chaveiro-sagrado-coracao"]), "catequese": ("Catequese", "marcador-de-biblia", ["marcador-de-biblia", "placa-tudo-posso", "chaveiro-medalha-sao-bento"]),
           "oratorio": ("Oratório em casa", "nossa-senhora-aparecida", ["nossa-senhora-aparecida", "divino-espirito-santo", "porta-terco-parede"])}


def raios(n=36, op=.55):
    o = ""
    for i in range(n):
        a = 2 * math.pi * i / n; r = 500 if i % 2 == 0 else 410; w = math.radians(1.7 if i % 2 == 0 else 1.05)
        o += f"M500 500L{500 + r * math.cos(a - w):.0f} {500 + r * math.sin(a - w):.0f}L{500 + r * math.cos(a + w):.0f} {500 + r * math.sin(a + w):.0f}z"
    return f'<svg class="ra" viewBox="0 0 1000 1000" aria-hidden="true"><path d="{o}" fill="#fff" fill-opacity="{op}"/></svg>'


def _cartao(p):
    oc = " ".join(k for k, (_, _, ids) in OCASIAO.items() if p["id"] in ids)
    tem = os.path.exists(os.path.join(SITE, "loja", "img", p["id"] + "-g.webp"))
    im = rec(p["id"], "", "(max-width:700px) 34vw, 230px") if tem else foto(p, 480, alt="", loading="lazy", decoding="async")
    return (f'<article class="pc nc" data-id="{p["id"]}" data-g="{p["cat"]} {p.get("grupo", "")} {oc}" data-p="{p["price"]:.2f}"><a class="ni {FUNDO.get(p["id"], "cl")}" href="/produto/{p["id"]}/" tabindex="-1" aria-hidden="true">{im}</a>'
            f'<h3><a href="/produto/{p["id"]}/">{E(p["name"])}</a></h3><p class="nc-d">{E(NICHO.get(p["id"], p["desc"]))}</p><p class="pc-p">{brl(p["price"])}</p><button class="b b-p" type="button" data-add="{p["id"]}" aria-label="Adicionar {E(p["name"])} ao carrinho">Adicionar</button></article>')


def miolo(ps, pg, paginas):
    I = {p["id"]: p for p in ps}; ordem = list(NICHO); mini = I.get("balanco-mini-jesus"); menor = brl(min(p["price"] for p in ps))
    lista = sorted((p for p in ps if p is not mini), key=lambda p: ordem.index(p["id"]) if p["id"] in ordem else 99)
    nav = [("Todos", "#tudo", 'data-filtro=""'), ("Imagens", "#tudo", 'data-filtro="imagem"'), ("Para a parede", "#tudo", 'data-filtro="parede"'), ("Chaveiros", "#tudo", 'data-filtro="chaveiros"'), ("Lembrancinhas", "#lembrancinhas", ""), ("Loja toda", "/", "")]
    alt = {"nossa-senhora-aparecida": "Imagem de Nossa Senhora Aparecida em verde-água", "divino-espirito-santo": "Pomba branca do Divino Espírito Santo com raios dourados", "porta-terco-parede": "Porta-terço de parede com três terços pendurados"}
    def altar(i, c, nome):
        if i not in I:
            return ""
        return f'<a class="al {c}" href="/produto/{i}/">{raios() if c == "me" else ""}<span class="ni az">{rec(i, alt[i], "(max-width:760px) 240px, 340px", eager=c == "me", so_pc=c != "me")}</span><span class="al-b">{nome}<b>{brl(I[i]["price"])}</b></span></a>'
    ocas = "".join(f'<a href="#tudo" data-filtro="{k}">{rec(im, "", "(max-width:760px) 110px, 190px")}<span>{n}</span></a>' for k, (n, im, _) in OCASIAO.items())
    chips = "".join(f'<button type="button" data-filtro="{f}" aria-pressed="{"false" if f else "true"}">{n}</button>' for f, n in [("", "Todos")] + [(k, v[0]) for k, v in OCASIAO.items()])
    frase = f'<article class="nc fr"><a class="ni" href="{wa("Olá, 3DOn! Quero uma placa com a minha frase.")}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><span>A frase da sua família aqui</span></a><h3>Placa com a sua frase</h3><p class="nc-d">Um versículo, um nome ou uma data.</p><a class="b b-l b-p" href="{wa("Olá, 3DOn! Quero uma placa com a minha frase.")}" target="_blank" rel="noopener">Pedir orçamento</a></article>'
    bloco = "" if not mini else f"""<section class="mj"><div class="mx"><a href="/produto/{mini['id']}/" tabindex="-1" aria-hidden="true">{rec("cena-mini-jesus", "", "(max-width:900px) 92vw, 620px")}</a><div><h2>Deus me sustenta, também no trabalho</h2><p>Jesus no balanço, porta-canetas com cruz e apoio para o celular. Para a mesa do escritório ou de estudo.</p><strong>{brl(mini['price'])}</strong>
<div class="mj-b"><button class="b" type="button" data-add="{mini['id']}">Adicionar ao carrinho</button><a href="/produto/{mini['id']}/">Ver detalhes</a></div></div></div></section>"""
    fila = "".join(rec(n, "", "110px") for n in ["chaveiro-sagrado-coracao", "chaveiro-medalha-sao-bento"] * 3)
    return f"""{topo('fe', nav, duas=False, dica="Buscar na loja", aviso=False)}
<main id="conteudo">
<section class="fh"><div class="mx"><h1>Presentes que levam a fé para dentro de casa</h1><p>Artigos religiosos impressos em 3D: imagens, porta-terços e lembrancinhas de batizado, comunhão e crisma, a partir de {menor}.</p><a class="b" href="#tudo">Escolher um presente</a>
<div class="als">{altar("nossa-senhora-aparecida", "es", "Nossa Senhora Aparecida")}{altar("divino-espirito-santo", "me", "Divino Espírito Santo, para a parede")}{altar("porta-terco-parede", "di", "Porta-terço de parede")}</div></div></section>
<section class="mx oc"><h2>Para qual momento é o presente?</h2><div class="ocs rol">{ocas}</div></section>
<section class="mx fp" id="tudo"><h2>Peças de fé feitas na nossa produção</h2><div class="fil" role="group" aria-label="Escolher pela ocasião">{chips}</div><p class="vh" id="quantas" role="status"></p><div class="grade" data-grade>{"".join(_cartao(p) for p in lista)}{frase}</div><div id="nada" hidden></div></section>
{bloco}
<section class="lb" id="lembrancinhas"><div class="mx"><div><h2>Lembrancinha para todos os convidados</h2><p>Chaveiros, marcadores de Bíblia e plaquinhas com nome e data, a partir de {menor} cada. O valor por peça muda conforme a quantidade. Peça com pelo menos uma semana de antecedência.</p><a class="b b-c" href="{wa(pg['whatsapp'])}" target="_blank" rel="noopener">Pedir orçamento no WhatsApp</a></div><div class="lb-f" aria-hidden="true">{fila}</div></div></section>
<div class="mx cz">{confianca()}</div>
{faq_html(pg['faq'])}
</main>{rodape(paginas)}{paineis('fe', nav[:5])}"""
