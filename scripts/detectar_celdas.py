"""Analiza una hoja de sprites de referencia (p. ej. generada por IA) antes de redibujarla.

  python3 detectar_celdas.py hoja.png salida/ [--min 40]

1. Detecta las celdas enmarcadas (marcos claros) y las lista con su caja.
2. Estima el tamaño del "píxel de origen" (cuántos píxeles de la imagen forman un píxel
   del dibujo) con los tramos de color constante dentro de las celdas, sin el marco.
   En hojas generadas por IA la rejilla es irregular: tómalo como orientación.
3. Guarda cada celda recortada y ampliada x3 en salida/ para mirarla.

Estas hojas casi nunca se pueden recortar tal cual: rejilla irregular, antialias y colores
fuera de paleta. Úsalas como guía y redibuja a tamaño nativo (16x16) con sprites_texto.py.
"""
import argparse, os
from collections import Counter
import numpy as np
from PIL import Image
from scipy import ndimage


def celdas(im, minimo):
    a = np.asarray(im.convert('RGB')).astype(int)
    mx, mn = a.max(2), a.min(2)
    claro = (mn > 110) & (mx - mn < 45)                   # marcos grises/blancos
    lab, _ = ndimage.label(claro)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w < minimo or h < minimo:
            continue
        if (lab[sl] == i + 1).sum() / (w * h) > 0.35:     # relleno: no es un marco
            continue
        out.append((sl[1].start, sl[0].start, w, h))
    return sorted(out, key=lambda c: (c[1] // 30, c[0]))


def rachas(a):
    """Longitudes de tramos de color constante por filas y columnas de un array RGB."""
    out = Counter()
    for m in (a, a.transpose(1, 0, 2)):
        for fila in m[:: max(1, m.shape[0] // 120)]:
            cortes = np.flatnonzero(np.any(np.abs(np.diff(fila, axis=0)) > 24, axis=1))
            for l in np.diff(cortes):
                if 0 < l < 64:
                    out[int(l)] += 1
    return out


def pixel_origen(im, cajas, margen=6):
    """Tamaño de píxel de origen: el mayor p (2..16) que divide al menos el 75 % de los
    tramos medidos dentro de las celdas (sin el marco). Devuelve (p, puntuaciones)."""
    a = np.asarray(im.convert('RGB')).astype(int)
    total = Counter()
    zonas = [(x + margen, y + margen, x + w - margen, y + h - margen) for x, y, w, h in cajas] or [(0, 0, im.width, im.height)]
    for x0, y0, x1, y1 in zonas:
        if x1 - x0 > 4 and y1 - y0 > 4:
            total += rachas(a[y0:y1, x0:x1])
    n = sum(total.values()) or 1
    punt = {p: sum(c for l, c in total.items() if l % p == 0) / n for p in range(2, 17)}
    validos = [p for p, v in punt.items() if v >= 0.75]
    return (max(validos) if validos else 1), punt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('hoja'); ap.add_argument('salida'); ap.add_argument('--min', type=int, default=40)
    a = ap.parse_args()
    im = Image.open(a.hoja)
    os.makedirs(a.salida, exist_ok=True)
    cs = celdas(im, a.min)
    print('hoja %dx%d, %d celdas' % (im.width, im.height, len(cs)))
    for n, (x, y, w, h) in enumerate(cs):
        print('  celda %02d: x=%d y=%d %dx%d' % (n, x, y, w, h))
        im.crop((x, y, x + w, y + h)).resize((w * 3, h * 3), Image.NEAREST).save(os.path.join(a.salida, 'celda_%02d.png' % n))
    p, punt = pixel_origen(im, cs)
    print('píxel de origen estimado: %d px  (fracción de tramos múltiplos: %s)' % (
        p, ', '.join('%d:%.2f' % (k, v) for k, v in punt.items() if v >= 0.3)))
    if p > 1 and cs:
        print('-> el dibujo de cada celda mide unos %s píxeles reales' % ', '.join('%dx%d' % (round((w - 12) / p), round((h - 12) / p)) for _, _, w, h in cs[:4]))


if __name__ == '__main__':
    main()
