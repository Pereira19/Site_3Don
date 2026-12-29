"""Tema Casa: a bancada da cozinha. A pessoa escolhe pelo problema que quer resolver ou pelo quanto quer gastar."""
from .comum import *

CENA = [("vaso-avisa-regar", "Vaso que avisa", "Vaso com marcador de água e planta", "b2"), ("porta-ovos-queridinho", "Porta-ovos", "Porta-ovos em S com ovos", "b1"),
        ("tigela-pistache", "Tigela de pistache", "Tigela em espiral com pistaches", "b3"), ("porta-esponja", "Porta-esponja", "Porta-esponja de pia", "b4")]
PROBLEMAS = [("Ovo rolando na geladeira", "porta-ovos-queridinho", "t1 g"), ("Esponja sempre encharcada", "porta-esponja", "t2"), ("Talher molhado na gaveta", "escorredor-talheres", "t3"),
             ("Planta sem água de novo", "vaso-avisa-regar", "t4"), ("Cabo caindo atrás da mesa", "organizador-cabos-abacaxi", "t5"), ("Casca de pistache pela mesa", "tigela-pistache", "t6 g")]
FOTOS = [("cena-porta-velas", "Três porta-velas canelados acesos numa mesa de mármore", "porta-velas-canelado", "lar"), ("cena-hamster", "Caneca com hamster pescador segurando o sachê de chá", "suporte-cha-hamster", ""), ("cena-lava-legumes", "Bacia com tomates sendo lavados", "lava-legumes", "")]
FILTROS = [("", "Tudo"), ("cozinha", "Cozinha"), ("plantas", "Plantas"), ("mesa", "Mesa de trabalho"), ("decoracao", "Decoração")]
FAQ = [("Vocês enviam para outras cidades?", "Sim, enviamos para todo o Brasil. O frete segue a tabela da transportadora e é informado antes do pagamento. Em Teófilo Otoni a entrega é grátis."),
       ("Quanto tempo leva para ficar pronto?", "As peças do catálogo ficam prontas em até 3 dias úteis. Depois disso, some o prazo da entrega."),
       ("Posso escolher a cor?", "Sim. Escreva a cor no carrinho ou no WhatsApp ao fechar o pedido e a gente confirma as opções disponíveis."),
       ("Fazem uma peça na medida que eu preciso?", "Fazemos. Mande a foto do espaço e as medidas em “Peça sob medida” no site ou pelo WhatsApp e receba valor e prazo sem compromisso.")]


def miolo(casa, paginas):
    I = {p["id"]: p for p in casa}
    nav = [("Tudo para casa", "#tudo", 'data-filtro=""')] + [(n, "#tudo", f'data-filtro="{f}"') for f, n in FILTROS[1:]] + [("Até R$ 20", "#tudo", 'data-ate="20"'), ("Peça sob medida", "/#personalizado", ""), ("Loja toda", "/", "")]
    menor = brl(min(p["price"] for p in casa))
    cena = "".join(f'<a class="bk {c}" href="/produto/{i}/">{rec(i, alt, "(max-width:760px) 55vw, 380px", eager=c in ("b1", "b2"), so_pc=c in ("b3", "b4"))}<span class="et">{n}<b>{brl(I[i]["price"])}</b></span></a>' for i, n, alt, c in CENA if i in I)
    tiles = "".join(f'<article class="tl {c}"><h3>{t}</h3><a class="tl-f" href="/produto/{i}/" tabindex="-1" aria-hidden="true">{rec(i, "", "(max-width:760px) 45vw, 400px")}</a>'
                    f'<div class="tl-p"><a href="/produto/{i}/">{E(I[i]["name"])}</a><strong>{brl(I[i]["price"])}</strong></div><button class="b b-p" type="button" data-add="{i}" aria-label="Adicionar {E(I[i]["name"])} ao carrinho">Adicionar</button></article>' for t, i, c in PROBLEMAS if i in I)
    fotos = "".join(f'<a class="{c}" href="/produto/{i}/">{rec(im, alt, "(max-width:760px) 66vw, 560px")}<span>{E(I[i]["name"])}<strong>{brl(I[i]["price"])}</strong></span></a>' for im, alt, i, c in FOTOS if i in I)
    gasto = "".join(f'<a href="#tudo" data-ate="{v}">até<strong>R$ {v}</strong>{sum(p["price"] <= v for p in casa)} peças para casa</a>' for v in (20, 30, 45))
    chips = "".join(f'<button type="button" data-filtro="{f}" aria-pressed="{"false" if f else "true"}">{n}</button>' for f, n in FILTROS)
    return f"""{topo('casa', nav, duas=True, dica="Buscar porta-ovos, vaso, suporte")}
<main id="conteudo">
<section class="bc"><div class="mx bc-g"><div class="bc-t"><h1>Cozinha resolvida, peça por peça.</h1><p>Utensílios e organizadores em impressão 3D, feitos na nossa produção, a partir de {menor}.</p>
<div class="bc-b"><a class="b" href="#tudo" data-filtro="">Ver tudo para casa {ic('seta', 20)}</a><a class="b b-c" href="#tudo" data-ate="20">Presentes até R$ 20</a></div></div><div class="bc-c">{cena}</div></div></section>
<div class="mx so-fil"><div class="fil" role="group" aria-label="Escolher por lugar da casa">{chips.replace('<button type="button"', '<a href="#tudo"').replace('</button>', '</a>').replace(' aria-pressed="true"', '').replace(' aria-pressed="false"', '')}</div></div>
<section class="mx pb"><h2>Qual destes problemas é o da sua casa?</h2><div class="tls">{tiles}</div></section>
<section class="mx ms"><h2>Na mesa posta e na hora do chá</h2><div class="fts rol">{fotos}</div></section>
<section class="gs"><div class="mx"><h2>Quanto você quer gastar?</h2><div>{gasto}</div></div></section>
<section class="mx td" id="tudo"><div class="cab"><h2>Utensílios e organizadores para casa</h2><p id="quantas" role="status">{len(casa)} peças</p></div><div class="fil" role="group" aria-label="Filtrar as peças">{chips}</div>
<div class="grade" data-grade>{"".join(cartao(p) for p in casa)}</div><div id="nada" hidden></div></section>
<section class="md"><div class="mx"><div><h2>Precisa em outra medida?</h2><p>Mande a foto do espaço e as medidas. Você recebe valor e prazo pelo WhatsApp, sem compromisso.</p></div><a class="b" href="/#personalizado">{ic('foto')}Mandar a foto do espaço</a></div></section>
<div class="mx cz">{confianca()}</div>
{faq_html(FAQ)}
</main>{rodape(paginas)}{paineis('casa', nav[:6])}"""
