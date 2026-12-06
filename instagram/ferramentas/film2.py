"""Reel 'tour do site': toques reais em cada função, relógio virtual (rAF, setTimeout e animações CSS)."""
import asyncio, os, sys, math
from playwright.async_api import async_playwright
SP = '/tmp/claude-0/-home-claude/86e24c64-323f-51c9-806a-298b31474566/scratchpad'
SITE = f'{SP}/site3'; OUT = f'{SP}/reel_site/frames2'; FONTS = f'{SP}/reel_site/fonts'
FPS = 30; W, H, DPR = 360, 640, 2.3; TOTAL = 34.0
CSS_FONTS = """@font-face{font-family:'Outfit';src:url(https://fonts.local/Outfit.ttf) format('truetype');font-weight:100 900;}
@font-face{font-family:'Figtree';src:url(https://fonts.local/Figtree.ttf) format('truetype');font-weight:300 900;}
@font-face{font-family:'JetBrains Mono';src:url(https://fonts.local/JetBrainsMono.ttf) format('truetype');font-weight:100 800;}
@font-face{font-family:'MontX';src:url(https://fonts.local/MontX.ttf) format('truetype');}"""
FONT_FILES = {'Outfit.ttf': f'{FONTS}/Outfit.ttf', 'Figtree.ttf': f'{FONTS}/Figtree%5Bwght%5D.ttf', 'JetBrainsMono.ttf': f'{FONTS}/JetBrainsMono%5Bwght%5D.ttf',
              'MontX.ttf': f'{SP}/trofeu/fonts/Montserrat-ExtraBold.ttf'}
INIT = """(()=>{let now=0,q=[],tq=[],tid=1;const P=performance;P.now=()=>now;
window.requestAnimationFrame=cb=>{q.push(cb);return q.length};window.cancelAnimationFrame=()=>{};
const rst=window.setTimeout.bind(window);window.__realTimeout=rst;
window.setTimeout=(fn,d,...a)=>{const id=tid++;tq.push({id,t:now+(+d||0),fn:typeof fn==='function'?()=>fn(...a):()=>{}});return id};
window.clearTimeout=id=>{tq=tq.filter(x=>x.id!==id)};
window.open=()=>null;
window.__step=dt=>{now+=dt;const due=tq.filter(x=>x.t<=now);tq=tq.filter(x=>x.t>now);due.forEach(x=>{try{x.fn()}catch(e){}});
 if(document.getAnimations)document.getAnimations().forEach(a=>{try{if(!a.__v){a.__v=1;a.pause();a.currentTime=0}else{a.currentTime=(a.currentTime||0)+dt}}catch(e){}});
 const c=q;q=[];c.forEach(f=>{try{f(now)}catch(e){console.error(e)}})};
window.__now=()=>now;})();"""
OVERLAY = """(()=>{const s=document.createElement('style');s.textContent=`
html,body{scroll-behavior:auto!important}.rv{opacity:1!important;transform:none!important}
#ov{position:fixed;inset:0;z-index:2147483647;pointer-events:none;font-family:MontX,Outfit,sans-serif}
#cap{position:absolute;left:14px;right:14px;top:70px;text-align:center;opacity:0}
#cap b{display:inline;background:#F1832F;color:#fff;font-weight:800;font-size:21px;line-height:1.45;padding:4px 10px;
 -webkit-box-decoration-break:clone;box-decoration-break:clone;border-radius:8px;box-shadow:0 8px 22px rgba(0,0,0,.28)}
#tap{position:absolute;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;border:3px solid #fff;background:rgba(241,131,47,.55);
 box-shadow:0 0 0 2px rgba(241,131,47,.9),0 6px 18px rgba(0,0,0,.35);opacity:0}`;document.head.appendChild(s);
const o=document.createElement('div');o.id='ov';o.innerHTML='<div id=cap style=display:none><b></b></div><div id=tap></div>';document.body.appendChild(o)})();"""
CAPS = [(0, 3.4, 'Tudo impresso em 3D aqui em Teófilo Otoni'), (3.4, 6.4, 'Coleção de Natal com pronta entrega'),
        (6.4, 9.6, 'Filtre por categoria'), (9.6, 12.8, 'Veja a vitrine na cor que quiser'),
        (12.8, 15.6, 'Toque e veja detalhes e preço'), (15.6, 17.6, 'Adicione ao carrinho'),
        (17.6, 23.2, 'Retire na loja ou receba com frete grátis'), (23.2, 25.4, 'Finalize o pedido pelo WhatsApp'),
        (25.4, 31.2, 'Peça do seu jeito: mande a foto da sua ideia'), (31.2, 34.0, 'Tire suas dúvidas no site')]
# toques: (tempo, seletor, clicar?)
TAPS = [(7.0, '[data-f="natal"]', True), (8.5, '[data-f="todos"]', True),
        (10.0, '.spool[data-c="#F1832F"]', True), (11.3, '.spool[data-c="#3FB58A"]', True), (12.5, '#tintReset', True),
        (13.3, '#shelf [data-open]', True), (15.9, '#mAdd', True), (17.9, '#openCart', True),
        (19.4, '[data-recv="entrega"]', True), (20.1, '#cep', False), (23.7, '#checkout', True), (25.1, '#scrim', True),
        (26.9, '[data-who="Para presentear"]', True), (27.7, 'label[for="cFile"], #cFileText', False), (29.0, '#cMsg', False),
        (30.6, '#cSend', False), (32.3, '#ajuda details:nth-of-type(3) summary', True)]
TYPE = [(20.3, 21.7, '#cep', '39800000'), (29.2, 30.4, '#cMsg', 'Quero o desenho do meu filho em 3D!')]
FILE_AT = 28.0
KF = [(0, 'top'), (2.8, 'top'), (3.7, '#natal'), (5.9, '#natal'), (6.7, '#loja|tabs'), (25.3, '#loja|tabs'),
      (26.3, '#personalizado'), (26.6, '#personalizado'), (27.5, '#customForm|form'), (31.0, '#customForm|form'), (31.8, '#ajuda'), (99, '#ajuda')]

async def main():
    os.makedirs(OUT, exist_ok=True)
    only = [float(x) for x in sys.argv[1:]]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=DPR, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        async def route(r):
            u = r.request.url
            if 'cdnjs.cloudflare.com' in u and 'three' in u: return await r.fulfill(path=f'{SP}/npm3/node_modules/three/build/three.min.js', content_type='application/javascript')
            if 'fonts.googleapis.com' in u: return await r.fulfill(body=CSS_FONTS, content_type='text/css')
            if 'fonts.local' in u: return await r.fulfill(path=FONT_FILES[u.rsplit('/', 1)[1]], content_type='font/ttf')
            if u.startswith('https://loja3don.local/'):
                fp = f"{SITE}/{u.split('loja3don.local/', 1)[1].split('?')[0].split('#')[0] or 'index.html'}"
                return await r.fulfill(path=fp) if os.path.exists(fp) else await r.fulfill(status=404, body='')
            return await r.abort()
        await pg.route('**/*', route); await pg.add_init_script(INIT)
        await pg.goto('https://loja3don.local/', wait_until='load'); await pg.evaluate("document.fonts.ready")
        for _ in range(40): await pg.evaluate("window.__step(16.7)")
        await pg.evaluate(OVERLAY); await pg.wait_for_timeout(300)
        await pg.evaluate("""(KF)=>{const ease=x=>.5-.5*Math.cos(Math.PI*Math.max(0,Math.min(1,x)));
          const Y=s=>{if(s==='top')return 0;const [sel,m]=s.split('|');let e=document.querySelector(sel);
            if(m==='tabs'){e=document.querySelector('[data-f="todos"]');return Math.max(0,e.getBoundingClientRect().top+scrollY-150)}
            if(m==='form'){return Math.max(0,document.querySelector('[data-who]').getBoundingClientRect().top+scrollY-130)}
            return Math.max(0,e.getBoundingClientRect().top+scrollY-56)};
          window.__yat=t=>{for(let i=0;i<KF.length-1;i++){const [t0,a]=KF[i],[t1,b]=KF[i+1];if(t>=t0&&t<t1){if(a===b)return Y(a);return Y(a)+(Y(b)-Y(a))*ease((t-t0)/(t1-t0))}}return Y(KF[KF.length-1][1])};
          window.__tap=(sel,click)=>{const e=document.querySelector(sel);if(!e)return 'missing '+sel;const r=e.getBoundingClientRect();
            window.__tp={x:r.left+r.width/2,y:r.top+r.height/2,t:window.__now()};if(click)e.click();if(!click&&e.focus)e.focus({preventScroll:true});return 'ok'};
          window.__ui=(cap,ca)=>{const c=document.querySelector('#cap');c.querySelector('b').textContent=cap;c.style.opacity=ca;
            const tp=document.querySelector('#tap');if(window.__tp){const k=(window.__now()-window.__tp.t)/650;
              if(k>=0&&k<1){tp.style.left=__tp.x+'px';tp.style.top=__tp.y+'px';tp.style.opacity=k<.15?k/.15:1-(k-.15)/.85;tp.style.transform=`scale(${.7+k*.7})`}else tp.style.opacity=0}}}""", KF)
        n = int(TOTAL * FPS); ti = 0; typed = {}
        for i in range(n):
            t = i / FPS
            while ti < len(TAPS) and TAPS[ti][0] <= t:
                r = await pg.evaluate("([s,c])=>window.__tap(s,c)", [TAPS[ti][1], TAPS[ti][2]])
                if r != 'ok': print('tap', TAPS[ti], r)
                ti += 1
            if abs(t - FILE_AT) < .5 / FPS:
                await pg.set_input_files('#cFile', f'{SP}/site3/img/desenho-3d.jpg')
            for (a, z, sel, txt) in TYPE:
                if a <= t <= z + .05:
                    k = min(len(txt), int(len(txt) * (t - a) / (z - a)) + 1)
                    if typed.get(sel) != k:
                        typed[sel] = k
                        await pg.evaluate("([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [sel, txt[:k]])
            if 14.0 <= t <= 15.4:
                k = (t - 14.0) / 1.4; k = .5 - .5 * math.cos(math.pi * k)
                await pg.evaluate("(k)=>{const c=document.querySelector('.modal-card');c.scrollTop=(c.scrollHeight-c.clientHeight)*k}", k)
            cap, ca = '', 0
            for (a0, z0, txt) in CAPS:
                if a0 <= t < z0:
                    cap = txt; ca = max(0, min(1, (t - a0 - .1) / .3, (z0 - t) / .2 if z0 < TOTAL else 1)); break
            await pg.evaluate("([t,cap,ca])=>{if(!document.querySelector('#drawer.on,#modal.on'))window.scrollTo(0,window.__yat(t));window.dispatchEvent(new Event('scroll'));window.__step(1000/30);window.__ui(cap,ca)}", [t, cap, ca])
            if only and not any(abs(t - o) < .5 / FPS for o in only): continue
            await pg.screenshot(path=f'{OUT}/f{i:04d}.jpg', type='jpeg', quality=92)
        await b.close()
if __name__ == '__main__': asyncio.run(main())
