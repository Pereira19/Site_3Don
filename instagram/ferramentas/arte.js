// Arte 1080x1350 do Instagram da 3DOn, no padrão aprovado (fundo escuro, título com palavra em script, 3 detalhes, selos embaixo).
// Uso: node instagram/ferramentas/arte.js instagram/ferramentas/artes.json [id]   (precisa do Playwright)
// Cada arte do JSON gera um JPG em instagram/midia/. Fotos: caminhos a partir da raiz do repositório.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../..'), F = path.join(__dirname, 'fonts');
const uri = (p, t) => `data:${t || ({ '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml' }[path.extname(p)] || 'image/jpeg')};base64,${fs.readFileSync(p).toString('base64')}`;
const foto = (p) => uri(path.join(RAIZ, p));
const fonte = (n, a, w) => `@font-face{font-family:'${n}';font-weight:${w};src:url(${uri(path.join(F, a), 'font/ttf')})}`;
const I = {
  check: '<circle cx="12" cy="12" r="9.500"/><path d="m7.500 12.300 3 3 6-6.500"/>', diamond: '<path d="M6 4h12l4 5.500L12 21 2 9.500 6 4zM2 9.500h20M8.500 9.500 12 21l3.500-11.500L12 4 8.500 9.500z"/>', gift: '<path d="M3 9h18v4H3zM5 13h14v8H5zM12 9v12M12 9C9 9 7 7.500 7.500 5.500S11 4 12 9zM12 9c3 0 5-1.500 4.500-3.500S13 4 12 9z"/>',
  heart: '<path d="M12 20.500S3 15 3 8.800A4.800 4.800 0 0 1 12 6.500a4.800 4.800 0 0 1 9 2.300c0 6.200-9 11.700-9 11.700z"/>', star: '<path d="m12 2.500 2.900 6.300 6.800.7-5.100 4.600 1.500 6.800L12 17.400l-6.100 3.500 1.500-6.800L2.300 9.500l6.800-.7L12 2.500z"/>', truck: '<path d="M2 6h12v10H2zM14 9.500h4l3.500 3.500v3H14z"/><circle cx="6.500" cy="17.500" r="2"/><circle cx="17.500" cy="17.500" r="2"/>',
  chat: '<path d="M4 4h16a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-9l-4.500 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="M8 10h.01M12 10h.01M16 10h.01" stroke-width="2.400"/>', trophy: '<path d="M7 3h10v7a5 5 0 0 1-10 0V3zM7 5H3c0 4 1.500 6 4.300 6.300M17 5h4c0 4-1.500 6-4.300 6.300M12 15v4M8 21h8"/>', users: '<circle cx="9" cy="8" r="3.500"/><path d="M2.500 20c0-4 3-6 6.500-6s6.500 2 6.500 6M16 4.800a3.500 3.500 0 0 1 0 6.400M18 14.500c2.300.8 3.500 2.600 3.500 5.500"/>',
  drop: '<path d="M12 3s7 7.300 7 11.500a7 7 0 0 1-14 0C5 10.300 12 3 12 3z"/>', eye: '<path d="M2 12s3.600-6.500 10-6.500S22 12 22 12s-3.600 6.500-10 6.500S2 12 2 12z"/><circle cx="12" cy="12" r="2.800"/>', tag: '<path d="M3 3h8l10 10-8 8L3 11V3z"/><circle cx="7.500" cy="7.500" r="1.200"/>', cart: '<path d="M2 3h3l2.500 12h11L21 7H6"/><circle cx="9" cy="19.500" r="1.600"/><circle cx="17" cy="19.500" r="1.600"/>', sol: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
};
const ic = (n, s, w = 1.5) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${I[n]}</svg>`;
const dim = (p) => { const b = fs.readFileSync(path.join(RAIZ, p)); if (b.slice(12, 16).toString() === 'VP8X') return [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)]; if (b.slice(12, 16).toString() === 'VP8L') { const n = b.readUInt32LE(21); return [(n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1]; } if (b.slice(12, 16).toString() === 'VP8 ') return [b.readUInt16LE(26) & 0x3FFF, b.readUInt16LE(28) & 0x3FFF];
  let i = 2; while (i < b.length) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xC0 && m <= 0xC3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + l; } return [900, 900]; };
/* recorte: cx e cy = centro (0 a 1), z = largura do recorte (0 a 1 da foto) */
function corte(d, w, h) { const [W, H] = dim(d.img), e = w / (d.z * W); let x = d.cx * W * e - w / 2, y = d.cy * H * e - h / 2; if (!d.livre) { x = Math.max(0, Math.min(W * e - w, x)); y = Math.max(0, Math.min(H * e - h, y)); } return `background-image:url(${foto(d.img)});background-size:${W * e}px ${H * e}px;background-position:${-x}px ${-y}px;background-repeat:no-repeat`; }
const CLARO = 'radial-gradient(circle at 50% 38%,#fff,#f3e8db 62%,#dcc7ae)';
function html(a) {
  const pal = (t, n) => t.split('\n').join('<br>');
  const fundo = a.fundo ? `<div class="bg" style="background:url(${foto(a.fundo)}) center/cover;filter:blur(34px) brightness(.36) saturate(.8)"></div>` : '';
  const grande = a.fotos ? a.fotos.map((f) => `<img src="${foto(f.img)}" style="position:absolute;left:${f.x}px;top:${f.y}px;width:${f.w}px;filter:drop-shadow(0 18px 18px rgba(60,30,0,.35))">`).join('') : '';
  const det = a.detalhes.map((d, i) => `<div class="d" style="top:${345 + i * 232}px"><div class="di" style="${d.livre ? `background-color:#efe2d2;` : ''}${corte(d, 311, 191)}"></div><span>${d.txt}</span></div>`).join('');
  return `<!doctype html><meta charset="utf-8"><style>${fonte('Mont', 'Montserrat-Black.ttf', 900)}${fonte('Mont', 'Montserrat-ExtraBold.ttf', 800)}${fonte('Mont', 'Montserrat-Bold.ttf', 700)}${fonte('Mont', 'Montserrat-SemiBold.ttf', 600)}${fonte('Kaushan', 'Kaushan.ttf', 400)}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;color:#fff;font-family:Mont;background:radial-gradient(circle at 78% 12%,#4a3526,transparent 46%),radial-gradient(circle at 10% 44%,#3a2a1f,transparent 50%),linear-gradient(180deg,#2b211b,#17110d 62%,#0c0806)}
.bg{position:absolute;inset:-60px}.bg+i{position:absolute;inset:0;background:linear-gradient(180deg,rgba(24,17,12,.35),rgba(14,9,6,.55) 60%,rgba(8,5,3,.92))}
.logo{position:absolute;left:48px;top:42px;width:322px}.imp{position:absolute;left:119px;top:139px;font:600 14px/1 Mont;letter-spacing:13.500px}
h1{position:absolute;left:56px;top:176px;font:900 ${a.t || 82}px/1.05 Mont;letter-spacing:-1px;white-space:nowrap}
.sc{position:absolute;z-index:1;left:62px;top:${a.st || 268}px;font:400 ${a.s || 128}px/1.2 Kaushan;white-space:nowrap;text-shadow:5px 6px 0 #0b0705}.sc svg{position:absolute;left:0;bottom:16px;width:calc(100% + 44px);height:34px;z-index:-1;overflow:visible}
.sub{position:absolute;left:59px;top:442px;font:600 ${a.sb || 24}px/1.25 Mont;letter-spacing:${a.ls || 5}px;text-transform:uppercase;white-space:nowrap}
.ln{position:absolute;left:699px;top:52px;width:4px;height:248px;background:#F1832F}.f{position:absolute;left:724px;width:330px;display:flex;align-items:center;gap:20px;height:60px;font:600 22px/27px Mont;text-transform:uppercase}.f svg{flex:none}
.g{position:absolute;left:40px;top:499px;width:651px;height:547px;border:5px solid #F1832F;border-radius:36px;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.45)}
.selo{position:absolute;left:58px;top:504px;background:#fff;color:#111;border-radius:22px;padding:0 16px;font:800 22px/38px Mont;text-transform:uppercase}.pr{position:absolute;left:58px;top:553px;background:#F1832F;border-radius:36px;padding:0 25px;font:900 43px/71px Mont;letter-spacing:-.5px}
.d{position:absolute;left:722px;width:321px;height:201px;border:5px solid #F1832F;border-radius:26px;box-shadow:0 12px 26px rgba(0,0,0,.45)}.di{width:311px;height:191px;border-radius:21px}.d span{position:absolute;left:50%;bottom:-19px;transform:translateX(-50%);background:#F1832F;color:#120a04;border-radius:19px;padding:0 17px;font:800 19px/38px Mont;text-transform:uppercase;white-space:nowrap}
.b{position:absolute;top:1084px;width:166px;text-align:center;font:600 18.500px/24px Mont;text-transform:uppercase}.b svg{display:block;margin:0 auto 18px}.v{position:absolute;top:1085px;width:3px;height:141px;background:#F1832F}
.fr{position:absolute;right:46px;top:1096px;text-align:right;font:400 58px/1.32 Kaushan;transform:rotate(-7deg);transform-origin:100% 50%;white-space:nowrap}.fr b{display:block;font-weight:400;font-size:74px;line-height:1.05;color:#F6A04B}
.pt{position:absolute;left:0;top:0}.pe{position:absolute;left:0;right:0;bottom:0;height:62px;background:rgba(6,4,2,.72);text-align:center;font:600 24px/60px Mont}</style>
${fundo}<i></i><img class="logo" src="${uri(path.join(RAIZ, 'site/loja/logo-escuro.svg'))}"><div class="imp">IMPRESSÕES</div>
<h1>${pal(a.titulo)}</h1><div class="sc">${a.script}<svg viewBox="0 0 500 34" preserveAspectRatio="none"><path d="M0 24C120 25 300 21 488 8" fill="none" stroke="#F1832F" stroke-width="15" stroke-linecap="round"/></svg></div><div class="sub">${pal(a.sub)}</div>
<div class="ln"></div>${a.itens.map(([i, t], k) => `<div class="f" style="top:${56 + k * 86}px">${ic(i, 56)}<div>${pal(t)}</div></div>`).join('')}
<div class="g" style="${a.foto ? corte(a.foto, 641, 537) : 'background:' + (a.cena || CLARO)}">${grande}</div><div class="selo">${a.selo}</div>${a.preco ? `<div class="pr">${a.preco}</div>` : ''}${det}
<svg class="pt" width="1080" height="1350"><path d="M4 1272C330 1262 640 1222 1080 1152" fill="none" stroke="#F1832F" stroke-width="7" stroke-linecap="round" stroke-dasharray="0.100 11"/></svg>
${a.base.map(([i, t], k) => `<div class="b" style="left:${43 + k * 196}px">${ic(i, 58, 1.3)}${pal(t)}</div>`).join('')}<div class="v" style="left:223px"></div><div class="v" style="left:419px"></div>
<div class="fr">${a.frase[0]}<b>${a.frase[1]}</b></div><div class="pe">${a.rodape || 'loja3don.com.br &nbsp;•&nbsp; WhatsApp (33) 99703-2346 &nbsp;•&nbsp; Enviamos para todo o Brasil'}</div>`;
}
(async () => {
  const artes = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).artes.filter((a) => !process.argv[3] || a.id === process.argv[3]);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const a of artes) { await p.setContent(html(a)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    const sai = await p.evaluate(() => [...document.querySelectorAll('h1,.sc,.sub,.f div,.d span,.b,.fr')].filter((e) => { const r = e.getBoundingClientRect(); return r.right > 1079 || r.left < 0 || ((e.matches('h1,.sc,.sub')) && r.right > 694); }).map((e) => e.className + ':' + e.textContent.trim().slice(0, 30)));
    await p.screenshot({ path: path.join(RAIZ, 'instagram/midia', a.id + '.jpg'), type: 'jpeg', quality: 93 }); console.log(a.id, sai.length ? 'PASSA DA MARGEM: ' + sai.join(' | ') : 'ok'); }
  await b.close();
})();
