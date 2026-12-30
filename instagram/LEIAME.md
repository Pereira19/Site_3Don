# Postagem automática do Instagram @3don_impressoes

- `fila.json`: posts agendados. Cada post: `id`, `quando` (horário de Brasília, ex.: `2026-12-08T12:00:00-03:00`), `midias` (arquivos em `midia/`), `legenda`, `status` (`agendado` → `publicado` ou `erro`).
- `midia/`: fotos (JPG) e vídeos (MP4 vertical) dos posts.
- O robô (`.github/workflows/instagram.yml`) passa com certeza às 12h05 e às 19h05. As outras passadas do GitHub atrasam ou pulam: em 28/12/2026 não houve nenhuma entre 12h05 e 19h05, e o post das 15h ficou "atrasado". Por isso, agende sempre às 12h ou às 19h.
- Antes de agendar, confira se o preço da arte é o mesmo do site (`site/dados/catalogo.json`).
- Segredo necessário no GitHub: `IG_TOKEN` (Settings → Secrets and variables → Actions).
- GitHub Pages ligado (Settings → Pages → branch main, pasta raiz): é por ele que os vídeos ficam com link público.
- Para publicar na hora um post já vencido: aba Actions → "Instagram 3DOn" → Run workflow.
