"""Tema Bichos: letreiro gigante no amarelo e escolha pelo que cada bicho mexe."""
from .comum import *

MEXE = {"polvo-articulado": ("Polvo", "Os tentáculos", "#FF9B7D"), "carpa-koi-articulada": ("Carpa koi", "O corpo todo, como se nadasse", "#8ED3F2"), "coruja-articulada": ("Coruja", "As asas abrem e fecham", "#C9E48B"),
        "salsicha-articulado": ("Salsicha", "O corpo, de um lado para o outro", "#FFB9CB"), "tartaruga-articulada": ("Tartaruga", "A cabeça e as patas", "#FFE28A"), "golden-retriever-articulado": ("Golden retriever", "As patas e o corpo", "#A9DCC8"),
        "braquiossauro-articulado": ("Braquiossauro", "Do pescoço à cauda", "#CDBBF5"), "patinho-flexivel": ("Patinho", "Dobra na mão", "#8ED3F2"), "cobra-flexivel-colorida": ("Cobra", "O corpo inteiro, que se enrola", "#FFE28A"),
        "axolote-articulado": ("Axolote", "O corpo inteiro", "#FFB9CB"), "tubarao-articulado": ("Tubarão", "O corpo e a cauda", "#8ED3F2"), "t-rex-articulado": ("T-Rex", "A boca e a cauda", "#C9E48B"), "dragaozinho-dorminhoco": ("Dragãozinho", "O corpo inteiro", "#A9DCC8"),
        "estrela-do-mar-flexivel": ("Estrela-do-mar", "As pontas", "#CDBBF5"), "fidget-estrela": ("Estrela", "Gira e mexe com os dedos", "#FFB9CB"), "spinner-trevo-da-sorte": ("Trevo", "Gira na ponta dos dedos", "#CDBBF5")}
PASTEL = ["#FF9B7D", "#8ED3F2", "#C9E48B", "#FFB9CB", "#FFE28A", "#A9DCC8", "#CDBBF5"]
FILTROS = [("", "Todos"), ("agua", "Da água"), ("terra", "Da terra"), ("ar", "Do ar"), ("sensoriais", "Sensoriais")]
TRIO = ["carpa-koi-articulada", "salsicha-articulado", "coruja-articulada"]


def _cartao(p, i):
    nome, mexe, cor = MEXE.get(p["id"], (p["name"], "Corpo articulado", PASTEL[i % 7]))
    tem = os.path.exists(os.path.join(SITE, "loja", "img", p["id"] + "-g.webp"))
    im = rec(p["id"], "", "(max-width:700px) 44vw, 290px") if tem else foto(p, 480, alt="", loading="lazy", decoding="async", **{"class": "mul"})
    return (f'<article class="pc bi" data-id="{p["id"]}" data-g="{p["cat"]} {p.get("grupo", "")}" data-p="{p["price"]:.2f}"><a class="bi-f" style="background:{cor}" href="/produto/{p["id"]}/" tabindex="-1" aria-hidden="true">{im}</a>'
            f'<h3><a href="/produto/{p["id"]}/">{nome}</a></h3><p class="bi-m">{ic("mexe", 24, 2.2)}<span>{mexe}</span></p><p class="pc-p">{brl(p["price"])}</p><button class="b b-p" type="button" data-add="{p["id"]}" aria-label="Adicionar {E(p["name"])} ao carrinho">Adicionar</button></article>')


def miolo(ps, pg, paginas):
    ordem = list(MEXE); ps = sorted(ps, key=lambda p: ordem.index(p["id"]) if p["id"] in ordem else 99)
    I = {p["id"]: p for p in ps}; menor = brl(min(p["price"] for p in ps))
    nav = [("Todos", "#tudo", 'data-filtro=""')] + [(n, "#tudo", f'data-filtro="{f}"') for f, n in FILTROS[1:]] + [("Lembrancinhas", "/lembrancinhas-personalizadas/", ""), ("Loja toda", "/", "")]
    chips = "".join(f'<button type="button" data-filtro="{f}" aria-pressed="{"false" if f else "true"}">{n}</button>' for f, n in FILTROS)
    trio = [I[i] for i in TRIO if i in I]; nomes = [MEXE[p["id"]][0].lower() for p in trio]
    bloco = "" if len(trio) < 3 else f"""<section class="tr"><div class="mx"><div><h2>Água, terra e ar num pedido só</h2><p>{nomes[0].capitalize()}, {nomes[1]} e {nomes[2]} juntos por {brl(sum(p["price"] for p in trio))}. Um para a mesa, um para a estante e um para dar de presente.</p>
<button class="b" type="button" data-add="{",".join(TRIO)}" data-ja>Levar os três</button></div><div class="tr-f">{"".join(rec(p["id"], p["name"], "(max-width:900px) 32vw, 270px") for p in trio)}</div></div></section>"""
    faq = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in pg["faq"])
    return f"""{topo('bichos', nav, duas=False, logo_t='preto', dica="Qual bicho?", aviso=False, cart_txt=False)}
<main id="conteudo">
<section class="bh"><div class="mx"><h1>Bichos<br>que mexem</h1><div class="bh-p">{rec("polvo-articulado", "Polvo articulado roxo e dourado", "(max-width:760px) 86vw, 540px", eager=True)}</div>
<div class="bh-t"><p>Articulados e sensoriais em 3D, impressos numa peça só, sem cola e sem montagem. A partir de {menor}.</p><a class="b" href="#tudo">Escolher meu bicho {ic('seta', 20)}</a><p class="se"><b>14+</b>colecionável</p></div></div></section>
<section class="mx bs" id="tudo"><h2>Escolha pelo que mexe</h2><div class="fil" role="group" aria-label="Filtrar os bichos">{chips}</div><p class="vh" id="quantas" role="status"></p>
<div class="grade" data-grade>{"".join(_cartao(p, i) for i, p in enumerate(ps))}</div><div id="nada" hidden></div></section>
{bloco}
<section class="mx tres"><div style="background:#CDBBF5"><h3>A cor é sua</h3><p>Escreva a cor no carrinho ou no WhatsApp. A gente confirma as opções disponíveis.</p></div><div style="background:#C9E48B"><h3>Vai para festa?</h3><p>Fazemos em quantidade para lembrancinha. <a href="{wa('Olá, 3DOn! Quero bichos articulados em quantidade para lembrancinha.')}" target="_blank" rel="noopener">Peça o valor no WhatsApp</a>.</p></div><div style="background:#8ED3F2"><h3>Sai em 3 dias úteis</h3><p>Esse é o prazo máximo de produção. Vai com nota fiscal, para todo o Brasil.</p></div></section>
<section class="mx faq"><h2>Dúvidas de quem leva um</h2><div>{faq}</div></section>
</main>{rodape(paginas)}{paineis('bichos', nav[:5])}"""
