/* 3DOn · página Meus pedidos: consulta por WhatsApp + CEP da entrega (ou número do pedido).
   Nada fica guardado no aparelho. Depois do pagamento, /loja/loja.js deixa os dois dados só nesta aba para abrir direto. */
(() => {
const F = document.querySelector('#mpForm'); if (!F) return;
const $ = s => document.querySelector(s), Z = $('#mpZap'), K = $('#mpChave'), E = $('#mpErro'), L = $('#mpLista'), B = F.querySelector('button');
const num = v => String(v || '').replace(/\D/g, ''), brl = v => (+v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const zap = m => `https://wa.me/5533997032346?text=${encodeURIComponent(m)}`;
const link = (t, h, c) => { const a = el('a', c, t); a.href = h; a.target = '_blank'; a.rel = 'noopener'; return a; };
const conta = r => { try { window.gtag && gtag('event', 'consulta_pedido', { resultado: r }); } catch (e) {} };
const dia = d => { const x = new Date(d); return isNaN(x) ? '' : x.toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }).replace(',', ' às'); };

/* ---------- o que o cliente lê em cada situação ---------- */
const PASSOS = p => ['Pagamento', 'Produção', p.recebimento === 'retirada' ? 'Pronto para retirar' : p.local ? 'Saiu para entrega' : 'Enviado', p.recebimento === 'retirada' ? 'Retirado' : 'Entregue'];
const NIVEL = { producao: 1, pronto: 2, enviado: 2, entregue: 3 };
const prazo = p => p.recebimento === 'retirada' ? 'Fica pronto em até 3 dias úteis depois do pagamento.' : p.local ? 'Entrega em Teófilo Otoni em até 3 dias úteis depois do pagamento.'
  : p.prazo ? `Chega em ${p.uf} em ${p.prazo[0]} a ${p.prazo[1]} dias úteis depois do pagamento.` : '';
function frase(p, etapas) {
  if (p.situacao === 'esperando') return ['Esperando o pagamento', p.pagar ? 'A produção começa depois do pagamento.' : 'Se o Pix ou o boleto já venceu, faça o pedido de novo ou chame no WhatsApp.'];
  if (p.situacao === 'analise') return ['Pagamento em análise', 'O Mercado Pago está conferindo o pagamento. A produção começa depois da aprovação.'];
  if (p.situacao === 'devolvido') return ['Pagamento devolvido', 'O valor volta pelo mesmo meio de pagamento.'];
  if (p.situacao === 'nao_pago') return ['O pagamento não foi concluído', 'Para comprar, faça o pedido de novo ou chame no WhatsApp.'];
  if (p.etapa === 'producao') return ['Seu pedido está em produção', prazo(p)];
  if (p.etapa === 'pronto') return ['Seu pedido está pronto', 'Combine a retirada pelo WhatsApp.'];
  if (p.etapa === 'enviado') return [p.local ? 'Seu pedido saiu para entrega' : 'Seu pedido foi enviado', prazo(p)];
  if (p.etapa === 'entregue') return [p.recebimento === 'retirada' ? 'Pedido retirado' : 'Pedido entregue', 'Algum problema com a peça? Avise em até 30 dias.'];
  return ['Pagamento aprovado', etapas ? prazo(p) : prazo(p) + ' Para saber da produção, chame no WhatsApp.'];
}

/* ---------- cartão do pedido ---------- */
function cartao(p, etapas) {
  const c = el('article', 'ped'), t = el('div', 'ped-t'), [tit, txt] = frase(p, etapas);
  t.append(el('h2', '', 'Pedido nº ' + p.numero), el('strong', '', brl(p.total)), el('p', 'ped-d', [dia(p.criado), p.forma, p.frete ? 'frete ' + brl(p.frete) + ' incluído' : ''].filter(Boolean).join(' · ')));
  const u = el('ul', 'ped-i'); p.itens.forEach(i => u.append(el('li', '', i))); c.append(t, u);
  if (p.situacao === 'pago' && etapas) {
    const n = NIVEL[p.etapa] || 0, o = el('ol', 'et');
    PASSOS(p).forEach((x, i) => { const feito = i < n || i === 0 || n === 3, li = el('li', feito ? 'ok' : i === n ? 'ag' : '', x); li.append(el('span', 'vh', feito ? ': concluído' : i === n ? ': etapa atual' : ': ainda não')); if (i === n && !feito) li.setAttribute('aria-current', 'step'); o.append(li); });
    c.append(o);
  }
  c.append(el('p', 'ped-s', tit)); if (txt) c.append(el('p', '', txt));
  if (p.rastreio) {
    const r = el('div', 'ped-r'), s = el('span', '', 'Rastreio: '), b = el('button', '', 'Copiar'); s.append(el('b', '', p.rastreio)); b.type = 'button';
    b.onclick = async () => { try { await navigator.clipboard.writeText(p.rastreio); b.textContent = 'Copiado'; setTimeout(() => { b.textContent = 'Copiar'; }, 1800); } catch (e) { getSelection().selectAllChildren(s.querySelector('b')); } };
    r.append(s, b); if (/^[A-Z]{2}\d{9}BR$/.test(p.rastreio)) r.append(link('Ver no site dos Correios', 'https://rastreamento.correios.com.br/app/index.php')); c.append(r);
  }
  const b = el('div', 'ped-b'); if (p.pagar) b.append(link('Pagar agora', p.pagar, 'b'));
  b.append(link('Falar sobre este pedido', zap(`Olá, 3DOn! Quero falar sobre o pedido nº ${p.numero}.`), 'b b-l')); c.append(b);
  return c;
}
function vazio() {
  const v = el('div', 'mp-v'); v.append(el('h2', '', 'Não achamos nenhum pedido com esses dados'), el('p', '', 'Confira se o WhatsApp é o mesmo que você escreveu na compra e se o CEP é o da entrega. Pedidos com mais de 6 meses não aparecem.'),
    link('Pedir ajuda no WhatsApp', zap('Olá, 3DOn! Não achei o meu pedido no site.'), 'b b-l')); return v;
}

/* ---------- consulta ---------- */
function erro(m, campo) { E.textContent = m; E.hidden = !m; if (campo) { campo.classList.add('err'); campo.focus(); } return false; }
function mostra(...xs) { L.textContent = ''; L.append(...xs); L.hidden = false; L.focus({ preventScroll: true }); if (L.getBoundingClientRect().top > innerHeight * .55 || L.getBoundingClientRect().top < 0) L.scrollIntoView({ block: 'start' }); }
async function busca() {
  erro(''); [Z, K].forEach(i => i.classList.remove('err')); const w = num(Z.value).replace(/^0+/, '').replace(/^55(?=\d{10,11}$)/, ''), k = num(K.value);
  if (w.length < 10 || w.length > 11) return erro('Confira o WhatsApp, com o DDD.', Z);
  if (k.length < 8) return erro('Digite os 8 números do CEP ou o número do pedido.', K);
  B.disabled = true; B.textContent = 'Procurando…'; let r, j = {};
  try { r = await fetch('/api/meus-pedidos', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ whatsapp: w, chave: k }) }); j = await r.json().catch(() => ({})); } catch (e) {}
  B.disabled = false; B.textContent = 'Ver meus pedidos';
  if (r && r.ok) { conta('achou'); mostra(...j.pedidos.map(p => cartao(p, j.etapas))); }
  else if (r && r.status === 404 && j.erro === 'nada') { conta('nada'); mostra(vazio()); }
  else { conta('erro'); L.hidden = true; erro(j.msg || (r ? 'Não conseguimos consultar agora. Tente de novo daqui a pouco ou chame no WhatsApp.' : 'Sem internet. Tente de novo.')); }
}
F.addEventListener('submit', e => { e.preventDefault(); busca(); });
F.addEventListener('input', e => { e.target.classList.remove('err'); if (!E.hidden) erro(''); });

/* ---------- já preenche o que dá: número que veio no link, dados desta aba depois do pagamento e CEP do carrinho ---------- */
const n = num(new URLSearchParams(location.search).get('n')).slice(0, 20); if (n) { K.value = n; history.replaceState(null, '', location.pathname); }
let d = {}; try { d = JSON.parse(sessionStorage.getItem('3don_meu') || '{}'); } catch (e) {}
if (d.w) Z.value = d.w; if (!n && d.n) K.value = d.n;
if (!K.value) try { K.value = String((JSON.parse(localStorage.getItem('3don_carrinho') || '{}')).c || '').slice(0, 9); } catch (e) {}
if (d.w && num(K.value).length > 8) busca();
})();
