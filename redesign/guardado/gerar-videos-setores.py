"""Gera os vídeos quadrados dos setores que só tinham foto (Moda, Semijoias, Agronegócio, Outdoor):
4 imagens do próprio case, cada uma com um zoom lento, trocando por fusão, em loop sem emenda.
Também recorta o vídeo do Meu Estúdio só na parte com conteúdo, para o setor Tecnologia.
Rodar da raiz do Site-novo: python3 redesign/guardado/gerar-videos-setores.py"""
import subprocess
from PIL import Image

LADO, FPS, SEG, FUSAO = 720, 30, 2.6, .5
CASOS = {
    'four-pink':    ['quadrado', '02', '03', '04'],
    'golden-vibes': ['quadrado', '02', '14', '16'],
    'bioerde':      ['quadrado', '09', '12', '15'],
    'riverside':    ['quadrado', '20', '16', '24'],
}

def quadrado(im):
    m = min(im.size); x = (im.width - m) / 2; y = (im.height - m) / 2
    return im.crop((round(x), round(y), round(x) + m, round(y) + m))

def quadro(im, z):
    m = im.width / z; o = (im.width - m) / 2
    return im.transform((LADO, LADO), Image.EXTENT, (o, o, o + m, o + m), Image.BICUBIC)

ease = lambda t: t * t * (3 - 2 * t)
for nome, fotos in CASOS.items():
    ims = [quadrado(Image.open(f'assets/cases/{nome}-{f}.webp').convert('RGB')) for f in fotos]
    por = round(SEG * FPS); fus = round(FUSAO * FPS); total = por * len(ims)
    saida = f'assets/videos/{nome}-quadrado.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{LADO}x{LADO}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', saida], stdin=subprocess.PIPE)
    primeiro = None
    for f in range(total):
        k, t = divmod(f, por)
        # cada imagem vive da fusão de entrada até o fim da fusão de saída e dá zoom de 1 a 1,08 nesse tempo
        z = lambda idade: 1 + .08 * idade / (por + fus)
        img = quadro(ims[k], z(t + fus))
        if t >= por - fus:                                     # fusão com a próxima (a última funde com a primeira: loop sem emenda)
            a = ease((t - (por - fus)) / fus)
            img = Image.blend(img, quadro(ims[(k + 1) % len(ims)], z(t - (por - fus))), a)
        if f == 0: primeiro = img
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait()
    primeiro.save(f'assets/videos/{nome}-quadrado-poster.webp', quality=80)
    print('ok', saida)

# Tecnologia: o vídeo do Meu Estúdio é uma tela larga com margem; fica só a parte com o conteúdo
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'assets/videos/meuestudio-desk.mp4', '-vf', 'crop=900:660:100:40',
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', 'assets/videos/meuestudio-setor.mp4'], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'assets/videos/meuestudio-setor.mp4', '-frames:v', '1', 'assets/videos/meuestudio-setor-poster.webp'], check=True)
print('ok meuestudio-setor')
