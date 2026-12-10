# -*- coding: utf-8 -*-
"""
Páginas de projeto do redesign: redesign/projeto-<slug>.html, uma por case.

O texto vem do mesmo CASES de tools/build-cases.py (o site atual), então os dois
contam a mesma história. Aqui só muda o layout. Cada página monta apenas os blocos
que o case tem: capítulos (Artta, Grupo SBA), resultado em número, vídeo de capa,
galeria longa ou curta. Cabeçalho, chamada e rodapé vêm de redesign/projetos.html,
para não haver duas cópias do mesmo HTML para manter.

Rode da raiz do repo:  python3 redesign/gerar-projetos.py
"""
import importlib.util, io, os, re
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

_spec = importlib.util.spec_from_file_location('cases', os.path.join(RAIZ, 'tools', 'build-cases.py'))
cases = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cases)
CASES = cases.CASES

CASES_DIR = os.path.join(RAIZ, 'assets', 'cases')
VIDEOS_DIR = os.path.join(RAIZ, 'assets', 'videos')
SETA = '<svg class="seta" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
SETA_VOLTA = '<svg class="seta volta" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def attr(s):
    return esc(s).replace('"', '&quot;')


def bi(pt, en, tag='span', cls='', extra=''):
    """Texto bilíngue no padrão do redesign: PT no HTML, EN em data-en (o novo.js troca)."""
    c = f' class="{cls}"' if cls else ''
    if pt == en:
        return f'<{tag}{c}{extra}>{esc(pt)}</{tag}>'
    return f'<{tag}{c}{extra} data-en="{attr(esc(en))}">{esc(pt)}</{tag}>'


def proporcao(arq):
    with Image.open(os.path.join(CASES_DIR, arq)) as im:
        w, h = im.size
    return w, h


def imgs(slug):
    return cases.imgs(slug)


def imgs_cap(slug, cap):
    return cases.imgs_cap(slug, cap)


# ---------------------------------------------------------------------------
# galeria: uma imagem cheia, depois dois pares, e repete. Imagem fora do formato
# dominante do case (um quadrado no meio de telas 16:9) nunca entra em par: sai
# sozinha, inteira, para nenhuma das duas ficar mais alta que a outra.
# ---------------------------------------------------------------------------
def galeria(lista, c):
    if not lista:
        return ''
    n = len(lista)
    props = {a: proporcao(a) for a in lista}
    razoes = sorted(round(w / h, 2) for w, h in props.values())
    moda = max(set(razoes), key=razoes.count)
    fora = {a for a, (w, h) in props.items() if abs(w / h - moda) / moda > .06}

    def tag_img(a, i):
        w, h = props[a]
        pt = f"{c['name']}, {c['tag_pt'].split('·')[-1].strip().lower()} ({i} de {n})"
        en = f"{c['name']}, {c['tag_en'].split('·')[-1].strip().lower()} ({i} of {n})"
        return (f'<img src="../assets/cases/{a}" alt="{attr(pt)}" data-en-alt="{attr(en)}" '
                f'width="{w}" height="{h}" loading="lazy" decoding="async">')

    saida, i, passo = [], 0, 0   # passo % 3 == 0: imagem cheia; senão, um par
    while i < n:
        a = lista[i]
        if passo % 3 and a not in fora and i + 1 < n and lista[i + 1] not in fora:
            b = lista[i + 1]
            saida.append(f'    <div class="caso-par" data-revela><figure class="caso-foto">{tag_img(a, i + 1)}</figure>'
                         f'<figure class="caso-foto">{tag_img(b, i + 2)}</figure></div>')
            i += 2
        else:
            saida.append(f'    <figure class="caso-foto" style="--w:{props[a][0]}px" data-revela>{tag_img(a, i + 1)}</figure>')
            i += 1
            if a in fora:      # a de formato diferente entra a mais, sem quebrar o ritmo
                continue
        passo += 1
    return '  <div class="caso-galeria">\n' + '\n'.join(saida) + '\n  </div>'


def capa(c, f):
    slug = c['slug']
    if c.get('video') and os.path.exists(os.path.join(VIDEOS_DIR, slug + '.mp4')):
        alt_pt, alt_en = cases.VIDEO_ALT.get(slug, (c['name'], c['name']))
        return (f'<video class="caso-capa-midia" src="../assets/videos/{slug}.mp4" '
                f'poster="../assets/videos/{slug}-poster.webp" muted loop playsinline preload="none" '
                f'aria-label="{attr(alt_pt)}" data-en-label="{attr(alt_en)}" data-video-area></video>')
    w, h = proporcao(f[0])
    return (f'<img class="caso-capa-midia" src="../assets/cases/{f[0]}" alt="{attr(c["name"])}" '
            f'width="{w}" height="{h}" style="aspect-ratio:{w}/{h}" fetchpriority="high" decoding="async">')


def miniatura(c):
    slug = c['slug']
    if os.path.exists(os.path.join(VIDEOS_DIR, slug + '-quadrado-poster.webp')):
        return f'../assets/videos/{slug}-quadrado-poster.webp'
    return f'../assets/cases/{slug}-quadrado.webp'


def servicos(c):
    """Para onde o case leva: as âncoras da servicos.html do redesign."""
    tag, serv = c['tag_pt'], c['serv_pt'].lower()
    out = []
    if 'Branding' in tag or 'Identidade' in tag or 'identidade' in serv:
        out.append(('Branding e identidade visual', 'Branding & visual identity', 'servicos.html#marca'))
    if 'UX/UI' in tag or 'ux/ui' in serv:
        out.append(('UI/UX e produto digital', 'UI/UX & digital product', 'servicos.html#produto'))
    if 'landing page' in serv:
        out.append(('Sites e landing pages', 'Websites & landing pages', 'servicos.html#sites'))
    return out


def corpo(c, k, total, prev, nxt):
    slug, nome = c['slug'], c['name']
    f = imgs(slug)
    lab_pt = c.get('labels_pt', ('O desafio', 'A solução'))
    lab_en = c.get('labels_en', ('The challenge', 'The solution'))

    # ---- abertura ----
    partes = [f'''  <section class="caso-hero" aria-labelledby="titulo">
    <a class="caso-voltar" href="projetos.html">{SETA_VOLTA}<span data-en="All projects">Todos os projetos</span></a>
    <h1 id="titulo">{esc(nome)}</h1>
    <div class="caso-hero-lado">
      <p class="caso-num">{k + 1:02d}<span> / {total:02d}</span></p>
      {bi(c['tag_pt'], c['tag_en'], 'p', 'caso-tag')}
    </div>
  </section>

  <div class="caso-capa">{capa(c, f)}</div>

  <dl class="caso-ficha" data-revela>
    <div><dt data-en="Client">Cliente</dt><dd>{esc(c['client'])}</dd></div>
    <div><dt data-en="Industry">Setor</dt>{bi(c['sector_pt'], c['sector_en'], 'dd')}</div>
    <div><dt data-en="Services">Serviços</dt>{bi(c['serv_pt'], c['serv_en'], 'dd')}</div>
    <div><dt data-en="Studio">Estúdio</dt><dd>Slowexe</dd></div>
  </dl>

  <section class="caso-intro" aria-label="{attr(lab_pt[0])}, {attr(lab_pt[1].lower())}">
    <div class="caso-bloco" data-revela>
      {bi(lab_pt[0], lab_en[0], 'h2', 'rotulo')}
      {bi(c['chall_pt'], c['chall_en'], 'p', 'caso-texto')}
    </div>
    <div class="caso-bloco" data-revela>
      {bi(lab_pt[1], lab_en[1], 'h2', 'rotulo')}
      {bi(c['sol_pt'], c['sol_en'], 'p', 'caso-texto')}
    </div>
  </section>''']

    # ---- capítulos (cases com várias entregas) ou galeria corrida ----
    if c.get('chapters'):
        caps = [x for x in c['chapters'] if imgs_cap(slug, x['id'])]
        for j, cap in enumerate(caps):
            res = ''
            if cap.get('res_pt'):
                a, b, rot = cap['res_pt']
                ae, be, rote = cap['res_en']
                res = (f'\n        <p class="caso-res"><span class="caso-res-de">{bi(a, ae)}</span>{SETA}'
                       f'<span class="caso-res-para">{bi(b, be)}</span>{bi(rot, rote, "span", "caso-res-rot")}</p>')
            partes.append(f'''
  <section class="caso-cap" id="{cap['id']}" aria-labelledby="cap-{cap['id']}">
    <div class="caso-cap-topo" data-revela>
      {bi(cap['t_pt'], cap['t_en'], 'h2', '', f' id="cap-{cap["id"]}"')}
      <span class="caso-cap-num" aria-hidden="true">{j + 1:02d}</span>
    </div>
    <div class="caso-cap-base" data-revela>
      {bi(cap['k_pt'], cap['k_en'], 'p', 'rotulo')}
      <div class="caso-cap-texto">
        {bi(cap['d_pt'], cap['d_en'], 'p')}{res}
      </div>
    </div>
  </section>
{galeria(imgs_cap(slug, cap['id']), c)}''')
    else:
        partes.append('\n' + galeria(f[1:], c))

    # ---- o que o projeto entregou ----
    itens = list(zip(c.get('results_pt', []), c.get('results_en', [])))
    if itens:
        lis = '\n'.join(f'        <li><span class="caso-lista-num" aria-hidden="true">{i + 1:02d}</span>{bi(a, b, "p")}</li>'
                        for i, (a, b) in enumerate(itens))
        servs = servicos(c)
        links = ''
        if servs:
            rot = ('Serviços deste case', 'Services in this case') if len(servs) > 1 else ('Serviço deste case', 'Service in this case')
            links = ('\n      <p class="caso-servicos">' + bi(rot[0], rot[1], 'span') + ' ' +
                     ' '.join(f'<a class="linha-link" href="{d}">{bi(pt, en)}</a>' for pt, en, d in servs) + '</p>')
        partes.append(f'''
  <section class="caso-entregas" aria-labelledby="entregas-titulo">
    <h2 id="entregas-titulo" class="rotulo" data-revela data-en="What the project delivered">O que o projeto entregou</h2>
    <div class="caso-entregas-corpo" data-revela>
      <ol class="caso-lista">
{lis}
      </ol>{links}
    </div>
  </section>''')

    # ---- conceito da marca ----
    partes.append(f'''
  <figure class="caso-citacao" data-revela>
    {bi(c['quote_pt'], c['quote_en'], 'blockquote')}
    <figcaption>Slowexe <span data-en="Brand concept · {attr(nome)}">Conceito da marca · {esc(nome)}</span></figcaption>
  </figure>''')

    # ---- próximo projeto ----
    partes.append(f'''
  <nav class="caso-proximo" aria-label="Outros projetos" data-en-label="Other projects">
    <a class="caso-proximo-link" href="projeto-{nxt['slug']}.html" data-revela>
      <span class="rotulo" data-en="Next project">Próximo projeto</span>
      <span class="caso-proximo-nome">{esc(nxt['name'])} {SETA}</span>
      <span class="caso-proximo-midia"><img src="{miniatura(nxt)}" alt="" loading="lazy" decoding="async"></span>
    </a>
    <div class="caso-proximo-base">
      <a class="linha-link" href="projeto-{prev['slug']}.html"><span data-en="Previous">Anterior</span>: {esc(prev['name'])}</a>
      <a class="linha-link" href="projetos.html"><span data-en="See all projects">Ver todos os projetos</span></a>
    </div>
  </nav>
''')
    return '\n'.join(partes)


def main():
    base = io.open(os.path.join(AQUI, 'projetos.html'), encoding='utf-8').read()
    i0 = base.index('<main id="conteudo">') + len('<main id="conteudo">')
    i1 = base.index('  <section class="chamada"')
    cabeca, cauda = base[:i0], base[i1:]
    # a pílula marca Projetos como seção, mas a página atual é o case
    cabeca = cabeca.replace(' class="ativo" aria-current="page"', ' class="ativo"', 1)
    total = len(CASES)
    for k, c in enumerate(CASES):
        prev, nxt = CASES[(k - 1) % total], CASES[(k + 1) % total]
        topo = re.sub(r'<title>.*?</title>', '<title>%s · Slowexe</title>' % esc(cases.titulo_case(c)), cabeca, count=1)
        topo = re.sub(r'<meta name="description" content="[^"]*">',
                      '<meta name="description" content="%s">' % cases.descricao(c), topo, count=1)
        html = topo + '\n<div class="caso">\n' + corpo(c, k, total, prev, nxt) + '</div>\n\n' + cauda
        destino = os.path.join(AQUI, 'projeto-%s.html' % c['slug'])
        io.open(destino, 'w', encoding='utf-8').write(html)
        print('gerado  redesign/projeto-%s.html' % c['slug'])


if __name__ == '__main__':
    main()
