import sys
from premium import *
A = '/mnt/user-data/attachments/86e24c64-323f-51c9-806a-298b31474566'
O = 'premium'
def src(n): return Image.open(f'{IMG}/{n}.jpg').convert('RGB')
only = sys.argv[1:]
def want(k): return not only or k in only

if want('lum'):
    P = f'{IMG}/luminarias-natal.jpg'
    premium(f'{O}/luminarias.jpg', top='Luminárias', script='de Natal', sub='Luz e encanto na sua ceia',
        features=[('star', 'Impressão de alta qualidade'), ('snow', 'Para vela LED'), ('gift', 'Ideal para presente')],
        details=[dict(img=pcrop(P, (0, .05, .34, .75)), focus=(.5, .25), label='Noel com árvore'), dict(img=pcrop(P, (.33, 0, .67, .7)), focus=(.5, .3), label='Gnomo estrelado'),
                 dict(img=pcrop(P, (.66, .05, 1, .75)), focus=(.5, .25), label='Noel com estrela')],
        benefits=[('truck', 'Frete grátis em Teófilo Otoni'), ('cart', 'Compre pelo site'), ('gift', 'Kit com 3 peças')],
        tagline=('Ilumine o seu', 'Natal!'), product=cutout(f'{IMG}/luminarias-natal.jpg'), price='R$ 79,90', tag='Novo', seed=3)

if want('tro'):
    t = enhance(Image.open(f'{A}/83335c81-image.jpg'), clahe=1.5, bright=1.04)
    premium(f'{O}/trofeus.jpg', top='Troféus', script='Personalizados', sub='Sua marca em cada homenagem',
        features=[('trophy', 'Para empresas e eventos'), ('diamond', 'Arte exclusiva'), ('eye', 'Você aprova antes de imprimir')],
        details=[dict(img=t, box=(.20, .25, .45, .42), label='Arte em relevo'), dict(img=t, box=(.17, .58, .52, .72), label='Nome na plaqueta'),
                 dict(img=t, box=(.60, .27, 1.0, .62), label='Acabamento')],
        benefits=[('tag', 'Sua logo e suas cores'), ('users', 'Qualquer quantidade'), ('cart', 'Peça pelo site')],
        tagline=('Reconheça', 'quem faz!'), photo=t, photo_focus=(.5, .45), tag='Entregue esta semana', seed=5)

if want('arv'):
    P = f'{IMG}/arvores-espiral.jpg'
    premium(f'{O}/arvores.jpg', top='Árvores', script='Espiral', sub='Kit com 3 cores para o seu Natal',
        features=[('star', 'Impressão de alta qualidade'), ('diamond', 'Design moderno'), ('gift', 'Ideal para presente')],
        details=[dict(img=pcrop(P, (0, 0, .34, .62)), focus=(.5, .3), label='Verde'), dict(img=pcrop(P, (.33, 0, .67, .62)), focus=(.5, .3), label='Branca'),
                 dict(img=pcrop(P, (.66, 0, 1, .62)), focus=(.5, .3), label='Vermelha')],
        benefits=[('truck', 'Frete grátis em Teófilo Otoni'), ('cart', 'Compre pelo site'), ('star', 'Estrela no topo')],
        tagline=('Decore com', 'charme!'), product=cutout(P), price='R$ 49,90', tag='Mais pedido', seed=7)

if want('pan'):
    P = f'{IMG}/porta-panetone.jpg'
    premium(f'{O}/porta_panetone.jpg', top='Porta', script='Panetone', sub='O Papai Noel chegou na sua ceia',
        features=[('star', 'Impressão de alta qualidade'), ('heart', 'Faz sucesso na mesa'), ('gift', 'Ideal para presente')],
        details=[dict(img=pcrop(P, (0, .55, .6, 1)), label='Cinto do Noel'), dict(img=pcrop(P, (.5, 0, 1, .45)), label='Cabe o panetone'),
                 dict(img=pcrop(P, (0, .3, .6, .65)), label='Detalhes em relevo')],
        benefits=[('truck', 'Frete grátis em Teófilo Otoni'), ('cart', 'Compre pelo site'), ('snow', 'Decoração de Natal')],
        tagline=('Ceia com', 'estilo!'), product=cutout(P), price='R$ 49,90', seed=9)

if want('bon'):
    P = f'{IMG}/boneco-neve.jpg'
    premium(f'{O}/boneco_neve.jpg', top='Boneco de Neve', script='Rabugento', sub='O Natal com muito bom humor',
        features=[('star', 'Impressão de alta qualidade'), ('heart', 'Personalidade de sobra'), ('gift', 'Ideal para presente')],
        details=[dict(img=pcrop(P, (.15, .2, .85, .52)), label='Cara de bravo'), dict(img=pcrop(P, (.05, .4, .65, .8)), label='Cachecol vermelho'),
                 dict(img=pcrop(P, (.05, 0, .95, .3)), label='Cartola')],
        benefits=[('truck', 'Frete grátis em Teófilo Otoni'), ('cart', 'Compre pelo site'), ('snow', 'Decoração de Natal')],
        tagline=('Natal com', 'humor!'), product=cutout(P), price='R$ 59,90', seed=11)

if want('pec'):
    P = f'{IMG}/desenho-3d.jpg'
    premium(f'{O}/peca_seu_jeito.jpg', top='Peça do', script='seu jeito', sub='Tem uma ideia? A gente imprime',
        features=[('chat', 'Orçamento sem compromisso'), ('diamond', 'Projeto exclusivo'), ('eye', 'Você aprova antes')],
        details=[dict(num='1', text='Mande a foto ou o desenho'), dict(num='2', text='Receba valor e prazo no WhatsApp'),
                 dict(num='3', text='A gente imprime e entrega')],
        benefits=[('heart', 'Presentes com significado'), ('users', 'Brindes para empresas'), ('wrench', 'Peças para casa')],
        tagline=('Sua ideia', 'em 3D!'), product=cutout(P), tag='Novo no site', seed=13)

if want('bot'):
    o = enhance(Image.open(f'{A}/2dfa7574-image.png'), denoise=5, clahe=1.3, bright=1.07)
    w = enhance(Image.open(f'{A}/2b343dd0-image.jpg'), denoise=6, clahe=1.8, bright=1.1)
    premium(f'{O}/bottons.jpg', top='Bottons', script='Personalizados', sub='Sua marca em qualquer quantidade',
        features=[('tag', 'Com a sua logo'), ('diamond', 'Nas suas cores'), ('users', 'Para eventos e equipes')],
        details=[dict(img=o, box=(.42, .12, .62, .48), label='Relevo da logo'), dict(img=w, box=(0, .45, .85, .82), label='Embalados'),
                 dict(img=o, box=(.3, .55, .55, .85), label='Duas cores')],
        benefits=[('chat', 'Orçamento sem compromisso'), ('users', 'Brinde para empresas'), ('cart', 'Peça pelo site')],
        tagline=('Sua marca', 'em destaque!'), photo=o.crop((230, 0, 1130, 900)), tag='Pedido da semana', seed=15)

if want('gas'):
    g = enhance(Image.open(f'{A}/0e7400f7-image.png'), clahe=1.2)
    premium(f'{O}/suporte_lata.jpg', top='Suporte para', script='Lata de Gás', sub='Firmeza na hora da carga',
        features=[('wrench', 'Para técnico de refrigeração'), ('check', 'Lata firme na balança'), ('diamond', 'Várias cores')],
        details=[dict(img=g, box=(.06, .6, .34, .95), label='Rasgo p/ mangueira'), dict(img=g, box=(.48, .5, .72, .85), label='Várias cores'),
                 dict(img=g, box=(.68, .55, .92, .9), label='Encaixe justo')],
        benefits=[('check', 'Feito na medida da lata'), ('star', 'Material resistente'), ('cart', 'Peça pelo site')],
        tagline=('Carga sem', 'tombos!'), photo=g, photo_focus=(.5, .7), seed=17)

if want('mot'):
    m = Image.open(f'{A}/38c23212-image.jpg').convert('RGB'); m = m.crop((0, 100, m.width, m.height))
    premium(f'{O}/placas_homenagem.jpg', top='Placas de', script='Homenagem', sub='Você vê o projeto antes de imprimir',
        features=[('trophy', 'Para empresas e equipes'), ('tag', 'Logo e cores da marca'), ('eye', 'Projeto 3D para aprovar')],
        details=[dict(img=m, box=(0, 0, .33, .8), label='Versão vermelha'), dict(img=m, box=(.67, 0, 1, .8), label='Versão branca'),
                 dict(img=m, box=(.34, .35, .5, .8), label='Moto recortada')],
        benefits=[('users', 'Nome de cada homenageado'), ('star', 'Base preta com encaixe'), ('cart', 'Peça pelo site')],
        tagline=('Valorize', 'sua equipe!'), photo=(lambda sl: (lambda cv: (cv.paste(sl, ((cv.width - sl.width) // 2, (cv.height - sl.height) // 2 + 20)), cv)[1])(Image.new('RGB', (int(sl.height * 1.25 * 650 / 565), int(sl.height * 1.25)), sl.getpixel((5, 5)))))(m.crop((int(m.width * .335), 0, int(m.width * .665), int(m.height * .82)))), tag='Projeto em aprovação', seed=19)
