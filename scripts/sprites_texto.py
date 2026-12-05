"""Sprites definidos como texto -> tiras PNG + índice JSON (para Phaser o cualquier motor).

  python3 sprites_texto.py definiciones.py salida/

definiciones.py define:
  PALETA = {"W": "#ffffff", "y": "#cdcd00", ...}   # letra -> color; "." es transparente
  TAM = 16                                          # lado de cada fotograma (o (ancho, alto))
  SPRITES = {"pajaro": {"quieto": [filas...], "andar1": [...], ...}, "avispa": {...}}
Cada fila es una cadena de TAM caracteres. Genera salida/<grupo>.png (tira horizontal),
salida/sprites.json ({grupo: {fotograma: índice}}) y salida/preview_x4.png para revisar.
Comprueba tamaños y letras y falla con un mensaje claro si algo no cuadra.
"""
import json, os, runpy, sys
from PIL import Image


def color(hexa):
    h = hexa.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        sys.exit('color %r: usa #rgb o #rrggbb' % hexa)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def main(defs, out):
    d = runpy.run_path(defs)
    pal = {k: color(v) for k, v in d['PALETA'].items()}
    tam = d.get('TAM', 16)
    w, h = (tam, tam) if isinstance(tam, int) else tam
    os.makedirs(out, exist_ok=True)
    indice, tiras = {}, []
    for grupo, frames in d['SPRITES'].items():
        im = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
        indice[grupo] = {}
        for i, (nombre, filas) in enumerate(frames.items()):
            if len(filas) != h:
                sys.exit('%s/%s: %d filas, se esperaban %d' % (grupo, nombre, len(filas), h))
            for y, fila in enumerate(filas):
                if len(fila) != w:
                    sys.exit('%s/%s fila %d: %d caracteres, se esperaban %d' % (grupo, nombre, y, len(fila), w))
                for x, ch in enumerate(fila):
                    if ch == '.':
                        continue
                    if ch not in pal:
                        sys.exit('%s/%s fila %d: letra %r sin color en PALETA' % (grupo, nombre, y, ch))
                    im.putpixel((i * w + x, y), pal[ch])
            indice[grupo][nombre] = i
        im.save(os.path.join(out, grupo + '.png'))
        tiras.append(im)
    json.dump({'tam': [w, h], 'sprites': indice}, open(os.path.join(out, 'sprites.json'), 'w'), indent=1)
    # vista previa ampliada x4 sobre gris, una tira por fila
    W = max(t.width for t in tiras) * 4 + 8
    prev = Image.new('RGBA', (W, sum(t.height * 4 + 8 for t in tiras) + 8), (70, 70, 80, 255))
    y = 8
    for t in tiras:
        big = t.resize((t.width * 4, t.height * 4), Image.NEAREST)
        prev.alpha_composite(big, (8, y)); y += big.height + 8
    prev.save(os.path.join(out, 'preview_x4.png'))
    print('ok:', ', '.join('%s=%d' % (g, len(f)) for g, f in indice.items()))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
