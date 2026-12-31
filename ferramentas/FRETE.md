# Frete: de onde vieram os valores

A tabela que o cliente vê fica em `site/dados/frete.json`. O site, o carrinho e o pagamento leem dali. O feed do Google também sai dela, com o valor de cada estado: mudou a tabela, o Google recebe sozinho na leitura seguinte (meia-noite).

Consulta de 30/12/2026, caixa de 28 x 20 x 12 cm, até 1 kg, saindo de Teófilo Otoni (39801-009):

| Destino | PAC no balcão dos Correios | Com desconto na SuperFrete | Cliente paga |
|---|---|---|---|
| Teófilo Otoni | entrega própria | entrega própria | grátis |
| MG | R$ 29,80 | não consultado | R$ 19,90 (grátis a partir de R$ 79) |
| SP, RJ | R$ 36,00 | SP: R$ 10,30 Jadlog, R$ 20,09 PAC | R$ 19,90 (grátis a partir de R$ 79) |
| ES | sem resposta do simulador; usamos o valor de SP | não consultado | R$ 19,90 (grátis a partir de R$ 79) |
| PR, SC, GO, BA, MS | R$ 43,40 | não consultado | R$ 29,90 (grátis a partir de R$ 149) |
| DF | não consultado; usamos o valor de GO | não consultado | R$ 29,90 (grátis a partir de R$ 149) |
| RS, MT | R$ 71,00 | não consultado | R$ 49,90 |
| SE, AL, TO | não consultado; usamos o valor de RS e MT | não consultado | R$ 49,90 |
| PE, CE | R$ 97,20 | CE: R$ 71,69 PAC | R$ 69,90 |
| PB, RN, PI, MA, PA | não consultado; usamos o valor de PE e CE | não consultado | R$ 69,90 |
| AM | R$ 115,30 | não consultado | R$ 89,90 |
| AP, AC, RO, RR | não consultado; usamos o valor do AM | não consultado | R$ 89,90 |

Postar no balcão, sem conta de desconto, custa mais do que o cliente paga. Crie a etiqueta na SuperFrete ou no Melhor Envio (conta grátis, sem mensalidade).

## Frete no Google

Desde 30/12/2026 o feed (`site/feed-google.xml`) manda o frete e o prazo de cada um dos 27 estados, com a mesma conta do site para 1 peça. O frete enviado no produto vale mais que o da conta do Merchant Center.

A conta ainda tem a política antiga (R$ 25 para o Brasil todo, grátis a partir de R$ 79, 3 a 5 dias). Ela não aparece enquanto o feed mandar o frete, mas não tire o frete do feed sem antes corrigir a política em Entregas e devoluções.
