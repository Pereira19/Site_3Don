# Ferramentas das artes do Instagram 3DOn

Modelo de arte aprovado em 06/12/2026: fundo escuro quente com brilho laranja, título com palavra em script,
selos no topo direito, 3 recortes de detalhe com borda laranja, benefícios embaixo e frase de efeito.

- `arte.js` + `artes.json` (30/12/2026): refaz o modelo aprovado a partir de um texto simples, com as fotos do site. Uso: `node instagram/ferramentas/arte.js instagram/ferramentas/artes.json`.
- `premium.py` (não está no repositório): modelo da arte 1080x1350 (função `premium(...)`), recorte de produto em fundo branco (`cutout`), tratamento de foto (`enhance`).
- `build_premium.py`: exemplos de uso (luminárias, troféus, bottons, suporte de lata, placas etc.).
- `film2.py` + `compose2.py` + `vid_cards.py`: reel "tour do site" (Playwright com relógio virtual, site dentro de um celular, abertura e final no mesmo estilo).
- `fonts/`: Montserrat e Kaushan Script (licença OFL).

Os scripts usam caminhos da sessão em que foram criados (variável `SP`); ajuste para a pasta onde estiverem.
Fluxo da semana: fotos e pedidos chegam no chat → artes + legendas → aprovação → mídia em `instagram/midia/` e post em `instagram/fila.json` (status "agendado") → o robô publica às 12h e 19h.

Padrão de legenda (a partir de 09/12/2026): toda publicação termina com a chamada
`👇 Comente "EU QUERO" aqui embaixo que a gente te chama no direct!` antes das hashtags.
