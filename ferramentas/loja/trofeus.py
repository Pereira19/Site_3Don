"""Página de troféus: é a que recebe os cliques do anúncio "troféu personalizado". Usa o desenho da página de Empresas (empresas.css)."""
from .comum import *
from .empresas import PASSOS

ENTRA = ["A logo ou a arte do evento em relevo", "O nome de cada homenageado", "As cores da sua marca, com até 4 cores na mesma peça", "Troféu, placa, busto ou a peça que você imaginar", "Nota fiscal em todos os pedidos"]


def miolo(pg, T, paginas):
    nav = [("O que entra no troféu", "#entra", ""), ("Como funciona", "#como", ""), ("Trabalhos entregues", "/trabalhos/", ""), ("Brindes para empresas", "/brindes-para-empresas/", ""), ("Loja toda", "/", "")]
    zap = f'<a class="b b-e t-wa" href="{wa(pg["whatsapp"])}" target="_blank" rel="noopener" aria-label="WhatsApp (33) 99703-2346">{ic("wa")}<span>(33) 99703-2346</span></a>'
    degrau = lambda c, im, alt, rot, n: f'<div class="dg {c}">{rec(im, alt, "(max-width:760px) 42vw, 320px", eager=c == "d1")}<div><b aria-hidden="true">{n}</b><span>{rot}</span></div></div>'
    return f"""{topo('empresas', nav, duas=False, logo_t='preto', aviso=False, cart_txt=False, extra=zap)}
<main id="conteudo">
<section class="eh tr"><div class="mx eh-g"><div class="eh-t"><h1>{E(pg['h1'])}</h1><p>{E(pg['lead'])}</p><a class="b b-e so-c" href="#orcamento">Pedir orçamento {ic('seta', 20)}</a></div>
<div class="pod dois">{degrau("d1", "trofeu-moto", "Troféu vermelho e preto com uma moto em relevo e a logo do evento", "Campeonato e evento", 1)}{degrau("d2", "busto-mascote", "Troféu dourado com o mascote da empresa", "Mascote da empresa", 2)}</div></div></section>
<section class="oq" id="orcamento" aria-label="Pedir orçamento"><div class="mx"><form data-orcamento="Olá, 3DOn! Quero um orçamento de troféus."><label class="q1">Evento ou empresa<input name="Evento ou empresa" autocomplete="organization" placeholder="Nome"></label><label class="q2">Quantos troféus<input name="Quantidade" inputmode="numeric" placeholder="Ex.: 10"></label><label class="q3">Para quando<input name="Para quando" placeholder="Ex.: 5 de março"></label><label class="q4">Cidade da entrega<input name="Cidade" autocomplete="address-level2" placeholder="Cidade e estado"></label><button class="b" type="submit">Pedir orçamento {ic('seta', 22)}</button></form><p>Abre o WhatsApp com a mensagem pronta. Mande a logo na conversa. Sem compromisso.</p></div></section>
<section class="mx js" id="entra"><h2>Entregues em dezembro de 2026</h2><div class="js-g"><figure>{rec("obra-trofeus", "Troféus do Prêmio Mulheres Empreendedoras 2026 sobre mesa de madeira", "(max-width:900px) 92vw, 720px")}<figcaption><strong>Prêmio Mulheres Empreendedoras 2026</strong>Um troféu para cada homenageada, com o nome na base.</figcaption></figure>
<div class="entra"><h3>O que entra no seu troféu</h3><ul>{"".join(f"<li>{E(x)}</li>" for x in ENTRA)}</ul><a class="js-c" href="#orcamento"><span>O próximo pode ser o seu</span><b>Pedir orçamento {ic('seta', 22)}</b></a></div></div></section>
<section class="pa" id="como"><div class="mx"><h2>Você vê antes de a gente imprimir</h2><ol>{"".join(f"<li><b aria-hidden=true>{i}</b><div><h3>{t}</h3><p>{d}</p></div></li>" for i, (t, d) in enumerate(PASSOS, 1))}</ol></div></section>
{faq_html(pg['faq'])}
</main>{rodape(paginas)}{paineis('empresas', nav[:4])}"""
