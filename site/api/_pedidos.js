// Partes comuns de /api/pedidos (painel da loja) e /api/meus-pedidos (cliente). O "_" no nome impede a Vercel de publicar este arquivo como endereço.
// Pedidos: lidos do Mercado Pago a cada consulta (MP_ACCESS_TOKEN), nada fica copiado aqui.
// Etapa e rastreio: o que a loja marca em /pedidos/ fica no Redis da Upstash, o mesmo do painel /plano/. Guarda só o código do pedido, a etapa e o rastreio.
const crypto = require('crypto');

const CHAVE = 'pedidos3don:etapas';
const ETAPAS = ['producao', 'pronto', 'enviado', 'entregue'];
const REF = /^site-\d+$/;
const num = (v) => String(v || '').replace(/\D/g, '');
const hash = (v) => crypto.createHash('sha256').update(String(v || '')).digest();

// DDD + 8 últimos números: o mesmo WhatsApp bate com ou sem 55, com ou sem o nono dígito.
function fone(v) {
  let d = num(v).replace(/^0+/, '');
  if (d.length > 11 && d.startsWith('55')) d = d.slice(2);
  return d.length === 10 || d.length === 11 ? d.slice(0, 2) + d.slice(-8) : '';
}

function guarda() {
  const url = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  return url && token ? { url: url.replace(/\/$/, ''), token } : null;
}

async function redis(cmd) {
  const c = guarda();
  const r = await fetch(c.url, { method: 'POST', headers: { Authorization: `Bearer ${c.token}`, 'Content-Type': 'application/json' }, body: JSON.stringify(cmd) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(j.error || `redis ${r.status}`);
  return j.result;
}

// Pagamentos do site nos últimos dias. A conta também recebe outras vendas, por isso lê todas as páginas (até 1.000) e fica só com as do site.
async function pagamentos(token, dias) {
  const pagina = async (offset) => {
    const q = `sort=date_created&criteria=desc&range=date_created&begin_date=NOW-${dias}DAYS&end_date=NOW&limit=100&offset=${offset}`;
    const r = await fetch(`https://api.mercadopago.com/v1/payments/search?${q}`, { headers: { Authorization: `Bearer ${token}` } });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw Object.assign(new Error(`mp ${r.status}`), { status: r.status });
    return j;
  };
  const a = await pagina(0); const g = a.paging || {};
  const passo = Math.max(1, +g.limit || 100); const total = Math.min(+g.total || 0, 1000);
  const resto = []; for (let o = passo; o < total; o += passo) resto.push(pagina(o));
  return [a, ...(await Promise.all(resto))].flatMap((j) => j.results || []).filter((p) => REF.test(p.external_reference || ''));
}

// Um pedido pode ter várias tentativas (cartão recusado e depois Pix). Fica a que vale e a lista dos números de todas.
const VALE = { approved: 6, in_mediation: 5, in_process: 5, authorized: 5, pending: 4, refunded: 3, charged_back: 3 };
function junta(ps) {
  const m = new Map();
  for (const p of ps) {
    const a = m.get(p.external_reference); const v = VALE[p.status] || 0;
    if (!a) m.set(p.external_reference, { p, v, ids: [String(p.id)] });
    else { a.ids.push(String(p.id)); if (v > a.v) { a.p = p; a.v = v; } }
  }
  return [...m.values()];
}

async function lerEtapas(refs) {
  if (!guarda() || !refs.length) return {};
  try {
    const r = await redis(['HMGET', CHAVE, ...refs]); const o = {};
    refs.forEach((k, i) => { try { if (r[i]) o[k] = JSON.parse(r[i]); } catch (e) { /* valor estragado: ignora */ } });
    return o;
  } catch (e) { console.log('etapas erro', e.message); return {}; }
}

function itens(p) {
  const m = p.metadata || {}; const its = ((p.additional_info && p.additional_info.items) || []).filter((i) => i.id !== 'frete');
  return m.itens || its.map((i) => `${i.quantity}x ${i.title}`).join('; ') || p.description || '';
}

module.exports = { CHAVE, ETAPAS, REF, num, hash, fone, guarda, redis, pagamentos, junta, lerEtapas, itens };
