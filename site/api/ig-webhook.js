// Webhook do Instagram (@3don_impressoes): quem comentar "EU QUERO" recebe uma mensagem no direct
// (resposta privada ao comentário) e uma resposta pública curta no próprio comentário.
// Variáveis de ambiente na Vercel: IG_TOKEN, IG_USER_ID, IG_VERIFY_TOKEN e (recomendado) META_APP_SECRET.
const crypto = require('crypto');
const API = 'https://graph.facebook.com/v21.0';
const GATILHO = /\beu\s*quero\b/i;

const DM = (nome) =>
  `Oi${nome ? ', @' + nome : ''}! 😍 Que bom que você gostou!\n\n` +
  `Aqui é da 3DOn Impressões. Me conta qual peça você quer, a cor e a quantidade que eu já te passo o valor e o prazo.\n\n` +
  `🚚 Frete grátis em Teófilo Otoni\n🛒 Loja: loja3don.com.br\n💬 WhatsApp: (33) 99703-2346`;
const RESPOSTAS = ['Te chamei no direct! 💛', 'Já te mandei mensagem no direct! ✨', 'Olha o direct! 😍'];

function rawBody(req) {
  return new Promise((ok, err) => {
    const parts = []; req.on('data', (c) => parts.push(c)); req.on('end', () => ok(Buffer.concat(parts))); req.on('error', err);
  });
}

async function graph(path, body) {
  const r = await fetch(`${API}/${path}`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...body, access_token: process.env.IG_TOKEN }),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) console.log('erro', path, JSON.stringify(j).slice(0, 400));
  return j;
}

module.exports = async (req, res) => {
  if (req.method === 'GET') {
    const q = req.query || {};
    if (q['hub.mode'] === 'subscribe' && q['hub.verify_token'] === process.env.IG_VERIFY_TOKEN) return res.status(200).send(q['hub.challenge']);
    return res.status(403).send('forbidden');
  }
  if (req.method !== 'POST') return res.status(405).end();
  const buf = await rawBody(req);
  const secret = process.env.META_APP_SECRET;
  if (secret) {
    const sig = req.headers['x-hub-signature-256'] || '';
    const esperado = 'sha256=' + crypto.createHmac('sha256', secret).update(buf).digest('hex');
    if (sig.length !== esperado.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(esperado))) return res.status(401).end();
  }
  let data = {};
  try { data = JSON.parse(buf.toString('utf8')); } catch (e) { return res.status(400).end(); }
  const meuId = process.env.IG_USER_ID;
  const tarefas = [];
  for (const entry of data.entry || []) {
    for (const ch of entry.changes || []) {
      if (ch.field !== 'comments' || !ch.value) continue;
      const v = ch.value; const texto = v.text || ''; const autor = v.from || {};
      if (!GATILHO.test(texto) || (meuId && autor.id === meuId)) continue;
      console.log('EU QUERO de', autor.username, 'no post', v.media && v.media.id);
      tarefas.push(graph(`${meuId}/messages`, { recipient: { comment_id: v.id }, message: { text: DM(autor.username) } }));
      tarefas.push(graph(`${v.id}/replies`, { message: RESPOSTAS[Math.floor(Math.random() * RESPOSTAS.length)] }));
    }
  }
  await Promise.all(tarefas);
  return res.status(200).send('ok');
};

module.exports.config = { api: { bodyParser: false } };
