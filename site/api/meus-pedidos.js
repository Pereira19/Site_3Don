// Consulta do cliente em loja3don.com.br/meus-pedidos/: WhatsApp do pedido + CEP da entrega (ou número do pedido).
// Os dois dados precisam bater no mesmo pedido: só com o telefone, qualquer conhecido veria a compra dos outros.
// A resposta não leva nome, telefone, endereço nem e-mail.
const FRETE = require('../loja/frete.js');
const { num, hash, fone, guarda, redis, pagamentos, junta, lerEtapas, itens } = require('./_pedidos.js');

const DIAS = 180; const JANELA = 15 * 60; // tentativas contam por 15 minutos
const LIMITE = { ip: 10, fone: 15 };
const VELHO = 7 * 864e5; // tentativa de pagamento que não deu certo some da lista depois de 7 dias
const memoria = new Map(); // reserva quando não há Redis: vale enquanto esta instância estiver de pé

async function tentativas(tipo, valor, soma) {
  const k = `pedidos3don:tent:${tipo}:${hash(`3don|${valor}`).toString('hex').slice(0, 24)}`;
  if (guarda()) {
    try {
      if (!soma) return +(await redis(['GET', k])) || 0;
      const n = await redis(['INCR', k]); if (n === 1) await redis(['EXPIRE', k, JANELA]);
      return n;
    } catch (e) { console.log('tentativas erro', e.message); }
  }
  const t = Date.now(); let m = memoria.get(k);
  if (!m || m.fim < t) m = { n: 0, fim: t + JANELA * 1000 };
  if (soma) { m.n++; if (memoria.size > 5000) memoria.clear(); memoria.set(k, m); }
  return m.n;
}

let saude = { t: 0, ok: null };

const SITUACAO = { approved: 'pago', pending: 'esperando', in_process: 'analise', authorized: 'analise', in_mediation: 'analise', charged_back: 'analise', refunded: 'devolvido' };
const TIPO = { bank_transfer: 'Pix', credit_card: 'Cartão de crédito', debit_card: 'Cartão de débito', prepaid_card: 'Cartão pré-pago', ticket: 'Boleto', account_money: 'Saldo do Mercado Pago' };
const linkMP = (u) => (/^https:\/\/([a-z0-9-]+\.)*mercado(pago|livre)\.com(\.br)?\//.test(u || '') ? u : '');

function paraCliente({ p }, etapa) {
  const m = p.metadata || {}; const s = SITUACAO[p.status] || 'nao_pago'; const cep = num(m.cep);
  const f = m.recebimento === 'entrega' ? FRETE.calcula(cep, 0, 1) : null;
  const td = (p.point_of_interaction && p.point_of_interaction.transaction_data) || {};
  const quando = Date.parse(p.date_of_expiration || '');
  return {
    numero: String(p.id), criado: p.date_created, pago: p.date_approved || null, situacao: s, forma: TIPO[p.payment_type_id] || '',
    itens: itens(p).split('; ').filter(Boolean), total: p.transaction_amount, frete: +m.frete || 0,
    recebimento: m.recebimento === 'entrega' ? 'entrega' : 'retirada', local: !!(f && f.local), uf: f ? f.uf : '', prazo: f ? f.prazo : null,
    etapa: s === 'pago' && etapa ? etapa.e || '' : '', rastreio: s === 'pago' && etapa ? etapa.r || '' : '',
    pagar: s === 'esperando' && !(quando < Date.now()) ? linkMP(td.ticket_url) || linkMP((p.transaction_details || {}).external_resource_url) : '',
  };
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex, nofollow');
  const token = process.env.MP_ACCESS_TOKEN;
  if (req.method === 'GET') {
    const r = { ativo: !!token, etapas: !!guarda() };
    if (token && /[?&]conferir=/.test(req.url || '')) { // conferência da loja: a busca no Mercado Pago está respondendo? Não conta nem mostra pedidos.
      if (Date.now() - saude.t > 60000) saude = { t: Date.now(), ok: await pagamentos(token, DIAS).then(() => true, (e) => { console.log('conferir erro', e.message); return false; }) };
      r.consulta = saude.ok;
    }
    return res.status(200).json(r);
  }
  if (req.method !== 'POST') { res.setHeader('Allow', 'GET, POST'); return res.status(405).json({ erro: 'metodo' }); }
  if (!token) return res.status(503).json({ erro: 'desligado' });

  let b = req.body;
  try { if (typeof b === 'string') b = JSON.parse(b || '{}'); } catch (e) { return res.status(400).json({ erro: 'formato' }); }
  b = b || {};
  const zap = fone(b.whatsapp); const chave = num(b.chave);
  if (!zap) return res.status(400).json({ erro: 'whatsapp', msg: 'Confira o WhatsApp com DDD.' });
  if (chave.length < 8 || chave.length > 20) return res.status(400).json({ erro: 'chave', msg: 'Digite os 8 números do CEP ou o número do pedido.' });

  const ip = req.headers['x-real-ip'] || String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'sem-ip';
  const [porIp, porFone] = await Promise.all([tentativas('ip', ip), tentativas('fone', zap)]);
  if (porIp >= LIMITE.ip || porFone >= LIMITE.fone) return res.status(429).json({ erro: 'limite', msg: 'Muitas tentativas. Espere 15 minutos ou chame no WhatsApp.' });

  try {
    const achados = junta(await pagamentos(token, DIAS)).filter(({ p, ids }) => {
      const m = p.metadata || {};
      if (fone(m.whatsapp) !== zap) return false;
      return chave.length === 8 ? num(m.cep) === chave : ids.includes(chave) || num(p.external_reference) === chave;
    });
    if (!achados.length) {
      await Promise.all([tentativas('ip', ip, true), tentativas('fone', zap, true), new Promise((r) => setTimeout(r, 500))]);
      return res.status(404).json({ erro: 'nada' });
    }
    const vivos = achados.filter(({ p }) => SITUACAO[p.status] || Date.now() - Date.parse(p.date_created) < VELHO);
    if (!vivos.length) return res.status(404).json({ erro: 'nada' });
    // Pix ou boleto ainda não pago: a busca nem sempre traz o link para pagar, a consulta do pagamento traz.
    await Promise.all(vivos.filter(({ p }) => p.status === 'pending').slice(0, 3).map(async (a) => {
      try { const r = await fetch(`https://api.mercadopago.com/v1/payments/${a.p.id}`, { headers: { Authorization: `Bearer ${token}` } }); if (r.ok) a.p = { ...a.p, ...(await r.json()), metadata: a.p.metadata }; } catch (e) { /* sem o link, a página mostra o texto de ajuda */ }
    }));
    const et = await lerEtapas(vivos.map(({ p }) => p.external_reference));
    const pedidos = vivos.map((a) => paraCliente(a, et[a.p.external_reference])).sort((x, y) => String(y.criado).localeCompare(String(x.criado))).slice(0, 30);
    return res.status(200).json({ pedidos, etapas: !!guarda() });
  } catch (e) {
    console.log('meus-pedidos erro', e.message);
    return res.status(502).json({ erro: 'mp' });
  }
};
