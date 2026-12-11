# -*- coding: utf-8 -*-
"""
SEO do site novo: cabeçalho de busca e compartilhamento de cada página, sitemap.xml,
robots.txt e llms.txt.

    python3 tools/seo.py        (roda da raiz do repo; o tools/build.py chama este passo)

O que entra em cada página, entre <!-- seo:inicio --> e <!-- seo:fim -->:
title, description, canonical, Open Graph, Twitter, ícones, manifest, theme-color
e os dados estruturados (JSON-LD). O endereço do site vem só de tools/siteconfig.py.

Idempotente: rodar duas vezes dá o mesmo resultado. Página nova entra em PAGINAS abaixo.
Os títulos e as descrições vêm do site antigo (já ranqueados), ajustados onde o conteúdo mudou.
"""
import datetime, hashlib, html, io, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import siteconfig as cfg

URL = cfg.SITE_URL.rstrip('/')
OG_PADRAO = 'assets/icons/og-image.png'
TEMA = '#f3f2ef'   # --papel do site novo
DESC_ORG = ('Estúdio de design e tecnologia. Une estratégia, identidade, desenvolvimento '
            'e experiência digital para construir marcas e produtos.')

# página -> (título, descrição, tipo schema.org, nome curto para a trilha)
PAGINAS = {
    'index.html': ('Slowexe | Estúdio de design e tecnologia',
                   'A Slowexe é um estúdio de design e tecnologia. Unimos estratégia, identidade, desenvolvimento e experiência digital para construir marcas e produtos.',
                   'WebPage', None),
    'projetos.html': ('Projetos e cases de branding e design | Slowexe',
                      'Cases de branding, UI/UX e web da Slowexe: Artta, Grupo SBA, Sabores de Curitiba, Thalles Consultoria, Fense Seguros, Duo Garage, Golden Vibes e outros.',
                      'CollectionPage', 'Projetos'),
    'servicos.html': ('Serviços de branding, sites e UI/UX | Slowexe',
                      'Branding, rebranding, sites e produtos digitais (UI/UX). Conheça os serviços da Slowexe e o processo por trás de cada entrega.',
                      'CollectionPage', 'Serviços'),
    'contato.html': ('Contato e orçamento de projeto | Slowexe',
                     'Conte sobre o seu projeto e receba retorno em até 24 horas. Fale com o estúdio Slowexe.',
                     'ContactPage', 'Contato'),
    'site.html': ('Criação de sites para empresas | Slowexe',
                   'Sites institucionais e landing pages sob medida, rápidos no celular e prontos para o Google. Peça um orçamento para a Slowexe.',
                   'WebPage', 'Sites'),
    'privacidade.html': ('Política de Privacidade | Slowexe',
                         'Como a Slowexe trata os dados de quem visita o site: o que coletamos, por que, com quem compartilhamos e como exercer seus direitos pela LGPD.',
                         'WebPage', 'Política de Privacidade'),
}

# cases: slug -> (nome, título, descrição)
CASES = {
    'artta': ('Artta', 'Artta: case de branding e UX/UI | Slowexe', 'Artta, mercado financeiro · branding e ux/ui. Um projeto de design de ponta a ponta: a marca e o manual que organiza o seu uso.'),
    'bioerde': ('Bioerde', 'Bioerde: case de branding | Slowexe', 'Bioerde, agronegócio · branding. Identidade visual e tom de voz construídos para transmitir confiança, modernidade e compromisso com a sustentabilidade.'),
    'duo': ('Duo Garage', 'Duo Garage: case de identidade visual | Slowexe', 'Duo Garage, revenda de veículos · identidade visual. Identidade minimalista em preto e branco, apoiada no cinza para ganhar elegância.'),
    'fense': ('Fense Seguros', 'Fense Seguros: case de identidade visual | Slowexe', 'Fense Seguros, corretora de seguros · identidade visual. Em vez do escudo inteiro, trabalhamos apenas a parte dele que forma o F de Fense.'),
    'four-pink': ('Four Pink', 'Four Pink: case de branding | Slowexe', 'Four Pink, moda · branding. Assumimos o rosa por inteiro, em vários tons, e criamos um sistema com três elementos: o coração.'),
    'golden-vibes': ('Golden Vibes', 'Golden Vibes: case de branding | Slowexe', 'Golden Vibes, semijoias · branding. Um logotipo de traço fluido e contemporâneo, com ligaduras desenhadas à mão, como as peças.'),
    'marozi': ('Marozi', 'Marozi: case de identidade visual | Slowexe', 'Marozi, moda · identidade visual. Um emblema geométrico construído a partir de triângulos sobrepostos, que forma uma pedra lapidada no centro.'),
    'riverside': ('Riverside', 'Riverside: case de identidade visual | Slowexe', 'Riverside, outdoor · identidade visual. A letra R, inicial do nome, carrega em seus traços a silhueta de um punho cerrado, o gesto da comemoração.'),
    'sabores': ('Sabores de Curitiba', 'Sabores de Curitiba: case de identidade visual | Slowexe', 'Sabores de Curitiba, gastronomia · identidade visual. O logotipo cresce em ondas, dando movimento ao design e sugerindo as sinapses despertadas pelo sabor.'),
    'sba': ('Grupo SBA', 'Grupo SBA: case de identidade visual | Slowexe', 'Grupo SBA, mercado financeiro · identidade visual. Criamos a marca do grupo e a levamos para dentro de casa: a identidade institucional.'),
    'thalles': ('Thalles Consultoria', 'Thalles Consultoria: case de identidade visual | Slowexe', 'Thalles Consultoria, consultoria financeira · identidade visual. Usando conceitos da Gestalt, transformamos o T inicial da marca em um isotipo.'),
}
for slug, (nome, tit, desc) in CASES.items():
    PAGINAS['projeto-%s.html' % slug] = (tit, desc, 'CreativeWork', nome)

SERVICOS = [('Branding', 'marca'), ('Rebranding', 'marca'), ('Sites', 'sites'), ('UI/UX e produto digital', 'produto')]


def v(rel):
    """rel?v=<hash>: o endereço muda quando o arquivo muda, e navegador, Google e redes não ficam com a versão velha"""
    with open(os.path.join(RAIZ, rel), 'rb') as f:
        return '%s?v=%s' % (rel, hashlib.md5(f.read()).hexdigest()[:8])


def url(pagina):
    return URL + '/' if pagina == 'index.html' else '%s/%s' % (URL, cfg.ENDERECO_LIMPO.get(pagina, pagina))


def og_imagem(pagina):
    m = re.match(r'projeto-(.+)\.html$', pagina)
    if m and os.path.exists(os.path.join(RAIZ, 'assets', 'og', 'projeto-%s.jpg' % m.group(1))):
        return 'assets/og/projeto-%s.jpg' % m.group(1)
    return OG_PADRAO


def trilha(pagina, nome):
    itens = [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': URL + '/'}]
    if pagina.startswith('projeto-'):
        itens.append({'@type': 'ListItem', 'position': 2, 'name': 'Projetos', 'item': url('projetos.html')})
    itens.append({'@type': 'ListItem', 'position': len(itens) + 1, 'name': nome, 'item': url(pagina)})
    return {'@type': 'BreadcrumbList', 'itemListElement': itens}


def perguntas(pagina):
    """pergunta e resposta de cada <details> da página (em português), para o FAQ estruturado"""
    s = io.open(os.path.join(RAIZ, pagina), encoding='utf-8').read()
    limpa = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    return [(limpa(q), limpa(r)) for q, r in
            re.findall(r'<details[^>]*><summary><(?:span|h3)[^>]*>(.*?)</(?:span|h3)>.*?</summary><p[^>]*>(.*?)</p></details>', s, re.S)]


def dados(pagina, titulo, desc, tipo, nome):
    org = {'@id': URL + '/#org'}
    site = {'@id': URL + '/#site'}
    if pagina == 'index.html':
        grafo = [
            {'@type': 'Organization', '@id': URL + '/#org', 'name': cfg.NOME, 'url': URL + '/',
             'logo': URL + '/assets/icons/icon-512.png', 'image': URL + '/' + OG_PADRAO,
             'description': DESC_ORG, 'email': 'hello@slowexe.com',
             'founder': {'@type': 'Person', 'name': cfg.AUTOR},
             'knowsAbout': ['Branding', 'Rebranding', 'Identidade visual', 'Sites', 'Web Design', 'UI/UX Design', 'Produto digital'],
             'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'email': 'hello@slowexe.com',
                              'url': url('contato.html'), 'availableLanguage': ['pt-BR', 'en']}},
            {'@type': 'WebSite', '@id': URL + '/#site', 'url': URL + '/', 'name': cfg.NOME,
             'description': DESC_ORG, 'inLanguage': 'pt-BR', 'publisher': org},
        ]
    else:
        principal = {'@type': tipo, 'url': url(pagina), 'name': titulo, 'description': desc,
                     'inLanguage': 'pt-BR', 'isPartOf': site}
        if tipo == 'CreativeWork':
            principal = {'@type': 'CreativeWork', 'name': nome, 'headline': titulo, 'description': desc,
                         'url': url(pagina), 'inLanguage': 'pt-BR', 'creator': org, 'isPartOf': site,
                         'image': URL + '/' + og_imagem(pagina)}
        if pagina == 'servicos.html':
            principal['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1,
                 'item': {'@type': 'Service', 'name': n, 'provider': org, 'url': '%s#%s' % (url(pagina), a)}}
                for i, (n, a) in enumerate(SERVICOS)]}
        if pagina == 'site.html':
            principal['about'] = {'@type': 'Service', 'name': 'Criação de sites', 'serviceType': 'Web design', 'provider': org,
                                  'areaServed': 'BR', 'url': url(pagina)}
        grafo = [principal, trilha(pagina, nome)]
        if pagina == 'site.html':
            grafo.append({'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in perguntas(pagina)]})
    return json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, separators=(',', ':'))


def bloco(pagina):
    titulo, desc, tipo, nome = PAGINAS[pagina]
    t, d = html.escape(titulo), html.escape(desc, quote=True)
    img = URL + '/' + v(og_imagem(pagina))
    linhas = [
        '<!-- seo:inicio (gerado por tools/seo.py: mude lá, não aqui) -->',
        '<title>%s</title>' % t,
        '<meta name="description" content="%s">' % d,
        '<link rel="canonical" href="%s">' % url(pagina),
        '<link rel="icon" href="%s" sizes="any">' % v('favicon.ico'),
        '<link rel="icon" href="%s" type="image/svg+xml">' % v('favicon.svg'),
        '<link rel="apple-touch-icon" href="%s">' % v('assets/icons/apple-touch-icon.png'),
        '<link rel="manifest" href="site.webmanifest">',
        '<meta name="theme-color" content="%s">' % TEMA,
        '<meta property="og:type" content="%s">' % ('article' if tipo == 'CreativeWork' else 'website'),
        '<meta property="og:site_name" content="%s">' % cfg.NOME,
        '<meta property="og:locale" content="%s">' % cfg.LOCALE,
        '<meta property="og:locale:alternate" content="%s">' % cfg.LOCALE_ALT,
        '<meta property="og:title" content="%s">' % t,
        '<meta property="og:description" content="%s">' % d,
        '<meta property="og:url" content="%s">' % url(pagina),
        '<meta property="og:image" content="%s">' % img,
        '<meta property="og:image:alt" content="%s">' % cfg.NOME,
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % t,
        '<meta name="twitter:description" content="%s">' % d,
        '<meta name="twitter:image" content="%s">' % img,
        '<script type="application/ld+json">%s</script>' % dados(pagina, titulo, desc, tipo, nome),
        '<!-- seo:fim -->',
    ]
    return '\n'.join(linhas)


def aplicar(pagina):
    caminho = os.path.join(RAIZ, pagina)
    s = io.open(caminho, encoding='utf-8').read()
    s = re.sub(r'<!-- seo:inicio.*?<!-- seo:fim -->\n?', '', s, flags=re.S)
    # o que o bloco substitui: título, descrição, noindex e meta/ícones soltos de versões anteriores
    s = re.sub(r'<title>.*?</title>\n?', '', s, flags=re.S)
    for padrao in (r'<meta name="description"[^>]*>\n?', r'<meta name="robots"[^>]*>\n?', r'<link rel="canonical"[^>]*>\n?',
                   r'<meta property="og:[^>]*>\n?', r'<meta name="twitter:[^>]*>\n?', r'<meta name="theme-color"[^>]*>\n?',
                   r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>\n?'):
        s = re.sub(padrao, '', s)
    ancora = re.search(r'<meta name="viewport"[^>]*>\n', s)
    if not ancora:
        raise SystemExit('seo.py: %s sem <meta name="viewport">' % pagina)
    s = s[:ancora.end()] + bloco(pagina) + '\n' + s[ancora.end():]
    # CSS e JS ficam um mês em cache: o ?v=<hash> muda quando o arquivo muda, e quem já visitou recebe a versão nova
    for rel in ('assets/novo.css', 'assets/novo.js', 'assets/sites.css', 'assets/sites.js'):
        s = re.sub(r'"%s(?:\?v=[0-9a-f]+)?"' % re.escape(rel), lambda m, rel=rel: '"%s"' % v(rel), s)
    io.open(caminho, 'w', encoding='utf-8', newline='\n').write(s)


def sitemap():
    hoje = datetime.date.today().isoformat()
    ordem = ['index.html', 'servicos.html', 'site.html', 'projetos.html'] + sorted(p for p in PAGINAS if p.startswith('projeto-')) + ['contato.html', 'privacidade.html']
    itens = ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (url(p), hoje) for p in ordem)
    io.open(os.path.join(RAIZ, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % itens)
    io.open(os.path.join(RAIZ, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(
        'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % URL)


def llms():
    linhas = ['# %s' % cfg.NOME, '', '> %s' % DESC_ORG, '',
              'A Slowexe é um estúdio de design e tecnologia de Curitiba, conduzido por %s. Atende em português e inglês. '
              'Contato: hello@slowexe.com ou %s' % (cfg.AUTOR, url('contato.html')), '',
              'Serviços: branding, rebranding, sites e produtos digitais (UI/UX).', '', '## Páginas', '']
    for p in ['index.html', 'servicos.html', 'site.html', 'projetos.html', 'contato.html']:
        t, d, _, _ = PAGINAS[p]
        linhas.append('- [%s](%s): %s' % (t.replace(' | Slowexe', ''), url(p), d))
    linhas += ['', '## Projetos', '']
    for slug in sorted(CASES):
        nome, t, d = CASES[slug]
        linhas.append('- [%s](%s): %s' % (t.replace(' | Slowexe', ''), url('projeto-%s.html' % slug), d))
    linhas += ['', '## Legal', '', '- [Política de Privacidade](%s)' % url('privacidade.html'), '']
    io.open(os.path.join(RAIZ, 'llms.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(linhas))


def main():
    for pagina in PAGINAS:
        aplicar(pagina)
    sitemap()
    llms()
    print('seo: %d páginas, sitemap.xml, robots.txt e llms.txt atualizados' % len(PAGINAS))


if __name__ == '__main__':
    main()
