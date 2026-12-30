"""Página de produto: usa as cores e fontes do tema da seção da peça."""
from .comum import *

MAIS = {"decor": "Mais peças para casa", "articulados": "Mais bichos que mexem", "sensorial": "Mais bichos que mexem", "fe": "Mais presentes de fé", "chaveiros": "Mais presentes de fé", "natal": "Peças para a sua casa"}


def miolo(p, outros, paginas, tema, migalha, encomenda):
    pedir = wa(f"Olá! Quero o produto: {p['name']} ({brl(p['price'])}).")
    duvida = wa(f"Olá, 3DOn! Tenho uma dúvida sobre: {p['name']}.")
    if encomenda:
        compra = f'<div class="pr-b"><a class="b" id="comprar" href="{pedir}" target="_blank" rel="noopener">{ic("wa")}Encomendar pelo WhatsApp</a></div>'
        barra = f'<a class="b" href="{pedir}" target="_blank" rel="noopener">Encomendar</a>'
    else:
        compra = (f'<div class="pr-b"><button class="b" id="comprar" type="button" data-add="{p["id"]}" data-ja>{ic("sacola")}Adicionar ao carrinho</button>'
                  f'<a class="b b-l" href="{duvida}" target="_blank" rel="noopener">{ic("wa")}Tirar dúvida</a></div>')
        barra = f'<button class="b" type="button" data-add="{p["id"]}" data-ja>Adicionar</button>'
    ficha = [("Material", "PLA, impresso camada por camada"), ("Produção", "Até 3 dias úteis, em Teófilo Otoni (MG)"), ("Cor", "Você escolhe: escreva no carrinho e a gente confirma as opções")]
    if p.get("age"):
        ficha.append(("Idade", "Peça colecionável, para maiores de 14 anos"))
    se = FRETE["faixas"]["se"]
    padrao = f"Grátis em Teófilo Otoni e a partir de R$ {se['gratis']} em MG, SP, RJ e ES."
    frete = "" if encomenda else (f'<form class="fr" id="fretePr" novalidate><label for="cepPr">Frete e prazo para o seu CEP</label><div><input id="cepPr" inputmode="numeric" autocomplete="postal-code" placeholder="00000-000" maxlength="9">'
             f'<button class="b b-p b-e" type="submit">Calcular</button></div><p id="fretePrT" role="status">{padrao}</p></form>')
    ficha += [("Entrega", f"Todo o Brasil. {padrao}"), ("Retirada", "Em Teófilo Otoni, sem custo, com horário combinado pelo WhatsApp"), ("Garantia", "7 dias para desistir e 30 dias para avisar de defeito")]
    nav = {"casa": "/casa-e-utensilios/", "bichos": "/articulados-e-sensoriais-teofilo-otoni/", "fe": "/artigos-religiosos-3d-teofilo-otoni/"}.get(tema, "")
    lg = {"bichos": "preto"}.get(tema, "claro")
    return f"""{topo(tema, logo_t=lg, atual=nav)}
<main id="conteudo"><div class="mx"><nav class="mig" aria-label="Você está em">{migalha}</nav>
<div class="pr"><div class="pr-f">{foto(p, 900, fetchpriority="high")}</div>
<div class="pr-i"><h1>{E(p['name'])}</h1><p class="pr-d">{E(p.get('desc', ''))}</p><p class="pr-p">{brl(p['price'])}</p><p class="pr-g">{"Feito só por encomenda fora da época de Natal." if encomenda else "Pix, cartão em até 6x ou boleto."}</p>
{compra}
{frete}
<ul class="pr-c"><li>{ic('rel')}Pronto em até 3 dias úteis, antes do envio</li><li>{ic('nota')}Pagamento pelo Mercado Pago e nota fiscal em todo pedido</li><li>{ic('volta')}7 dias para desistir, com o valor e o frete de volta</li></ul></div></div>
<section class="fic"><h2>Sobre a peça</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in ficha)}</dl></section>
<section class="tb-m"><h2>{MAIS.get(p['cat'], 'Mais peças')}</h2><div class="grade">{"".join(cartao(q) for q in outros)}</div></section></div></main>
<div class="barra" id="barra" inert><div><span>{E(p['name'])}</span><strong>{brl(p['price'])}</strong></div>{barra}</div>
{rodape(paginas)}{paineis()}"""
