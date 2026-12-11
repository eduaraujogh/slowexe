# -*- coding: utf-8 -*-
"""
Configuracao unica do site. Todos os scripts de tools/ leem daqui.

Ao trocar de endereco (comprar o dominio, mudar de host), mude SITE_URL
AQUI e rode `python tools/build-all.py`. Nenhum HTML tem URL escrita a mao.
"""

# Endereco publico do site, SEM barra no fim.
# Hoje: GitHub Pages. Quando o slowexe.com.br estiver comprado e apontado,
# troque por 'https://slowexe.com.br' e rode o build de novo.
SITE_URL = 'https://slowexe.com'

# Enderecos que o site ja teve. O build reescreve qualquer URL que ainda
# aponte pra um deles.
#
# Sem isso, trocar SITE_URL nao resolvia nada: build-meta.py so INSERE o que
# falta, entao canonical, og:url, og:image, twitter:image e os blocos JSON-LD
# que ja estavam na pagina continuavam apontando pro endereco antigo. O
# comentario aqui em cima dizia que bastava trocar a linha; nao bastava.
SITE_URL_ANTIGOS = [
    'https://eduaraujogh.github.io/slowexe',
]

# Páginas com endereço sem .html (o .htaccess serve /site com o site.html e redireciona site.html para /site).
# Canonical, sitemap e check.py usam este endereço.
ENDERECO_LIMPO = {'site.html': 'site'}

NOME = 'Slowexe'
AUTOR = 'Eduardo Araujo'
LOCALE = 'pt_BR'
LOCALE_ALT = 'en_US'
OG_IMAGE = 'assets/icons/og-image.png'
OG_IMAGE_W = '1200'
OG_IMAGE_H = '630'
THEME_COLOR = '#0A0B0D'

# Paginas que sao apenas template dos scripts de build.
# Nao entram no sitemap e levam noindex, senao o Google indexa
# "Nova | Projeto | Slowexe" como se fosse um case de verdade.
TEMPLATES = ('projeto.html', 'blog-post.html')

# Paginas em rascunho: ja existem no repo pra serem vistas pela URL, mas ainda
# tem conteudo por fechar. Recebem o mesmo tratamento dos templates, noindex e
# fora do sitemap, pra nao serem indexadas com dado provisorio. Ao fechar o
# conteudo, tirar daqui e rodar o build.
RASCUNHOS = ('projeto-gedisa.html',)

# Desde 28/11/2026 os tres enderecos acima redirecionam com 301 no .htaccess
# (projeto e projeto-gedisa -> projetos.html, blog-post -> blog.html): nenhum
# deles e servido em slowexe.com. Os arquivos seguem no repo porque os
# templates alimentam o build; ver docs/PENDENCIAS.md, item 0.

# Tudo que nao deve ser indexado.
NAO_INDEXAR = TEMPLATES + RASCUNHOS


def url(caminho):
    """URL absoluta de um arquivo do site."""
    return '%s/%s' % (SITE_URL, caminho.lstrip('/'))
