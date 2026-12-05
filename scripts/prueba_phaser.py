"""Plantilla de pruebas con Playwright para un juego Phaser 3 (copiar y adaptar por juego).

  python3 prueba_phaser.py carpeta_del_juego [--puerto 8765] [--pantalla 1]

Requisitos: pip install playwright && python3 -m playwright install chromium
(o executable_path a un Chrome existente). En entornos sin GPU, WebGL solo funciona con
los flags de SwiftShader que van abajo.

Convenciones que el juego debe cumplir para poder probarlo:
  - `window.game` es la instancia de Phaser.Game.
  - La escena de juego se llama 'pantalla' y expone: jugador (sprite con body Arcade),
    vidas, llave, terminado, enemigos (grupo).
  - location.hash #N salta a la pantalla N (se lee en la escena de carga).
  - Tiles de 16 px; OY = margen superior del área de juego en píxeles (marcador).
  - El jugador tiene el origen en los pies: setOrigin(0.5, 1). 'fila' es la fila que ocupan los pies
    (se calcula con body.bottom: el cuerpo de colisión puede ser menor que el sprite).
Adapta ESTADO, OY, JUGADOR y los casos de CASOS. Cada caso teletransporta al jugador a una
celda, quita enemigos si hace falta, pulsa teclas y comprueba el resultado.
"""
import argparse, asyncio, os, subprocess, sys, time
from playwright.async_api import async_playwright

T, OY, JUGADOR = 16, 24, 'jugador'
ESTADO = """() => { const s = game.scene.getScene('pantalla'); const g = s.%s;
  return {col: Math.floor(g.x / 16), fila: Math.floor((g.body.bottom - %d - 1) / 16), x: Math.round(g.x), y: Math.round(g.y),
          suelo: g.body.blocked.down, vidas: s.vidas, llave: s.llave, fin: s.terminado}; }""" % (JUGADOR, OY)


def tp(col, fila):
    """Teletransporte: pies del jugador sobre la fila indicada; reinicia velocidad y estados."""
    return """() => { const s = game.scene.getScene('pantalla'); const g = s.%s;
      g.setPosition(%d, %d); g.body.reset(%d, %d); g.setVelocity(0, 0);
      s.invulnerable = 0; s.trepando = false; }""" % (JUGADOR, col * T + 8, OY + (fila + 1) * T, col * T + 8, OY + (fila + 1) * T)


SIN_ENEMIGOS = "() => game.scene.getScene('pantalla').enemigos.getChildren().forEach(e => e.disableBody(true, true))"

# (descripción, columna, fila, teclas [(tecla, ms)], comprobación sobre el estado)
CASOS = [
    ('ejemplo: salto a la plataforma de la derecha', 5, 18, [('ArrowRight+Space', 500)], lambda e: e['suelo']),
]


async def pulsar(pg, combo, ms):
    teclas = combo.split('+')
    for k in teclas:
        await pg.keyboard.down(k)
    await pg.wait_for_timeout(ms)
    for k in reversed(teclas):
        await pg.keyboard.up(k)


async def main(carpeta, puerto, pantalla):
    srv = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(__file__), 'servidor.py'), str(puerto), carpeta],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    errores, fallos = [], 0
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
            pg = await b.new_page(viewport={'width': 1280, 'height': 720})
            pg.on('pageerror', lambda e: errores.append(str(e)))
            await pg.goto('http://localhost:%d/#%d' % (puerto, pantalla))
            await pg.wait_for_timeout(2500)
            await pg.evaluate(SIN_ENEMIGOS)
            for desc, col, fila, teclas, ok in CASOS:
                await pg.evaluate(tp(col, fila)); await pg.wait_for_timeout(300)
                for combo, ms in teclas:
                    await pulsar(pg, combo, ms)
                await pg.wait_for_timeout(400)
                e = await pg.evaluate(ESTADO)
                bien = ok(e); fallos += not bien
                print(('OK   ' if bien else 'FALLO'), desc, e)
            await pg.locator('canvas').screenshot(path=os.path.join(carpeta, 'prueba_pantalla%d.png' % pantalla))
            await b.close()
    finally:
        srv.terminate()
    print('errores JS:', errores or 'ninguno')
    sys.exit(1 if fallos or errores else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('carpeta'); ap.add_argument('--puerto', type=int, default=8765); ap.add_argument('--pantalla', type=int, default=1)
    a = ap.parse_args()
    asyncio.run(main(a.carpeta, a.puerto, a.pantalla))
