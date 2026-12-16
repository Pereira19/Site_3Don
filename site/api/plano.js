// Painel do plano 3DOn (loja3don.com.br/plano/): guarda as atividades, os investimentos e o faturamento.
// Armazenamento: Redis da Upstash (Vercel > Storage > Upstash for Redis > Connect Project), que cria
// sozinho as variáveis KV_REST_API_URL e KV_REST_API_TOKEN (ou UPSTASH_REDIS_REST_URL/TOKEN).
// Acesso: variável PLANO_SENHA na Vercel; o painel pede essa senha.
const CHAVE = 'plano3don:v1';

function cfg() {
  const url = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  return url && token ? { url: url.replace(/\/$/, ''), token } : null;
}

async function redis(c, cmd) {
  const r = await fetch(c.url, {
    method: 'POST',
    headers: { Authorization: `Bearer ${c.token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmd),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(j.error || `redis ${r.status}`);
  return j.result;
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  const senha = process.env.PLANO_SENHA;
  if (!senha) return res.status(503).json({ erro: 'sem_senha', msg: 'Defina PLANO_SENHA na Vercel.' });
  if ((req.headers['x-senha'] || '') !== senha) return res.status(401).json({ erro: 'senha' });
  const c = cfg();
  if (!c) return res.status(503).json({ erro: 'sem_armazenamento', msg: 'Conecte o Upstash Redis ao projeto na Vercel.' });
  try {
    if (req.method === 'GET') {
      const v = await redis(c, ['GET', CHAVE]);
      return res.status(200).json(v ? JSON.parse(v) : {});
    }
    if (req.method === 'POST') {
      let body = req.body;
      if (typeof body === 'string') body = JSON.parse(body || '{}');
      if (!body || !Array.isArray(body.tarefas)) return res.status(400).json({ erro: 'formato' });
      const txt = JSON.stringify(body);
      if (txt.length > 400000) return res.status(413).json({ erro: 'grande' });
      await redis(c, ['SET', CHAVE, txt]);
      // copia diaria de seguranca (guarda 30 dias)
      const dia = new Date().toISOString().slice(0, 10);
      await redis(c, ['SET', `${CHAVE}:backup:${dia}`, txt, 'EX', 60 * 60 * 24 * 30]);
      return res.status(200).json({ ok: true, atualizado: body.atualizado });
    }
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).end();
  } catch (e) {
    console.log('plano erro', e.message);
    return res.status(500).json({ erro: 'servidor' });
  }
};
