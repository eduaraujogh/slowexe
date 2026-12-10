# -*- coding: utf-8 -*-
"""
Ícones do site novo (preto e branco), a partir do símbolo da Slowexe.

    python3 tools/gerar-icones.py      (só roda em Mac com o Google Chrome instalado)

Saídas:
- favicon.svg e favicon.ico (16, 32 e 48 px) na raiz: o ícone da aba e o que o Google mostra no resultado;
- assets/icons/apple-touch-icon.png (180), icon-192.png e icon-512.png (o logo do JSON-LD e do manifest);
- assets/icons/og-image.png (1200x630): a imagem do link no WhatsApp, LinkedIn e a miniatura do Google.
  O Google recorta o centro num quadrado, então a marca fica centralizada.

O ícone é o símbolo em papel (#f3f2ef) sobre um quadrado tinta (#121211): aparece bem no Google claro e
no escuro. A og-image usa a palavra "Slowexe®" em Inter Tight, renderizada pelo próprio Chrome.
Roda uma vez; os arquivos vão versionados. Substitui o tools/arquivo/make-favicon.py (salmão).
"""
import io, os, subprocess, tempfile
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(RAIZ, 'assets', 'icons')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PAPEL, TINTA = '#f3f2ef', '#121211'
# o símbolo: losango com a estrela vazada (mesmo desenho do <symbol id="simbolo"> das páginas)
SIMBOLO = ('M130.69,1408.82l-29.59-20.02-29.72,19.9-19.23,29.08,19.62,29.54,29.34,19.42,28.8-19.12,20.17-29.83-19.38-28.95Z'
           'M136.88,1439.39l-23.24,11.26-11.1,22.89h-3.07l-11.13-22.96-23.2-11.19v-3.07l23.2-11.43,11.13-23.09h3.07l11.56,23.48,22.78,11.04v3.07Z')
VB = '52.15 1388.8 97.93 97.94'


def icone_svg(raio=14):
    """Quadrado tinta com o símbolo em papel, 64x64 (o símbolo ocupa ~66%)."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Slowexe">'
            '<rect width="64" height="64" rx="%d" fill="%s"/>'
            '<svg x="11" y="11" width="42" height="42" viewBox="%s"><path fill="%s" fill-rule="evenodd" d="%s"/></svg>'
            '</svg>\n' % (raio, TINTA, VB, PAPEL, SIMBOLO))


def chrome(html, w, h, saida):
    with tempfile.TemporaryDirectory() as d:
        pagina = os.path.join(d, 'p.html')
        io.open(pagina, 'w', encoding='utf-8').write(html)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--virtual-time-budget=8000', '--window-size=%d,%d' % (w, h), '--screenshot=%s' % saida,
                        'file://' + pagina], check=True, capture_output=True)


def png_icone(lado, saida, raio):
    html = ('<!doctype html><html><body style="margin:0;background:transparent">%s</body></html>'
            % icone_svg(raio).replace('<svg xmlns', '<svg width="%d" height="%d" xmlns' % (lado, lado), 1))
    chrome(html, lado, lado, saida)
    Image.open(saida).convert('RGB').resize((lado, lado), Image.LANCZOS).save(saida, optimize=True)


def og(saida):
    html = '''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600&display=block" rel="stylesheet">
<style>
html,body{margin:0;width:1200px;height:630px;background:%(papel)s;color:%(tinta)s;font-family:"Inter Tight",sans-serif}
.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px}
.s{width:118px;height:118px}
.p{font-weight:600;font-size:132px;line-height:1;letter-spacing:-.055em;display:flex;align-items:flex-start}
.p sup{font-size:.22em;letter-spacing:0;margin:.18em 0 0 .04em;font-weight:500}
.t{position:absolute;left:0;right:0;bottom:46px;text-align:center;font-weight:500;font-size:24px;letter-spacing:-.02em;color:#6b6a66}
</style></head><body><div class="c">
<svg class="s" viewBox="%(vb)s"><path fill="%(tinta)s" fill-rule="evenodd" d="%(simbolo)s"/></svg>
<div class="p">Slowexe<sup>®</sup></div></div>
<div class="t">Estúdio de design e tecnologia</div></body></html>''' % dict(papel=PAPEL, tinta=TINTA, vb=VB, simbolo=SIMBOLO)
    chrome(html, 1200, 630, saida)


def main():
    io.open(os.path.join(RAIZ, 'favicon.svg'), 'w', encoding='utf-8', newline='\n').write(icone_svg())
    with tempfile.TemporaryDirectory() as d:
        base = os.path.join(d, 'ico.png')
        png_icone(256, base, 0)
        Image.open(base).save(os.path.join(RAIZ, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    png_icone(180, os.path.join(ICONS, 'apple-touch-icon.png'), 0)   # o iOS arredonda sozinho
    # PNG em quadrado cheio: quem usa (Google, Android, iOS) recorta em círculo ou cantos arredondados sozinho
    png_icone(192, os.path.join(ICONS, 'icon-192.png'), 0)
    png_icone(512, os.path.join(ICONS, 'icon-512.png'), 0)
    og(os.path.join(ICONS, 'og-image.png'))
    print('ícones gerados: favicon.svg, favicon.ico, apple-touch-icon, icon-192, icon-512, og-image')


if __name__ == '__main__':
    main()
