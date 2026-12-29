"""Página inicial: peça da capa, seções, novidades, catálogo com filtros, peça sob medida e como fazemos."""
from .comum import *

CAPA = ("porta-ovos-queridinho", "Porta-ovos em S com ovos")
FILTROS = [("", "Todos"), ("decor", "Casa e utensílios"), ("articulados", "Articulados"), ("fe", "Religiosos"), ("chaveiros", "Chaveiros"), ("sensorial", "Sensoriais")]


def _portas(V):
    de = lambda *c: brl(min(p["price"] for p in V if p["cat"] in c))
    dados = [("casa", "Casa e utensílios", f"a partir de {de('decor')}", "/casa-e-utensilios/", "vaso-avisa-regar"),
             ("bichos", "Bichos que mexem", f"a partir de {de('articulados', 'sensorial')}", "/articulados-e-sensoriais-teofilo-otoni/", "polvo-articulado"),
             ("fe", "Artigos religiosos", f"a partir de {de('fe', 'chaveiros')}", "/artigos-religiosos-3d-teofilo-otoni/", "divino-espirito-santo"),
             ("emp", "Troféus e brindes", "com a sua logo", "/brindes-para-empresas/", "trofeu-moto")]
    return "".join(f'<a class="po po-{k}" href="{h}">{rec(im, "", "(max-width:700px) 44vw, 300px")}<span><strong>{n}</strong>{t}</span></a>' for k, n, t, h, im in dados)


def _catalogo(V, P, ja):
    """Mistura as seções para a primeira tela mostrar de tudo. O que já apareceu em cima vai para o fim da fila da seção;
    sensoriais e peças de Natal vão no fim (as de Natal, o navegador mostra ou esconde pela data)."""
    fila = [sorted((p for p in V if p["cat"] == c), key=lambda p: p["id"] in ja) for c in ("decor", "articulados", "fe", "chaveiros")]
    casa = fila[0]; meio = -(-len(casa) // 2)
    fila = [casa[:meio], fila[1], fila[2], casa[meio:], fila[3]]
    lista = [f[i] for i in range(max(map(len, fila))) for f in fila if i < len(f)]
    lista += [p for p in V if p["cat"] == "sensorial"]
    outros = [p for p in P if p["natal"] and not p.get("fora") and p not in lista]
    return "".join(cartao(p, escondido=i >= 8) for i, p in enumerate(lista)) + "".join(cartao(p, escondido=True) for p in outros)


def _destaque(ps, titulo, natal_, chamada, link, extra=""):
    sim = "sim" if natal_ else "nao"
    return (f'<section class="nov{" xm" if natal_ else ""}" id="{"natal" if natal_ else "casa"}" data-natal="{sim}"{" hidden" if natal_ != natal() else ""}><div class="mx"><div class="cab"><h2>{titulo}</h2>{extra}<a href="{link}">{chamada} {ic("seta", 20)}</a></div>'
            f'<div class="nov-g">{"".join(cartao(p, big=i == 0) for i, p in enumerate(ps))}</div></div></section>')


def miolo(P, V, T, paginas):
    cap = next(p for p in P if p["id"] == CAPA[0])
    ordem = {k: i for i, k in enumerate(["porta-velas-canelado", "lava-legumes", "tigela-pistache", "suporte-cha-hamster"])}   # a primeira ganha a foto larga
    novos = sorted((p for p in P if p.get("tag") == "Novo" and not p["natal"] and not p.get("fora") and p["id"] != CAPA[0]), key=lambda p: ordem.get(p["id"], 9))[:4]
    nat = [p for p in P if p["cat"] == "natal" and not p.get("fora")][:4]
    filtros = "".join(f'<button type="button" data-filtro="{f}" aria-pressed="{"true" if not f else "false"}">{n}</button>' for f, n in FILTROS)
    filtros += f'<button type="button" data-filtro="natal" data-natal="sim" aria-pressed="false"{"" if natal() else " hidden"}>Natal</button><button type="button" data-ate="20" aria-pressed="false">Até R$ 20</button>'
    passos = [("Escolha ou mande a ideia", "Uma peça da loja, uma foto ou um desenho.", 0), ("A gente modela", "Você confere e aprova antes.", 0), ("Imprime camada por camada", "0,2 mm por vez, até 4 cores na mesma peça.", 50), ("Acabamento e envio", "Com nota fiscal, para todo o Brasil.", 100)]
    img = rec("vaso-u", "", "220px")
    como = "".join(f'<li><div class="cf" style="--p:{p}%" aria-hidden="true">{img if p or i == 1 else ""}{img.replace("<img", "<img class=cf-s", 1) if p else ""}<i></i></div><h3>{t}</h3><p>{d}</p></li>' for i, (t, d, p) in enumerate(passos))
    faq = [("Quanto tempo leva para produzir?", "Até 3 dias úteis. Personalizados, até 5 dias úteis depois que você aprova a prévia."),
           ("Posso escolher as cores?", "Sim. Escreva a cor no carrinho ou no WhatsApp ao fechar o pedido e a gente confirma as opções disponíveis."),
           ("Como pago?", "Com Pix, cartão ou boleto, direto no site pelo Mercado Pago. Se preferir, feche o pedido pelo WhatsApp."),
           ("Como recebo meu pedido?", "Você retira com a gente ou recebe no seu endereço. Em Teófilo Otoni o frete é sempre grátis. Para outras cidades, o frete segue a tabela da transportadora e é informado antes do pagamento."),
           ("Vocês fazem peças personalizadas?", "Sim, para empresas, presentes ou uso próprio. Mande a foto ou a ideia em “Peça sob medida” e respondemos com valor e prazo.")]
    return f"""{topo(dica="Buscar porta-ovos, polvo, presente")}
<main id="conteudo">
<section class="ha"><div class="mx ha-g"><div class="ha-t"><h1>Sua casa, <em>camada por camada.</em></h1><p>Utensílios, organizadores e presentes impressos em 3D na nossa produção, em Teófilo Otoni.</p>
<div class="ha-b"><a class="b" href="/casa-e-utensilios/">Ver peças para casa {ic('seta', 20)}</a><a class="b b-l" href="#personalizado">Tenho uma ideia</a></div></div>
<div class="ha-p"><svg class="ha-on" viewBox="0 0 600 600" aria-hidden="true"><g fill="none" stroke="#F1832F" stroke-width="58" stroke-linecap="round"><path d="M425 122a245 245 0 1 1-250 0"/><path d="M300 40v190"/></g></svg>
<a class="ha-i" href="/produto/{cap['id']}/" tabindex="-1" aria-hidden="true">{rec(CAPA[0], CAPA[1], "(max-width:900px) 84vw, 560px", eager=True)}</a>
<div class="ha-c"><div><a href="/produto/{cap['id']}/">{E(cap['name'])}</a><strong>{brl(cap['price'])}</strong></div><button class="b b-e b-p" type="button" data-add="{cap['id']}">Adicionar</button></div></div></div></section>
<section class="mx portas" aria-label="Seções da loja">{_portas(V)}</section>
{_destaque(novos, "Novidades", False, "Ver tudo para casa", "/casa-e-utensilios/")}
{_destaque(nat, "Natal 3DOn", True, "Ver todo o Natal", "/natal/", '<p class="falta" data-falta></p>')}
<section class="mx cat" id="loja"><div class="cab"><h2>Catálogo</h2><p id="quantas" role="status">{len(V)} peças</p></div><div class="fil" role="group" aria-label="Filtrar o catálogo">{filtros}</div>
<div class="grade" data-grade data-limite="8">{_catalogo(V, P, {p["id"] for p in novos} | {CAPA[0]})}</div><div id="nada" hidden></div><p class="mais" id="mais"><button class="b b-e" type="button">Ver as {len(V)} peças</button></p></section>
<section class="sm" id="personalizado"><div class="mx sm-g"><div class="sm-t"><h2>Tem uma ideia? A gente imprime.</h2><p>Mande uma foto, um desenho ou a sua logo. Você recebe o valor e o prazo pelo WhatsApp, sem compromisso.</p>
<div class="sm-f"><figure>{rec("obra-trofeus", "Troféus do Prêmio Mulheres Empreendedoras 2026", "(max-width:900px) 50vw, 300px")}<figcaption>Troféus do Prêmio Mulheres Empreendedoras 2026</figcaption></figure><figure>{rec("obra-bottons", "Bottons com a logo de um cliente", "(max-width:900px) 50vw, 300px")}<figcaption>Bottons com a logo do cliente</figcaption></figure></div>
<p class="sm-l"><a href="/trabalhos/">Ver os trabalhos entregues</a></p></div>
<form class="sm-c" id="customForm" novalidate><p class="fl" id="lw">Para quem é?</p><div class="chips" role="radiogroup" aria-labelledby="lw"><button type="button" role="radio" aria-checked="true" data-who="Para minha empresa">Minha empresa</button><button type="button" role="radio" aria-checked="false" data-who="Para presentear">Presente</button><button type="button" role="radio" aria-checked="false" data-who="Para mim">Para mim</button></div>
<label class="fl" for="cFile">Foto ou referência</label><label class="up" for="cFile"><input id="cFile" type="file" accept="image/*" multiple><span class="up-p" id="cPrev">{ic('foto', 30)}</span><span class="up-t" id="cFileText"><b>Anexar foto</b><small>Até 3 imagens: foto, desenho, print ou logo.</small></span></label>
<label class="fl" for="cMsg">O que você imagina?</label><textarea id="cMsg" rows="3" placeholder="Ex.: 50 chaveiros com a logo da empresa, 5 cm, laranja e preto."></textarea>
<p class="fl" id="ln">Enviar para qual WhatsApp?</p><div class="chips" role="radiogroup" aria-labelledby="ln"><button type="button" role="radio" aria-checked="true" data-num="5533997032346">(33) 99703-2346</button><button type="button" role="radio" aria-checked="false" data-num="5533988128255">(33) 98812-8255</button></div>
<button type="submit" class="b" id="cSend">Enviar para análise</button></form></div></section>
<section class="mx cf-s1" id="como"><h2>Do filamento à sua mão</h2><ol class="cf-g">{como}</ol></section>
<div class="cz">{'<div class="mx">' + confianca() + '</div>'}</div>
{faq_html(faq).replace("<section ", '<section id="ajuda" ', 1)}
</main>{rodape(paginas).replace('<footer class="pe"', '<footer class="pe" id="contato"')}{paineis()}"""
