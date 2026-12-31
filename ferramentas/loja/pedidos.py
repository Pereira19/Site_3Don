"""Página Meus pedidos: o cliente vê o pagamento, a produção e a entrega. A consulta roda em site/loja/meus-pedidos.js e site/api/meus-pedidos.js."""
from .comum import *

AJUDA = [("Vai retirar em Teófilo Otoni?", "Use o número do pedido no lugar do CEP."),
         ("Onde está o número do pedido?", "Na tela que abre depois do pagamento e na mensagem que o site monta para o WhatsApp."),
         ("Comprou pelo WhatsApp ou pelo Mercado Livre?", "Esses pedidos não aparecem aqui. Acompanhe pela conversa ou pelo aplicativo do Mercado Livre.")]


def corpo():
    ajuda = "".join(f"<div><dt>{E(q)}</dt><dd>{E(a)}</dd></div>" for q, a in AJUDA)
    return f"""<h1>Meus pedidos</h1><p class="lead">Veja o pagamento, a produção e a entrega do que você comprou no site.</p>
<div class="mp"><form class="orc" id="mpForm" novalidate>
<label>WhatsApp usado no pedido<input id="mpZap" type="tel" inputmode="tel" autocomplete="tel-national" maxlength="19" placeholder="(33) 99999-9999"></label>
<label>CEP da entrega ou número do pedido<input id="mpChave" inputmode="numeric" autocomplete="postal-code" maxlength="20"></label>
<p class="mp-p">Pedimos os dois para só você ver a sua compra.</p>
<p class="mp-e" id="mpErro" role="alert" hidden></p>
<button class="b" type="submit">Ver meus pedidos</button></form>
<div><div class="mp-l" id="mpLista" tabindex="-1" role="region" aria-label="Pedidos encontrados" hidden></div>
<dl class="mp-a" id="mpAjuda">{ajuda}<div><dt>Precisa de ajuda?</dt><dd><a href="{wa('Olá, 3DOn! Quero saber do meu pedido.')}" target="_blank" rel="noopener">Fale com a gente no WhatsApp</a></dd></div></dl></div></div>"""


def cabeca():
    return f'<script src="/loja/meus-pedidos.js?v={versao("loja/meus-pedidos.js")}" defer></script>'
