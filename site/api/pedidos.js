// Pedidos pagos no site: lê do Mercado Pago e mostra em loja3don.com.br/pedidos/ (mesma senha do painel: PLANO_SENHA).
// Não guarda nada: cada consulta vai direto ao Mercado Pago com o MP_ACCESS_TOKEN.
const crypto = require('crypto');
const h = (v) => crypto.createHash('sha256').update(String(v || '')).digest();

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  if (req.method !== 'GET') return res.status(405).json({ erro: 'metodo' });
  const senha = process.env.PLANO_SENHA; const token = process.env.MP_ACCESS_TOKEN;
  if (!senha) return res.status(503).json({ erro: 'sem_senha' });
  if (!crypto.timingSafeEqual(h(req.headers['x-senha']), h(senha))) {
    await new Promise((r) => setTimeout(r, 700));
    return res.status(401).json({ erro: 'senha' });
  }
  if (!token) return res.status(503).json({ erro: 'desligado' });
  try {
    const q = 'sort=date_created&criteria=desc&range=date_created&begin_date=NOW-90DAYS&end_date=NOW&limit=100';
    const r = await fetch(`https://api.mercadopago.com/v1/payments/search?${q}`, { headers: { Authorization: `Bearer ${token}` } });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) return res.status(502).json({ erro: 'mp', status: r.status });
    const pedidos = (j.results || []).filter((p) => /^site-\d+$/.test(p.external_reference || '')).map((p) => {
      const m = p.metadata || {}; const its = (p.additional_info && p.additional_info.items) || [];
      return {
        id: p.id, status: p.status, tipo: p.payment_type_id, criado: p.date_created, pago: p.date_approved || null,
        total: p.transaction_amount, liquido: p.transaction_details ? p.transaction_details.net_received_amount : null,
        itens: m.itens || its.map((i) => `${i.quantity}x ${i.title}`).join('; ') || p.description || '',
        nome: m.nome || '', whatsapp: m.whatsapp || '', recebimento: m.recebimento || '', cep: m.cep || '',
        uf: m.uf || '', frete: +m.frete || 0, endereco: m.endereco || '', obs: m.obs || '', email: (p.payer && p.payer.email) || '',
      };
    });
    return res.status(200).json({ pedidos });
  } catch (e) {
    console.log('pedidos erro', e.message);
    return res.status(502).json({ erro: 'mp' });
  }
};
