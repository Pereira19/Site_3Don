# Frete: de onde vieram os valores

A tabela que o cliente vê fica em `site/dados/frete.json`. O site, o carrinho e o pagamento leem dali. Se mudar a tabela, mude também no Merchant Center (Entregas e devoluções), porque o Google compara o frete anunciado com o do site.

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

## Pendente no Merchant Center (30/12/2026)

A conta anuncia no Google R$ 25 para o Brasil todo e frete grátis a partir de R$ 79 em qualquer estado, com entrega em 3 a 5 dias. Isso não bate com o site e, no Nordeste e no Norte, daria prejuízo. Enquanto não troca, o feed manda `google_provisorio` (R$ 29,90), que vale mais que o valor da conta.

O que pôr em Entregas e devoluções: custo por destino (estados), com os valores da tabela acima, sem frete grátis geral, separação de 1 a 3 dias e transporte de 5 a 12 dias. Depois, troque `google_provisorio` para `null` em `site/dados/frete.json`.
