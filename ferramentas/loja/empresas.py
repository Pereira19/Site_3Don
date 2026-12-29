"""Tema Empresas: pódio, orçamento na primeira tela, preço por quantidade e prova de trabalho entregue."""
from .comum import *

PECAS = ["Troféus ou placas", "Bottons", "Chaveiros", "Suporte de celular", "Porta-copos", "Display de balcão", "Outra ideia"]
PASSOS = [("Você manda a logo", "Foto, desenho ou arquivo, pelo site ou pelo WhatsApp."), ("Recebe o projeto", "Com valor, prazo e a prévia em 3D da peça."),
          ("Aprova ou pede ajuste", "Nada é impresso antes do seu ok."), ("A gente produz", "Em até 5 dias úteis depois da aprovação, com nota fiscal.")]


def _datas(hoje=None):
    """Próximas datas do calendário corporativo; quando uma passa, entra a do ano seguinte."""
    hoje = hoje or dt.date.today(); xs = []
    for ano in (hoje.year, hoje.year + 1):
        d = dt.date(ano, 5, 1); maes = [d + dt.timedelta(i) for i in range(14) if (d + dt.timedelta(i)).weekday() == 6][1]
        d = dt.date(ano, 8, 1); pais = [d + dt.timedelta(i) for i in range(14) if (d + dt.timedelta(i)).weekday() == 6][1]
        xs += [(dt.date(ano, 3, 8), "Dia da Mulher"), (dt.date(ano, 5, 1), "Dia do Trabalhador"), (maes, "Dia das Mães"), (pais, "Dia dos Pais"), (dt.date(ano, 10, 15), "Dia do Professor"), (dt.date(ano, 12, 25), "Fim de ano")]
    prox = [x for x in xs if (x[0] - hoje).days > 12][:4]
    mes = "jan fev mar abr mai jun jul ago set out nov dez".split()
    anos = sorted({d.year for d, _ in prox})
    return (f"Datas de {anos[0]}" if len(anos) == 1 else "Próximas datas"), [(f"{'1º' if d.day == 1 else d.day} {mes[d.month - 1]}", n) for d, n in prox]


def miolo(pg, T, paginas):
    brindes = json.load(open(os.path.join(SITE, "dados", "brindes.json"), encoding="utf-8"))["brindes"]
    nav = [("Troféus e placas", "/trofeus-personalizados-teofilo-otoni/", ""), ("Brindes e preços", "#precos", ""), ("Trabalhos entregues", "/trabalhos/", ""), ("Como funciona", "#como", ""), ("Loja toda", "/", "")]
    degrau = lambda c, im, alt, rot, n: f'<div class="dg {c}">{rec(im, alt, "(max-width:760px) 30vw, 230px", eager=c == "d1")}<div><b aria-hidden="true">{n}</b><span>{rot}</span></div></div>'
    ops = "".join(f"<option>{o}</option>" for o in PECAS)
    linhas = "".join(f'<tr><th scope="row"><span><img src="/loja/img/{b["img"]}.webp" alt="" width="320" height="320" loading="lazy" decoding="async"><span>{E(b["nome"])}<small>{E(b["texto"])}</small></span></span></th>'
                     + "".join(f'<td data-t="{t}">{brl(v)}</td>' for t, v in zip(("1 a 49", "50 a 99", "100 ou mais"), b["precos"])) + "</tr>" for b in brindes)
    tit, datas = _datas()
    wpp = wa(pg["whatsapp"])
    zap = f'<a class="b b-e t-wa" href="{wpp}" target="_blank" rel="noopener" aria-label="WhatsApp (33) 99703-2346">{ic("wa")}<span>(33) 99703-2346</span></a>'
    return f"""{topo('empresas', nav, duas=False, logo_t='preto', aviso=False, cart_txt=False, extra=zap)}
<main id="conteudo">
<section class="eh"><div class="mx eh-g"><div class="eh-t"><h1>Troféu com a cara do seu evento</h1><p>Brindes personalizados para empresas e troféus com a sua logo e o nome de cada homenageado. Você aprova o projeto em 3D antes da impressão.</p><a class="b b-e so-c" href="#orcamento">Pedir orçamento {ic('seta', 20)}</a></div>
<div class="pod">{degrau("d2", "busto-mascote", "Busto dourado de um urso de terno", "Mascote da empresa", 2)}{degrau("d1", "trofeu-moto", "Troféu vermelho e preto com uma moto", "Evento e campeonato", 1)}{degrau("d3", "brinde-celular", "Suporte de celular com espaço para a logo", "Brinde com a sua logo", 3)}</div></div></section>
<section class="oq" id="orcamento" aria-label="Pedir orçamento"><div class="mx"><form data-orcamento="Olá, 3DOn! Quero um orçamento para empresa."><label class="q1">O que você precisa<select name="Peça">{ops}</select></label><label class="q2">Quantas peças<input name="Quantidade" inputmode="numeric" placeholder="Ex.: 50"></label><label class="q3">Para quando<input name="Para quando" placeholder="Ex.: 5 de março"></label><label class="q4">Empresa ou evento<input name="Empresa ou evento" autocomplete="organization" placeholder="Nome"></label><button class="b" type="submit">Pedir orçamento {ic('seta', 22)}</button></form><p>Abre o WhatsApp com a mensagem pronta. Sem compromisso.</p></div></section>
<section class="mx js"><h2>Já saiu da nossa impressora</h2><div class="js-g"><figure>{rec("obra-trofeus", "Troféus do Prêmio Mulheres Empreendedoras 2026 sobre mesa de madeira", "(max-width:900px) 92vw, 720px")}<figcaption><strong>Prêmio Mulheres Empreendedoras 2026</strong>Troféus com base, um para cada homenageada. Entregues em dezembro de 2026.</figcaption></figure>
<div><figure>{rec("obra-bottons", "Dezenas de bottons laranja e branco com a logo de um cliente", "(max-width:900px) 92vw, 500px")}<figcaption><strong>Bottons com a logo do cliente</strong>Para equipe, loja e evento.</figcaption></figure><a class="js-c" href="#orcamento"><span>O próximo pode ser o seu</span><b>Mandar a minha logo {ic('seta', 22)}</b></a></div></div></section>
<section class="pq" id="precos"><div class="mx"><div class="pq-t"><h2>Preço por quantidade</h2><p>Valor de cada peça, já com a sua logo. Troféus, bottons e peças sob medida saem por orçamento.</p></div>
<table><thead><tr><th scope="col">Brinde</th><th scope="col">1 a 49</th><th scope="col">50 a 99</th><th scope="col">100 ou mais</th></tr></thead><tbody>{linhas}</tbody></table><p class="pq-l"><a href="/catalogo-3don.pdf">Baixar o catálogo em PDF</a></p></div></section>
<section class="pa" id="como"><div class="mx"><h2>Você vê antes de a gente imprimir</h2><ol>{"".join(f"<li><b aria-hidden=true>{i}</b><div><h3>{t}</h3><p>{d}</p></div></li>" for i, (t, d) in enumerate(PASSOS, 1))}</ol></div></section>
<section class="mx dt"><div><h2>{tit} para planejar</h2><p>Quem pede antes escolhe com calma e recebe a tempo. Diga a data e a gente confirma o prazo.</p></div><ul>{"".join(f"<li><strong>{d}</strong>{n}</li>" for d, n in datas)}</ul></section>
{faq_html(pg['faq'])}
</main>{rodape(paginas)}{paineis('empresas', nav[:4])}"""
