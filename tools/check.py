# -*- coding: utf-8 -*-
"""
Verificações do site novo. O CI (.github/workflows/deploy.yml) roda isto antes de publicar:
se der erro, nada vai para o ar.

    python3 tools/check.py      (da raiz do repo; sai com 0 se estiver tudo certo)

Confere, em cada página .html da raiz:
- links internos e arquivos (href/src/poster/srcset) que existem de verdade, e âncoras #id;
- nenhum caminho "../" sobrando da época em que as páginas moravam em redesign/;
- bloco de SEO do tools/seo.py: título, descrição, canonical, og:image, JSON-LD válido, sem noindex;
- nenhum link para páginas que saíram (blog, servico-branding, servico-rebranding, projeto-gedisa);
- nenhum travessão no texto (regra do Eduardo);
- formulários ligados ao envio (window.Envio no assets/novo.js);
- sitemap.xml com todas as páginas, e só elas.
Versão anterior (site antigo) em tools/arquivo/check.py.
"""
import html as H, io, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import siteconfig as cfg

URL = cfg.SITE_URL.rstrip('/')
REMOVIDAS = ('blog.html', 'blog-', 'servico-branding.html', 'servico-rebranding.html', 'projeto-gedisa.html', 'projeto.html')
erros = []


def erro(pagina, msg):
    erros.append('  x %-24s %s' % (pagina, msg))


def ler(rel):
    return io.open(os.path.join(RAIZ, rel), encoding='utf-8').read()


def paginas():
    return sorted(f for f in os.listdir(RAIZ) if f.endswith('.html'))


def sem_codigo(s):
    s = re.sub(r'<script\b.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<style\b.*?</style>', '', s, flags=re.S)
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def ids(s):
    return set(re.findall(r'\sid="([^"]+)"', s))


def links_e_arquivos(nome, s):
    corpo = sem_codigo(s)
    refs = re.findall(r'\s(?:href|src|poster)="([^"]+)"', corpo)
    for srcset in re.findall(r'\ssrcset="([^"]+)"', corpo):
        refs += [p.strip().split(' ')[0] for p in srcset.split(',') if p.strip()]
    for ref in refs:
        if re.match(r'^(https?:|mailto:|tel:|data:|javascript:)', ref):
            continue
        if '../' in ref:
            erro(nome, 'caminho com ../ : %s' % ref)
            continue
        caminho, _, ancora = ref.partition('#')
        caminho = caminho.split('?')[0]
        if caminho in ('', './'):
            alvo = nome if caminho == '' else 'index.html'
        else:
            alvo = caminho
        if any(alvo == r or (r.endswith('-') and alvo.startswith(r) and alvo.endswith('.html')) for r in REMOVIDAS):
            erro(nome, 'link para página que saiu do site: %s' % ref)
            continue
        if not os.path.exists(os.path.join(RAIZ, alvo)):
            erro(nome, 'arquivo não existe: %s' % ref)
            continue
        if ancora and alvo.endswith('.html'):
            if ancora not in ids(s if alvo == nome else ler(alvo)):
                erro(nome, 'âncora não existe: %s' % ref)


def seo(nome, s):
    if 'noindex' in s:
        erro(nome, 'tem noindex: o Google não indexaria esta página')
    if '<!-- seo:inicio' not in s:
        erro(nome, 'sem o bloco do tools/seo.py (rode python3 tools/build.py)')
        return
    for padrao, o_que in ((r'<title>[^<]{10,}</title>', 'título'), (r'<meta name="description" content="[^"]{50,}"', 'descrição'),
                          (r'<link rel="canonical" href="%s/' % re.escape(URL), 'canonical'), (r'<meta property="og:image" content="', 'og:image')):
        if not re.search(padrao, s):
            erro(nome, 'SEO sem %s' % o_que)
    if len(re.findall(r'<title>', s)) != 1:
        erro(nome, 'mais de um <title>')
    for bloco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(bloco)
        except ValueError as e:
            erro(nome, 'JSON-LD inválido: %s' % e)


def texto(nome, s):
    visivel = H.unescape(re.sub(r'<[^>]+>', ' ', sem_codigo(s)))
    atributos = ' '.join(H.unescape(x) for x in re.findall(r'\sdata-en(?:-label|-alt)?="([^"]*)"', s))
    if '—' in visivel or '—' in atributos:
        erro(nome, 'tem travessão (—) no texto')


def formularios(nome, s):
    if '<form' in s and 'assets/novo.js' not in s:
        erro(nome, 'formulário sem o assets/novo.js (que envia pelo Web3Forms)')


def sitemap(nomes):
    try:
        xml = ler('sitemap.xml')
    except IOError:
        erro('sitemap.xml', 'não existe')
        return
    locs = set(re.findall(r'<loc>([^<]+)</loc>', xml))
    esperado = {URL + '/' if n == 'index.html' else '%s/%s' % (URL, cfg.ENDERECO_LIMPO.get(n, n)) for n in nomes}
    for falta in sorted(esperado - locs):
        erro('sitemap.xml', 'falta %s' % falta)
    for sobra in sorted(locs - esperado):
        erro('sitemap.xml', 'aponta para página que não existe: %s' % sobra)


def main():
    nomes = paginas()
    if 'window.Envio' not in ler('assets/novo.js'):
        erro('assets/novo.js', 'sem window.Envio: os formulários não enviariam')
    for nome in nomes:
        s = ler(nome)
        links_e_arquivos(nome, s)
        seo(nome, s)
        texto(nome, s)
        formularios(nome, s)
    sitemap(nomes)
    print('páginas verificadas: %d' % len(nomes))
    if erros:
        print('\n%d problema(s):' % len(erros))
        print('\n'.join(erros))
        return 1
    print('\ntudo certo.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
