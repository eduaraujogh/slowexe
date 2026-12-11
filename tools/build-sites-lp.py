# -*- coding: utf-8 -*-
"""
Monta site.html (no ar em slowexe.com/site), a landing page de venda de sites (para campanhas). Rode pelo tools/build.py.

O conteúdo próprio da página fica em tools/sites-lp/conteudo.html. A casca (cabeça, símbolos, topo,
rodapé) e os blocos repetidos (clientes, como funciona, depoimentos) vêm das páginas do site, então
uma mudança nelas chega aqui no próximo build. A página não entra no menu do site: é para anúncio.
"""
import html, io, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ler = lambda p: io.open(os.path.join(RAIZ, p), encoding='utf-8').read()

# os sites da vitrine: arquivo em assets/sites/<slug>-desk(-520).webp, nome, ramo (pt, en)
SITES = [
    ('vesta', 'Vesta', 'Estúdio de interiores', 'Interior design studio'),
    ('video:meuestudio', 'Meu Estúdio IA', 'Plataforma de agentes de conteúdo', 'Content agents platform'),
    ('vertice', 'Vértice', 'Advocacia', 'Law firm'),
    ('toca', 'Toca', 'Clínica veterinária', 'Veterinary clinic'),
    ('alva', 'Alva', 'Clínica odontológica', 'Dental clinic'),
    ('atrio', 'Átrio', 'Arquitetura', 'Architecture'),
    ('set-arena', 'Set Arena', 'Arena de padel', 'Padel arena'),
    ('salvia', 'Sálvia', 'Clínica de estética', 'Aesthetics clinic'),
    ('albuquerque', 'Albuquerque Hartmann', 'Advocacia empresarial', 'Corporate law'),
]

# a grade "Alguns sites que desenhamos": 8 sites em imagem (4 colunas). Meu Estúdio IA entra no lugar da Set Arena
# (pedido do Eduardo em 11/12); na esteira de cima ficam os dois. A imagem do Meu Estúdio vem da página salva dele.
TROCA = {'set-arena': ('meuestudio', 'Meu Estúdio IA', 'Plataforma de agentes de conteúdo', 'Content agents platform')}
GRADE = [TROCA.get(x[0], x) for x in SITES if not x[0].startswith('video:')]


def imagem(slug, sizes, carregar='lazy'):
    return ('<img src="assets/sites/{s}-desk.webp" srcset="assets/sites/{s}-desk-520.webp 520w, assets/sites/{s}-desk.webp 760w" '
            'sizes="{z}" alt="" loading="{c}" fetchpriority="low" decoding="async">').format(s=slug, z=sizes, c=carregar)


def janela(slug, sizes, carregar='lazy'):
    if slug.startswith('video:'):   # site de cliente gravado em vídeo (o mesmo da home): toca só com a vitrine na tela
        v = slug[6:]
        miolo = ('<video src="assets/videos/{v}-desk.mp4" poster="assets/videos/{v}-desk-poster.webp" '
                 'muted loop playsinline preload="none"></video>').format(v=v)
        return ('<div class="sv-navegador"><span class="sv-barra"><i></i><i></i><i></i></span>'
                '<div class="sv-janela lp-video">%s</div></div>') % miolo
    return ('<div class="sv-navegador"><span class="sv-barra"><i></i><i></i><i></i></span>'
            '<div class="sv-janela">%s</div></div>') % imagem(slug, sizes, carregar)


def faixa():
    return ''.join('<li><figure>%s<figcaption class="vidro"><span class="vidro-cliente">%s</span>'
                   '<span class="vidro-tipo" data-en="%s">%s</span></figcaption></figure></li>'
                   % (janela(s, '(max-width: 860px) 60vw, 26vw', 'eager' if i < 2 else 'lazy'), n, html.escape(en), pt)
                   for i, (s, n, pt, en) in enumerate(SITES))


def grade():
    return ''.join('<li class="lp-site" data-revela><div class="lp-site-midia">%s</div>'
                   '<p class="lp-site-info"><b>%s</b> <span data-en="%s">%s</span></p></li>'
                   % (janela(s, '(max-width: 1100px) 40vw, 19vw'), n, html.escape(en), pt) for s, n, pt, en in GRADE)


def simbolo(base, ident, extra=''):
    """o símbolo vivo da página-base, com ids próprios (cada uso precisa de clipPath e mask únicos)"""
    m = re.search(r'<span class="com-r"><svg class="simbolo-vivo[^"]*".*?</svg><span class="r" aria-hidden="true">®</span></span>', base, re.S)
    s = m.group(0)
    s = re.sub(r'sv-(base|furo)-[\w-]+', lambda x: 'sv-%s-%s' % (x.group(1), ident), s)
    s = re.sub(r'class="simbolo-vivo[^"]*"', 'class="simbolo-vivo%s"' % (' ' + extra if extra else ''), s, count=1)
    return s


def bloco(pagina, abre):
    """a <section> inteira que começa com `abre`"""
    s = ler(pagina)
    i = s.index(abre)
    return s[i:s.index('</section>', i) + len('</section>')]


def main():
    base = ler('servicos.html')
    cabeca = base[:base.index('<div class="pagina">')]
    cabeca = cabeca.replace('<html lang="pt-BR" data-lang="pt">', '<html lang="pt-BR" data-lang="pt" class="lp">')
    cabeca = cabeca.replace('</head>', '<link rel="stylesheet" href="assets/sites.css">\n</head>')
    topo = base[base.index('<div class="pagina">'):base.index('<nav class="pilula"')]
    topo = topo.replace('<a class="contato-topo linha-link" href="contato.html"><span data-en="Start a project">Vamos começar</span>',
                        '<a class="contato-topo linha-link" href="#orcamento"><span data-en="Get a quote">Pedir orçamento</span>')
    pilula = ('<nav class="pilula" aria-label="Nesta página" data-en-label="On this page">\n'
              '  <span class="pilula-marca" aria-hidden="true"></span>\n'
              '  <a href="#trabalhos" data-en="Work">Trabalhos</a>\n'
              '  <a href="#duvidas" data-en="FAQ">Dúvidas</a>\n'
              '  <a href="#orcamento" class="ativo" data-en="Get a quote">Orçamento</a>\n'
              '</nav>\n\n')
    rodape = base[base.index('</main>\n</div>') + len('</main>\n</div>'):].lstrip('\n')

    estrela = '<svg class="estrela" viewBox="0 0 72.8 73.6" aria-hidden="true"><use href="#estrela"/></svg>'
    etapas = bloco('contato.html', '<section class="etapas"').replace('<section class="etapas"', '<section class="etapas" id="processo"')
    for velho, novo in [
        ('data-en="How it&lt;br&gt;works">', 'data-en="How&lt;br&gt;it works">'),
        ('data-en="From the first message to launch, and beyond.">Do primeiro contato ao lançamento, e depois dele.',
         'data-en="From the first conversation to the website live on your domain.">Da primeira conversa ao site no ar no seu domínio.'),
        ('<h3 data-en="Discovery session">Sessão de descoberta</h3>\n        <p data-en="We book a time to discuss your project.">A gente marca um horário para discutir o seu projeto.</p>',
         '<h3 data-en="Conversation">Conversa</h3>\n        <p data-en="A quick call to understand the company, the audience and what the website needs to achieve.">Uma conversa rápida para entender a empresa, o público e o que o site precisa alcançar.</p>'),
        ('<h3 data-en="Custom proposal">Proposta personalizada</h3>\n        <p data-en="Explore the solutions we offer to reach your goals.">Explore as soluções que oferecemos para alcançar seus objetivos.</p>',
         '<h3 data-en="Proposal">Proposta</h3>\n        <p data-en="Scope, deadline and price set in writing before we start.">Escopo, prazo e valor fechados por escrito antes de começar.</p>'),
        ('<h3 data-en="Project launch">Lançamento do projeto</h3>\n        <p data-en="Start with a team aligned to your goals.">Comece com uma equipe alinhada aos seus objetivos.</p>',
         '<h3 data-en="Design and build">Design e desenvolvimento</h3>\n        <p data-en="You approve the layout and follow every stage until the website is ready.">Você aprova o layout e acompanha cada etapa até o site ficar pronto.</p>'),
        ('<h3 data-en="Ongoing collaboration">Colaboração contínua</h3>\n        <p data-en="Grow your project even after launch, with our support.">Faça seu projeto crescer mesmo após o lançamento, com nosso suporte.</p>',
         '<h3 data-en="Live">No ar</h3>\n        <p data-en="We publish it on your domain, ready for Google and for your campaigns.">Publicamos no seu domínio, pronto para o Google e para as suas campanhas.</p>'),
    ]:
        if velho not in etapas:
            raise SystemExit('build-sites-lp: o texto de "Como funciona" mudou no contato.html: ' + velho[:60])
        etapas = etapas.replace(velho, novo)

    corpo = ler('tools/sites-lp/conteudo.html')
    corpo = corpo.replace('@@FAIXA@@', faixa()).replace('@@GRADE@@', grade()).replace('@@ESTRELA@@', estrela)
    # faixa de clientes em uma cor: marca que tem versão própria para uso monocromático entra com ela
    # (SBA e Fense: o símbolo em linhas, tirado dos cases), nunca o símbolo colorido chapado de preto
    clientes = bloco('index.html', '<section class="clientes"')
    for velho, novo in [('assets/clientes/sba.png" alt="Grupo SBA" style="--h: 38px"', 'assets/clientes/sba-linha.png" alt="Grupo SBA" style="--h: 38px"'),
                        ('assets/clientes/sba.png" alt="" style="--h: 38px"', 'assets/clientes/sba-linha.png" alt="" style="--h: 38px"'),
                        ('assets/clientes/fense.png" alt="Fense Seguros" style="--h: 30px"', 'assets/clientes/fense-linha.png" alt="Fense Seguros" style="--h: 34px"'),
                        ('assets/clientes/fense.png" alt="" style="--h: 30px"', 'assets/clientes/fense-linha.png" alt="" style="--h: 34px"')]:
        if velho not in clientes:
            raise SystemExit('build-sites-lp: a faixa de clientes mudou no index.html: ' + velho)
        clientes = clientes.replace(velho, novo)
    corpo = corpo.replace('@@CLIENTES@@', clientes)
    corpo = corpo.replace('@@DEPOIMENTOS@@', bloco('index.html', '<section class="depoimentos"'))
    corpo = corpo.replace('@@ETAPAS@@', etapas)
    corpo = re.sub(r'@@SIMBOLO:([\w-]+)(?: ([\w-]+))?@@', lambda m: simbolo(base, m.group(1), m.group(2) or ''), corpo)
    if '@@' in corpo:
        raise SystemExit('build-sites-lp: marcador sem substituir: ' + corpo[corpo.index('@@'):][:40])

    pagina = cabeca + topo + pilula + corpo + '\n</div>\n\n' + rodape
    pagina = pagina.replace('<script src="assets/novo.js', '<script src="assets/sites.js" defer></script>\n<script src="assets/novo.js')
    io.open(os.path.join(RAIZ, 'site.html'), 'w', encoding='utf-8', newline='\n').write(pagina)
    print('site.html montada (%d sites na vitrine)' % len(SITES))


if __name__ == '__main__':
    main()
