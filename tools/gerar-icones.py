# -*- coding: utf-8 -*-
"""
Ícones do site a partir dos logos OFICIAIS do manual de marca (capítulo Logo, 09/12/2026).

    python3 tools/gerar-icones.py      (só roda em Mac com o Google Chrome instalado)

Fonte (cópias dos arquivos da Rachel, em Hub/6. Marca Slowexe/1. Logos/SVG): nunca redesenhar,
nunca digitar a palavra em fonte, nunca empilhar símbolo e palavra.
- assets/marca/slowexe-perfil-instagram-escuro.svg: símbolo creme #F3F2EF sobre #121211, com a margem certa
- assets/marca/slowexe-logotipo-positivo.svg: a palavra "Slowexe®" em #121211

Saídas:
- favicon.svg (o próprio perfil escuro) e favicon.ico (16, 32 e 48 px);
- assets/icons/apple-touch-icon.png (180), icon-192.png, icon-512.png;
- assets/icons/og-image.png (1200x630): o logotipo sozinho, ~560 px de largura, centralizado sobre #F3F2EF.
Substitui o tools/arquivo/make-favicon.py (salmão).
"""
import io, os, shutil, subprocess, tempfile
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = os.path.join(RAIZ, 'assets', 'marca')
ICONS = os.path.join(RAIZ, 'assets', 'icons')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PERFIL = os.path.join(MARCA, 'slowexe-perfil-instagram-escuro.svg')
LOGOTIPO = os.path.join(MARCA, 'slowexe-logotipo-positivo.svg')
CREME = '#F3F2EF'


def chrome(html, w, h, saida):
    with tempfile.TemporaryDirectory() as d:
        pagina = os.path.join(d, 'p.html')
        io.open(pagina, 'w', encoding='utf-8').write(html)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--virtual-time-budget=3000', '--window-size=%d,%d' % (w, h), '--screenshot=%s' % saida,
                        'file://' + pagina], check=True, capture_output=True)


def png(svg, lado, saida):
    chrome('<!doctype html><html><body style="margin:0"><img src="file://%s" width="%d" height="%d" style="display:block"></body></html>'
           % (svg, lado, lado), lado, lado, saida)
    Image.open(saida).convert('RGB').save(saida, optimize=True)


def main():
    shutil.copyfile(PERFIL, os.path.join(RAIZ, 'favicon.svg'))
    with tempfile.TemporaryDirectory() as d:
        base = os.path.join(d, 'ico.png')
        png(PERFIL, 256, base)
        Image.open(base).save(os.path.join(RAIZ, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    png(PERFIL, 180, os.path.join(ICONS, 'apple-touch-icon.png'))
    png(PERFIL, 192, os.path.join(ICONS, 'icon-192.png'))
    png(PERFIL, 512, os.path.join(ICONS, 'icon-512.png'))
    og = os.path.join(ICONS, 'og-image.png')
    chrome('<!doctype html><html><body style="margin:0;width:1200px;height:630px;background:%s;display:grid;place-items:center">'
           '<img src="file://%s" style="width:560px;height:auto;display:block"></body></html>' % (CREME, LOGOTIPO), 1200, 630, og)
    Image.open(og).convert('RGB').save(og, optimize=True)
    print('ícones gerados a partir dos SVGs oficiais: favicon.svg, favicon.ico, apple-touch-icon, icon-192, icon-512, og-image')


if __name__ == '__main__':
    main()
