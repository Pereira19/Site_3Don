// Pagamento no site (Mercado Pago Checkout Pro): Pix, cartão e boleto.
// Ligar: Vercel > projeto > Settings > Environment Variables > MP_ACCESS_TOKEN
//   (Mercado Pago > Seu negócio > Configurações > Credenciais de produção > Access Token, começa com APP_USR-).
// Sem a variável, o site continua só com "Finalizar pelo WhatsApp".
// Ligado em 29/12/2026 (variável criada na Vercel, ambiente Production). Variável nova só vale a partir da publicação seguinte.
// Preços: lidos de site/dados/precos.json (gerado pelo ferramentas/gerar_site.py), nunca do navegador.
const PRECOS = require('../dados/precos.json');
// Frete: mesma conta do carrinho (site/loja/frete.js), refeita aqui com o CEP e os preços do servidor.
const FRETE = require('../loja/frete.js');

const SITE = 'https://loja3don.com.br';

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  const token = process.env.MP_ACCESS_TOKEN;
  if (req.method === 'GET') return res.status(200).json({ ativo: !!token });
  if (req.method !== 'POST') return res.status(405).json({ erro: 'metodo' });
  if (!token) return res.status(503).json({ erro: 'desligado' });

  let b = req.body;
  try { if (typeof b === 'string') b = JSON.parse(b || '{}'); } catch (e) { return res.status(400).json({ erro: 'formato' }); }
  b = b || {};
  const itens = [];
  for (const [id, q] of Object.entries(b.itens || {})) {
    const p = PRECOS.produtos[id];
    const qtd = Math.min(50, Math.max(0, Math.floor(+q || 0)));
    if (!qtd) continue;
    if (!p) return res.status(400).json({ erro: 'item', msg: 'Um item do carrinho precisa ser combinado pelo WhatsApp.' });
    itens.push({ id, title: p.nome + (id === 'chaveiro-nome' && b.obs ? ` (${String(b.obs).slice(0, 120)})` : ''), quantity: qtd,
      unit_price: p.preco, currency_id: 'BRL', picture_url: p.img ? `${SITE}/img/${p.img}` : undefined });
  }
  if (!itens.length) return res.status(400).json({ erro: 'carrinho_vazio' });

  const recv = b.recebimento === 'entrega' ? 'entrega' : 'retirada';
  const cep = String(b.cep || '').replace(/\D/g, '');
  const pecas = itens.reduce((s, i) => s + i.quantity, 0);
  const compra = Math.round(itens.reduce((s, i) => s + i.unit_price * i.quantity, 0) * 100) / 100;
  const frete = recv === 'entrega' ? FRETE.calcula(cep, compra, pecas) : null;
  if (recv === 'entrega' && !frete) return res.status(400).json({ erro: 'cep', msg: 'Confira o CEP da entrega.' });
  const valorFrete = frete ? frete.preco : 0;
  const lista = itens.map((i) => `${i.quantity}x ${i.title}`).join('; ').slice(0, 900);
  if (valorFrete > 0) itens.push({ id: 'frete', title: `Frete para ${frete.uf}, CEP ${cep.slice(0, 5)}-${cep.slice(5)}`, quantity: 1, unit_price: valorFrete, currency_id: 'BRL' });

  // Contato e endereço: sem isso o dinheiro chega e a loja não sabe para quem entregar (aparecem em /pedidos/).
  const limpa = (v, n) => String(v || '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
  const nome = limpa(b.nome, 60); const zap = String(b.whatsapp || '').replace(/\D/g, '').slice(0, 13);
  const endereco = recv === 'entrega' ? limpa(b.endereco, 140) : ''; const obs = limpa(b.obs, 200);
  if (nome.length < 3 || zap.length < 10) return res.status(400).json({ erro: 'dados', msg: 'Escreva o nome e o WhatsApp com DDD.' });
  if (recv === 'entrega' && endereco.length < 8) return res.status(400).json({ erro: 'endereco', msg: 'Escreva a rua, o número e o bairro.' });
  const [primeiro, ...resto] = nome.split(' ');

  const pref = {
    items: itens,
    payer: { name: primeiro, surname: resto.join(' ') || undefined, phone: { area_code: zap.slice(-11).slice(0, 2), number: zap.slice(-11).slice(2) } },
    back_urls: { success: `${SITE}/?pagamento=ok#loja`, pending: `${SITE}/?pagamento=pendente#loja`, failure: `${SITE}/?pagamento=erro#loja` },
    auto_return: 'approved',
    statement_descriptor: '3DON IMPRESSOES',
    external_reference: `site-${Date.now()}`,
    metadata: { recebimento: recv, cep, uf: frete ? frete.uf : '', frete: valorFrete, nome, whatsapp: zap, endereco, obs, itens: lista },
    payment_methods: { installments: 6 },
  };

  const criar = (p) => fetch('https://api.mercadopago.com/checkout/preferences', {
    method: 'POST', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' }, body: JSON.stringify(p) });
  try {
    const r = await criar(pref);
    const j = await r.json().catch(() => ({}));
    if (!r.ok) return res.status(502).json({ erro: 'mp', msg: j.message || `mp ${r.status}` });
    return res.status(200).json({ url: j.init_point, frete: valorFrete, total: Math.round((compra + valorFrete) * 100) / 100 });
  } catch (e) {
    return res.status(502).json({ erro: 'mp', msg: String(e.message || e) });
  }
};
