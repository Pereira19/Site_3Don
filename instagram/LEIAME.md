# Postagem automática do Instagram @3don_impressoes

- `fila.json`: posts agendados. Cada post: `id`, `quando` (horário de Brasília, ex.: `2026-12-08T12:00:00-03:00`), `midias` (arquivos em `midia/`), `legenda`, `status` (`agendado` → `publicado` ou `erro`).
- `midia/`: fotos (JPG) e vídeos (MP4 vertical) dos posts.
- O robô (`.github/workflows/instagram.yml`) roda às 11h50 e 18h50, publica o que estiver com horário até 20 minutos depois e grava o status de volta aqui.
- Segredo necessário no GitHub: `IG_TOKEN` (Settings → Secrets and variables → Actions).
- GitHub Pages ligado (Settings → Pages → branch main, pasta raiz): é por ele que os vídeos ficam com link público.
- Para publicar na hora um post já vencido: aba Actions → "Instagram 3DOn" → Run workflow.
