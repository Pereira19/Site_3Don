/* 3DOn · carrinho, busca, menu, filtros, pagamento e medição. Usado em todas as páginas.
   Os produtos vêm de /loja/produtos.js, gerado por ferramentas/gerar_site.py. */
(() => {
const P = window.P3D || [], PG = window.PG3D || [], IDX = Object.fromEntries(P.map(p => [p.id, p]));
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const WA = '5533997032346', brl = v => v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }), num = v => String(v || '').replace(/\D/g, '');
const ehTO = c => { const d = num(c), n = +d; return d.length === 8 && n >= 39800000 && n <= 39804999; };
const HOJE = new Date(), NATAL = HOJE.getMonth() === 10 || (HOJE.getMonth() === 11 && HOJE.getDate() < 25);
const VIT = P.filter(p => !p.z && (NATAL || !p.x));
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const fotoEl = p => { const i = el('img'); i.src = `/img/w/${p.f}-480.webp`; i.alt = ''; i.width = i.height = 72; i.onerror = () => { i.onerror = null; i.src = `/img/${p.f}.jpg`; }; return i; };
const zap = (msg, n = WA) => `https://wa.me/${n}?text=${encodeURIComponent(msg)}`;

/* ---------- medição (Google e Meta): cada evento leva o tema por onde a pessoa entrou ---------- */
const ga = (n, d) => { try { window.gtag && gtag('event', n, d); } catch (e) {} }, px = (n, d) => { try { window.fbq && fbq('track', n, d); } catch (e) {} };
let tema = document.body.dataset.tema || 'loja';
try { if (tema !== 'loja' && !location.pathname.startsWith('/produto/')) sessionStorage.setItem('3don_tema', tema); tema = sessionStorage.getItem('3don_tema') || tema; } catch (e) {}
const item = (id, q = 1) => ({ item_id: id, item_name: IDX[id].n, item_category: IDX[id].l, item_list_id: tema, item_list_name: 'Tema ' + tema, price: IDX[id].p, quantity: q });

/* ---------- carrinho: fica guardado neste navegador por 30 dias ---------- */
const CK = '3don_carrinho', MAX = 50;
let C = ler();
function ler() {
  const c = { i: {}, r: 'retirada', c: '' };
  try { const j = JSON.parse(localStorage.getItem(CK) || 'null');
    if (j && Date.now() - j.t < 30 * 864e5) { for (const k in j.i) if (IDX[k] && j.i[k] > 0) c.i[k] = Math.min(MAX, j.i[k] | 0); if (j.r === 'entrega') c.r = 'entrega'; c.c = String(j.c || '').slice(0, 9); } } catch (e) {}
  return c;
}
const guarda = () => { try { localStorage.setItem(CK, JSON.stringify({ i: C.i, r: C.r, c: C.c, t: Date.now() })); } catch (e) {} };
const ids = () => Object.keys(C.i).filter(k => C.i[k] > 0);
const total = () => ids().reduce((s, k) => s + C.i[k] * IDX[k].p, 0), quantos = () => ids().reduce((s, k) => s + C.i[k], 0);

function por(lista, botao) {
  const xs = lista.filter(id => IDX[id]); if (!xs.length) return;
  xs.forEach(id => { C.i[id] = Math.min(MAX, (C.i[id] || 0) + 1); }); guarda(); desenha();
  const v = xs.reduce((s, id) => s + IDX[id].p, 0);
  ga('add_to_cart', { currency: 'BRL', value: v, items: xs.map(id => item(id)) });
  px('AddToCart', { content_ids: xs, content_type: 'product', value: v, currency: 'BRL' });
  $$('[data-conta]').forEach(b => { b.classList.remove('pula-n'); void b.offsetWidth; b.classList.add('pula-n'); });
  if (botao && botao.classList.contains('b')) { const t = botao.dataset.t || (botao.dataset.t = botao.innerHTML); botao.textContent = 'No carrinho'; botao.classList.add('ok'); clearTimeout(botao._t); botao._t = setTimeout(() => { botao.innerHTML = t; botao.classList.remove('ok'); }, 1600); }
  if (botao && botao.closest('#carrinho')) return;
  if (botao && botao.hasAttribute('data-ja')) abre('carrinho'); else dica(xs.length > 1 ? 'Peças no carrinho' : 'No carrinho', true);
}
function desenha() {
  const n = quantos(), xs = ids(), box = $('#cItens');
  $$('[data-conta]').forEach(b => { b.hidden = !n; b.textContent = n; });
  if (!box) return;
  box.textContent = ''; $('#cForm').hidden = !n;
  if (!n) { const v = el('div', 'c-v'); v.append(el('p', '', 'Seu carrinho está vazio.')); const a = el('a', 'b', 'Ver as peças'); a.href = '/#loja'; a.dataset.fecha = ''; v.append(a); box.append(v); }
  xs.forEach(k => { const p = IDX[k], l = el('div', 'ci'), a = el('a', '', p.n), q = el('div', 'ci-q');
    a.href = `/produto/${k}/`; l.append(fotoEl(p), a, el('strong', '', brl(p.p * C.i[k])));
    const bt = (d, t, r) => { const b = el('button', d ? '' : 'ci-x', t); b.type = 'button'; b.dataset.q = k; b.dataset.d = d; b.setAttribute('aria-label', r + ' ' + p.n); return b; };
    q.append(bt(-1, '−', 'Diminuir'), el('span', '', C.i[k]), bt(1, '+', 'Aumentar'), bt(0, 'Tirar', 'Tirar')); l.append(q); box.append(l); });
  $('#cTotal').textContent = brl(total()); leve(xs); entrega();
}
function leve(xs) { /* uma sugestão barata da mesma seção */
  const box = $('#cLeve'); box.textContent = ''; const cats = new Set(xs.map(k => IDX[k].c));
  const s = xs.length && xs.length < 6 ? VIT.filter(p => cats.has(p.c) && !C.i[p.id]).sort((a, b) => a.p - b.p)[0] : null;
  box.hidden = !s; if (!s) return;
  const t = el('div'); t.append('Leve também: ', el('strong', '', s.n), el('br'), brl(s.p)); const b = el('button', 'b b-p', 'Adicionar'); b.type = 'button'; b.dataset.add = s.id; box.append(fotoEl(s), t, b);
}
function entrega() {
  const e = C.r === 'entrega', to = ehTO(C.c), ok = num(C.c).length === 8;
  $$('[name=recv]').forEach(r => { r.checked = r.value === C.r; }); $('#cRet').hidden = e; $('#cEnt').hidden = !e; $('#pEndBox').hidden = !e;
  if ($('#cep').value !== C.c) $('#cep').value = C.c;
  $('#cFrete').textContent = !ok ? 'Grátis em Teófilo Otoni. Para outras cidades, o frete segue a tabela da transportadora.' : to ? 'Teófilo Otoni: frete grátis.' : 'Fora de Teófilo Otoni: feche pelo WhatsApp e a gente informa o frete antes do pagamento.';
  const paga = pagaNoSite && !(e && ok && !to);
  $('#pagar').hidden = !paga; $('#pagarInfo').hidden = !paga; $('#checkout').classList.toggle('b-l', paga); $('#checkout').textContent = paga ? 'Prefiro fechar pelo WhatsApp' : 'Fechar pelo WhatsApp';
}
const erro = (q, m) => { const i = $(q); i.classList.add('err'); i.focus(); dica(m); return false; };
function cepOk() { return C.r !== 'entrega' || num(C.c).length === 8 || erro('#cep', 'Informe o CEP para a entrega'); }
const comeca = m => { ga('begin_checkout', { currency: 'BRL', value: total(), forma: m, items: ids().map(k => item(k, C.i[k])) }); px('InitiateCheckout', { currency: 'BRL', value: total() }); };
function peloZap() {
  if (!quantos() || !cepOk()) return;
  const obs = $('#pObs').value.trim();
  const msg = ['Olá, 3DOn! Quero fazer este pedido:', '', ...ids().map(k => `• ${C.i[k]}x ${IDX[k].n} — ${brl(IDX[k].p * C.i[k])}`), '', `Total: ${brl(total())}`,
    `Recebimento: ${C.r === 'retirada' ? 'Retirada (combinar local e horário)' : `Entrega no CEP ${C.c}${ehTO(C.c) ? ' · frete grátis' : ' · frete pela tabela da transportadora'}`}`, obs ? `Cor ou observação: ${obs}` : ''].join('\n').trim();
  comeca('whatsapp'); window.open(zap(msg), '_blank', 'noopener');
}

/* ---------- pagamento no site (Mercado Pago) ---------- */
let pagaNoSite = false;
async function pagar() {
  if (!quantos() || !cepOk()) return;
  const b = $('#pagar'), box = $('#dadosPg'); $$('#cForm .err').forEach(i => i.classList.remove('err'));
  if (box.hidden) { box.hidden = false; b.textContent = 'Ir para o pagamento'; $('#pNome').focus(); return; }
  const nome = $('#pNome').value.trim(), fone = num($('#pZap').value).replace(/^55(?=\d{10,11}$)/, ''), end = $('#pEnd').value.trim(), obs = $('#pObs').value.trim();
  if (nome.length < 3) return erro('#pNome', 'Escreva o seu nome');
  if (fone.length < 10 || fone.length > 11) return erro('#pZap', 'Confira o WhatsApp com DDD');
  if (C.r === 'entrega' && end.length < 8) return erro('#pEnd', 'Escreva a rua, o número e o bairro');
  b.disabled = true; b.textContent = 'Abrindo o pagamento…'; comeca('mercado_pago');
  const falha = 'Não deu para abrir o pagamento. Feche pelo WhatsApp.';
  try {
    const r = await fetch('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ itens: C.i, recebimento: C.r, cep: C.c, nome, whatsapp: fone, endereco: C.r === 'entrega' ? end : '', obs }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.url) { try { sessionStorage.setItem('3don_pedido', JSON.stringify({ v: total(), ids: C.i, recv: C.r, cep: C.c, nome, end, obs })); } catch (e) {} location.href = j.url; return; }
    dica(j.msg || falha);
  } catch (e) { dica(falha); }
  b.disabled = false; b.textContent = 'Ir para o pagamento';
}
function volta() {
  const qs = new URLSearchParams(location.search), st = qs.get('pagamento'); if (!st) return;
  const n = qs.get('payment_id') || ''; history.replaceState(null, '', location.pathname);
  if (st !== 'ok' && st !== 'pendente') return dica('O pagamento não foi concluído. Tente de novo ou feche pelo WhatsApp.');
  let d = {}; try { d = JSON.parse(sessionStorage.getItem('3don_pedido') || '{}'); sessionStorage.removeItem('3don_pedido'); } catch (e) {}
  const ok = st === 'ok', ks = Object.keys(d.ids || {}).filter(k => IDX[k]); C.i = {}; guarda(); desenha();
  const linhas = ks.map(k => `${d.ids[k]}x ${IDX[k].n}`);
  const msg = ['Olá, 3DOn! Fiz um pedido no site.', ok ? 'Pagamento aprovado.' : 'Pagamento em análise.', ...linhas.map(t => '• ' + t), d.v ? 'Total: ' + brl(d.v) : '', d.nome ? 'Nome: ' + d.nome : '',
    d.recv === 'entrega' ? `Entrega: ${d.end} (CEP ${d.cep})` : 'Retirada: quero combinar o horário', d.obs ? 'Cor ou observação: ' + d.obs : '', n ? 'Pagamento nº ' + n : ''].filter(Boolean).join('\n');
  $('#cTit').textContent = ok ? 'Pagamento aprovado' : 'Pedido recebido';
  const v = el('div', 'c-v'), u = el('ul'); linhas.forEach(t => u.append(el('li', '', t)));
  const a = el('a', 'b', 'Combinar pelo WhatsApp'); a.href = zap(msg); a.target = '_blank'; a.rel = 'noopener';
  v.append(el('p', '', ok ? 'Obrigado pela compra! A produção leva até 3 dias úteis. Toque no botão para combinar a entrega.' : 'Assim que o pagamento for confirmado, começamos a produção. Toque no botão para acompanhar com a gente.'), u, a);
  $('#cItens').textContent = ''; $('#cItens').append(v); $('#cLeve').hidden = true; abre('carrinho');
  if (ok && d.v) { ga('purchase', { currency: 'BRL', value: d.v, transaction_id: n ? 'mp-' + n : 'site-' + Date.now(), items: ks.map(k => item(k, d.ids[k])) }); px('Purchase', { currency: 'BRL', value: d.v, content_ids: ks, content_type: 'product' }); }
}

/* ---------- painéis e aviso ---------- */
let aberto = null, antes = null;
const fundo = v => $$('header.topo,main,footer.pe').forEach(e => { e.inert = v; });
function abre(id) {
  const p = $('#' + id); if (!p || aberto === p) return; if (aberto) fecha(true); antes = document.activeElement; aberto = p;
  p.inert = false; p.classList.add('on'); $('.veu').classList.add('on'); document.body.classList.add('trava'); fundo(true); p.scrollTop = 0; dicaFora();
  $('.p-t button', p).focus({ preventScroll: true });
  if (id === 'carrinho' && quantos()) ga('view_cart', { currency: 'BRL', value: total(), items: ids().map(k => item(k, C.i[k])) });
}
function fecha(troca) { if (!aberto) return; aberto.classList.remove('on'); aberto.inert = true; aberto = null; if (troca) return; $('.veu').classList.remove('on'); document.body.classList.remove('trava'); fundo(false); if (antes && antes.isConnected) antes.focus({ preventScroll: true }); }
let dt; const D = $('#dica');
function dica(t, ver) { if (!D) return; $('span', D).textContent = t; $('button', D).hidden = !ver; D.classList.add('on'); clearTimeout(dt); dt = setTimeout(dicaFora, ver ? 4200 : 3200); }
function dicaFora() { D && D.classList.remove('on'); }

/* ---------- busca ---------- */
const limpa = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const BASE = VIT.map(p => [p, limpa(p.n), limpa([p.n, p.l, p.k, p.d].join(' '))]), PAGS = PG.map(p => [p, limpa(p.t + ' ' + p.k)]);
const termos = q => limpa(q).split(/[^a-z0-9]+/).filter(x => x.length > 1).map(x => x.length > 3 ? x.replace(/s$/, '') : x);
function acha(q) { const t = termos(q); if (!t.length) return [];
  return BASE.map(([p, n, s]) => { let v = 0; for (const x of t) { if (!s.includes(x)) return null; v += n.startsWith(x) ? 5 : n.includes(x) ? 3 : 1; } return [p, v]; }).filter(Boolean).sort((a, b) => b[1] - a[1]).map(x => x[0]); }
const F = $('.t-busca'), R = $('#resultados');
if (F) {
  const I = $('input', F), X = $('.t-x', F); let tm;
  const some = () => { R.hidden = true; document.documentElement.classList.remove('buscando'); };
  const mostra = () => {
    const q = I.value.trim(); X.hidden = !q; R.textContent = ''; const t = termos(q); if (!t.length) { R.hidden = true; return; }
    const xs = acha(q), ps = PAGS.filter(([, s]) => t.every(x => s.includes(x))).slice(0, 3).map(x => x[0]);
    xs.slice(0, 6).forEach(p => { const a = el('a'); a.href = `/produto/${p.id}/`; a.append(fotoEl(p), el('span', '', p.n), el('strong', '', brl(p.p))); R.append(a); });
    if (xs.length > 6) { const a = el('a', 'r-p', `Ver as ${xs.length} peças`); a.href = '/?busca=' + encodeURIComponent(q); R.append(a); }
    ps.forEach(p => { const a = el('a', 'r-p', p.t); a.href = p.u; R.append(a); });
    if (!xs.length && !ps.length) R.append(naoAchei(q));
    R.hidden = false; $('#buscaDiz').textContent = xs.length ? `${xs.length} ${xs.length > 1 ? 'peças' : 'peça'}` : 'Nenhuma peça pronta';
    clearTimeout(tm); tm = setTimeout(() => { ga('search', { search_term: q.toLowerCase(), resultados: xs.length }); px('Search', { search_string: q }); }, 1400);
  };
  I.addEventListener('input', mostra); I.addEventListener('focus', () => { document.documentElement.classList.add('buscando'); if (I.value) mostra(); });
  X.addEventListener('click', () => { I.value = ''; mostra(); I.focus(); });
  $('.t-lupa') && $('.t-lupa').addEventListener('click', () => { document.documentElement.classList.add('buscando'); I.focus({ preventScroll: true }); });
  document.addEventListener('click', e => { if (!F.contains(e.target) && !e.target.closest('.t-lupa')) some(); });
  F.addEventListener('keydown', e => {
    if (e.key === 'Escape') { some(); I.focus(); I.select(); return; }
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return; const l = [I, ...$$('a', R)], k = l.indexOf(document.activeElement); if (k < 0) return;
    e.preventDefault(); l[Math.max(0, Math.min(l.length - 1, k + (e.key === 'ArrowDown' ? 1 : -1)))].focus(); });
  F.addEventListener('submit', e => { e.preventDefault(); const q = I.value.trim(); if (!q) return; const xs = acha(q); if (xs.length === 1) { location.href = `/produto/${xs[0].id}/`; return; }
    if (location.pathname === '/' && G) { some(); I.blur(); filtra({ q }); vai('#loja'); } else location.href = '/?busca=' + encodeURIComponent(q); });
}
function naoAchei(q) { const d = el('div', 'r-v nada'); d.append(el('p', '', `Não temos “${q}” pronto. A gente pode fazer: mande a foto ou a ideia e receba o valor.`)); const a = el('a', 'b b-p', 'Pedir pelo WhatsApp'); a.href = zap(`Olá, 3DOn! Procurei "${q}" no site e não achei. Vocês fazem?`); a.target = '_blank'; a.rel = 'noopener'; d.append(a); return d; }
const vai = q => { const e = $(q); e && e.scrollIntoView(); };

/* ---------- filtros da grade de produtos ---------- */
const G = $('[data-grade]'), LIM = G ? +G.dataset.limite || 0 : 0; let S = { g: '', ate: 0, q: '', tudo: false };
function filtra(n) {
  if (!G) return; S = { g: '', ate: 0, q: '', tudo: false, ...n }; const ach = S.q ? new Set(acha(S.q).map(p => p.id)) : null; let k = 0, tot = 0;
  $$('.pc', G).forEach(c => { const p = IDX[c.dataset.id] || {}, ok = !(p.x && !NATAL) && (!S.g || c.dataset.g.split(' ').includes(S.g)) && (!S.ate || +c.dataset.p <= S.ate) && (!ach || ach.has(p.id));
    if (ok) tot++; c.hidden = !ok || (LIM && !S.g && !S.ate && !ach && !S.tudo && k >= LIM); if (!c.hidden) k++; });
  const marca = (b, on) => { if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed', on); else if (on && !b.classList.contains('b')) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); };
  $$('[data-filtro]').forEach(b => marca(b, !S.q && !S.ate && b.dataset.filtro === S.g)); $$('[data-ate]').forEach(b => marca(b, !!S.ate && +b.dataset.ate === S.ate));
  const m = $('#mais'); if (m) m.hidden = k >= tot; const t = $('#quantas'); if (t) t.textContent = S.q ? `${tot} ${tot === 1 ? 'peça' : 'peças'} para “${S.q}”` : `${tot} ${tot === 1 ? 'peça' : 'peças'}${S.ate ? ' até ' + brl(S.ate).replace(',00', '') : ''}`;
  const z = $('#nada'); if (z) { z.hidden = tot > 0; z.textContent = ''; if (!tot) z.append(naoAchei(S.q || 'essa peça')); }
}

/* ---------- cliques ---------- */
document.addEventListener('click', e => {
  const t = e.target.closest('[data-add],[data-q],[data-abre],[data-fecha],[data-filtro],[data-ate],#checkout,#mais button'); if (!t) return;
  if (t.dataset.add) por(t.dataset.add.split(','), t);
  else if (t.dataset.q) { const k = t.dataset.q, d = +t.dataset.d; C.i[k] = d ? Math.max(0, Math.min(MAX, (C.i[k] || 0) + d)) : 0; if (!C.i[k]) { delete C.i[k]; ga('remove_from_cart', { currency: 'BRL', value: IDX[k].p, items: [item(k)] }); } guarda(); desenha(); const f = $(`[data-q="${k}"][data-d="${d}"]`) || $('.p-t button', $('#carrinho')); f.focus(); }
  else if (t.dataset.abre) abre(t.dataset.abre);
  else if ('fecha' in t.dataset) fecha();
  else if (t.dataset.filtro != null || t.dataset.ate) { if (!G) return; filtra(t.dataset.ate ? { ate: +t.dataset.ate } : { g: t.dataset.filtro }); if (t.closest('.menu')) fecha(); }
  else if (t.id === 'checkout') peloZap();
  else { S.tudo = true; filtra(S); }
});
$('#menu') && $('#menu').addEventListener('click', e => { if (e.target.closest('a')) fecha(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') fecha(); });
const cf = $('#cForm');
if (cf) {
  cf.addEventListener('submit', e => { e.preventDefault(); pagaNoSite ? pagar() : peloZap(); });
  cf.addEventListener('change', e => { if (e.target.name === 'recv') { C.r = e.target.value; guarda(); entrega(); if (C.r === 'entrega' && !C.c) $('#cep').focus(); } });
  cf.addEventListener('input', e => { e.target.classList.remove('err'); if (e.target.id === 'cep') { let v = num(e.target.value).slice(0, 8); if (v.length > 5) v = v.slice(0, 5) + '-' + v.slice(5); C.c = v; e.target.value = v; guarda(); entrega(); } });
  fetch('/api/checkout').then(r => r.json()).then(j => { pagaNoSite = !!(j && j.ativo); entrega(); document.documentElement.classList.toggle('paga', pagaNoSite); }).catch(() => {});
}
addEventListener('storage', e => { if (e.key === CK) { C = ler(); desenha(); } });
addEventListener('pageshow', e => { if (e.persisted) { C = ler(); fecha(); desenha(); const b = $('#pagar'); if (b) { b.disabled = false; b.textContent = $('#dadosPg').hidden ? 'Pagar com Pix ou cartão' : 'Ir para o pagamento'; } } });
const rola = () => document.documentElement.classList.toggle('rolou', scrollY > 90); addEventListener('scroll', rola, { passive: true }); rola();

/* ---------- orçamento: o formulário vira mensagem de WhatsApp ---------- */
$$('form[data-orcamento]').forEach(f => f.addEventListener('submit', e => { e.preventDefault();
  const l = $$('input,select,textarea', f).filter(c => c.value.trim()).map(c => `${c.dataset.r || c.name}: ${c.value.trim()}`);
  ga('whatsapp_click', { link_url: 'orcamento' }); ga('generate_lead', { currency: 'BRL', value: 0, forma: 'orcamento ' + tema }); px('Lead', { content_name: 'orcamento ' + tema }); if (window.CONV3D) ga('conversion', { send_to: window.CONV3D });
  window.open(zap([f.dataset.orcamento, ...l].join('\n')), '_blank', 'noopener'); }));

/* ---------- peça sob medida: foto + descrição ---------- */
const PF = $('#customForm');
if (PF) {
  let fotos = []; const CLD = 'mwvj5gkg', PRE = 'pedidos_site';
  const escolhe = (a, v) => $$(`[data-${a}]`, PF).forEach(b => b.addEventListener('click', () => $$(`[data-${a}]`, PF).forEach(x => x.setAttribute('aria-checked', x === b))));
  escolhe('who'); escolhe('num'); const marcado = a => $(`[data-${a}][aria-checked=true]`, PF).dataset[a];
  $('#cFile').addEventListener('change', e => { if (!e.target.files.length) return; fotos = [...e.target.files].slice(0, 3); const v = $('#cPrev'); v.textContent = '';
    fotos.forEach(f => { const i = el('img'); i.alt = 'Prévia da imagem anexada'; i.src = URL.createObjectURL(f); v.append(i); });
    const t = $('#cFileText'); t.textContent = ''; t.append(el('b', '', `${fotos.length} ${fotos.length > 1 ? 'imagens anexadas' : 'imagem anexada'}`), el('small', '', 'Toque para trocar.')); });
  const reduz = async f => { if (!/^image\//.test(f.type) || f.size < 700e3) return f; try { const b = await createImageBitmap(f), s = Math.min(1, 1800 / Math.max(b.width, b.height)), c = el('canvas'); c.width = Math.round(b.width * s); c.height = Math.round(b.height * s); c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); return await new Promise(r => c.toBlob(r, 'image/jpeg', .86)) || f; } catch (_) { return f; } };
  const sobe = async f => { const d = new FormData(); d.append('file', await reduz(f)); d.append('upload_preset', PRE); const r = await fetch(`https://api.cloudinary.com/v1_1/${CLD}/image/upload`, { method: 'POST', body: d }); if (!r.ok) throw new Error(r.status); return (await r.json()).secure_url; };
  PF.addEventListener('submit', async e => { e.preventDefault(); const b = $('#cSend'), t = b.textContent, desc = $('#cMsg').value.trim(); let links = [], falhou = false;
    if (fotos.length) { b.disabled = true; b.textContent = fotos.length > 1 ? 'Enviando as fotos…' : 'Enviando a foto…'; try { links = await Promise.all(fotos.map(sobe)); } catch (_) { falhou = true; } b.disabled = false; b.textContent = t; }
    const msg = ['Olá, 3DOn! Quero uma peça personalizada.', `Para quem: ${marcado('who')}`, desc ? `Ideia: ${desc}` : '', links.length ? (links.length > 1 ? 'Fotos de referência:' : 'Foto de referência:') : '', ...links.map((u, i) => links.length > 1 ? `${i + 1}) ${u}` : u), falhou ? 'Vou enviar a foto de referência aqui na conversa.' : ''].filter(Boolean).join('\n');
    ga('generate_lead', { currency: 'BRL', value: 0, forma: 'sob medida' }); px('Lead', { content_name: 'sob medida' }); const vaiZap = () => { location.href = zap(msg, marcado('num')); };
    if (falhou) { dica('Abrindo o WhatsApp: anexe a foto na conversa'); setTimeout(vaiZap, 1400); } else vaiZap(); });
}

/* ---------- página de produto: barra de compra no celular e evento de visita ---------- */
const PR = document.body.dataset.produto;
if (PR && IDX[PR]) { ga('view_item', { currency: 'BRL', value: IDX[PR].p, items: [item(PR)] }); const barra = $('#barra'), bt = $('#comprar');
  if (barra && bt && 'IntersectionObserver' in window) new IntersectionObserver(([x]) => { const on = !x.isIntersecting; barra.classList.toggle('on', on); barra.inert = !on; document.body.classList.toggle('com-barra', on); }).observe(bt); }

/* ---------- começo ---------- */
desenha();
const qs = new URLSearchParams(location.search);
if (G) { if (qs.get('busca')) { filtra({ q: qs.get('busca').slice(0, 60) }); if (F) { $('input', F).value = S.q; $('.t-x', F).hidden = false; } vai('#loja'); } else if (+qs.get('ate')) filtra({ ate: +qs.get('ate') }); else filtra({ g: (qs.get('ver') || '').replace(/[^a-z]/g, '') }); }
$$('[data-natal]').forEach(e => { e.hidden = (e.dataset.natal === 'sim') !== NATAL; });
volta();
const cp = qs.get('comprar'); if (cp && IDX[cp]) { history.replaceState(null, '', location.pathname + location.hash); por([cp]); abre('carrinho'); }
})();
