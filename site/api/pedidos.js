// Painel da loja: pedidos pagos no site, em loja3don.com.br/pedidos/ (mesma senha do painel /plano/: PLANO_SENHA).
// GET lista os pedidos do Mercado Pago. POST grava a etapa e o rastreio, que o cliente vê em /meus-pedidos/.
const crypto = require('crypto');
const { CHAVE, ETAPAS, REF, hash, guarda, redis, pagamentos, lerEtapas, itens } = require('./_pedidos.js');

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  if (req.method !== 'GET' && req.method !== 'POST') return res.status(405).json({ erro: 'metodo' });
  const senha = process.env.PLANO_SENHA; const token = process.env.MP_ACCESS_TOKEN;
  if (!senha) return res.status(503).json({ erro: 'sem_senha' });
  if (!crypto.timingSafeEqual(hash(req.headers['x-senha']), hash(senha))) {
    await new Promise((r) => setTimeout(r, 700));
    return res.status(401).json({ erro: 'senha' });
  }

  if (req.method === 'POST') {
    let b = req.body;
    try { if (typeof b === 'string') b = JSON.parse(b || '{}'); } catch (e) { return res.status(400).json({ erro: 'formato' }); }
    b = b || {};
    if (!guarda()) return res.status(503).json({ erro: 'sem_armazenamento' });
    if (!REF.test(b.ref || '') || (b.etapa && !ETAPAS.includes(b.etapa))) return res.status(400).json({ erro: 'formato' });
    const rastreio = String(b.rastreio || '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 40);
    try {
      if (!b.etapa) await redis(['HDEL', CHAVE, b.ref]);
      else await redis(['HSET', CHAVE, b.ref, JSON.stringify({ e: b.etapa, r: rastreio, t: Date.now() })]);
      return res.status(200).json({ ok: true, etapa: b.etapa || '', rastreio: b.etapa ? rastreio : '' });
    } catch (e) { console.log('etapa erro', e.message); return res.status(502).json({ erro: 'armazenamento' }); }
  }

  if (!token) return res.status(503).json({ erro: 'desligado' });
  try {
    const ps = await pagamentos(token, 90);
    const et = await lerEtapas([...new Set(ps.filter((p) => p.status === 'approved').map((p) => p.external_reference))]);
    const pedidos = ps.map((p) => {
      const m = p.metadata || {}; const e = (p.status === 'approved' && et[p.external_reference]) || {};
      return {
        id: p.id, ref: p.external_reference, status: p.status, tipo: p.payment_type_id, criado: p.date_created, pago: p.date_approved || null,
        total: p.transaction_amount, liquido: p.transaction_details ? p.transaction_details.net_received_amount : null,
        itens: itens(p), nome: m.nome || '', whatsapp: m.whatsapp || '', recebimento: m.recebimento || '', cep: m.cep || '',
        uf: m.uf || '', frete: +m.frete || 0, endereco: m.endereco || '', obs: m.obs || '', email: (p.payer && p.payer.email) || '',
        etapa: e.e || '', rastreio: e.r || '',
      };
    });
    return res.status(200).json({ pedidos, etapas: !!guarda() });
  } catch (e) {
    console.log('pedidos erro', e.message);
    return res.status(502).json({ erro: 'mp', status: e.status });
  }
};
