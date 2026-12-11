# -*- coding: utf-8 -*-
"""
Build do site novo, na ordem certa. Rode da raiz:  python3 tools/build.py

1. gerar-projetos.py  monta os projeto-*.html a partir de projetos.html
2. build-sites-lp.py  monta site.html (landing page de sites)
3. seo.py             cabeçalho de busca de cada página, sitemap, robots e llms.txt
Depois rode python3 tools/check.py (o CI roda antes de publicar).
"""
import os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
for passo in ('gerar-projetos.py', 'build-sites-lp.py', 'seo.py'):
    print('=== %s ===' % passo)
    subprocess.run([sys.executable, os.path.join(AQUI, passo)], check=True)
print('build completo.')
