# juegos-retro-8bit

Skill de Claude para hacer juegos web de 8 bits con estética ZX Spectrum (plataformas por pantallas, sprites pixel art, sonido de beeper), en Canvas o en Phaser 3. Decide resolución y motor, dibuja los sprites como texto, diseña los niveles con números, los prueba antes de entregar y empaqueta el juego como repositorio, artefacto, carpeta o HTML autónomo.

Página del proyecto, con los diagramas y el juego de ejemplo: <https://joaquinsiabra.github.io/juegos-retro-8bit/> (fuente en `docs/`).

![Plumoncio, el juego de ejemplo](docs/plumoncio.png)

## Contenido

| Fichero | Para qué |
| --- | --- |
| `SKILL.md` | Instrucciones de la skill: decisiones, gráficos, niveles, motor, pruebas y entrega |
| `scripts/sprites_texto.py` | Sprites definidos como texto → tiras PNG, índice JSON y vista ampliada |
| `scripts/detectar_celdas.py` | Analiza una hoja de sprites de referencia antes de redibujarla |
| `scripts/smoke_canvas.js` | Ejecuta un juego Canvas de un fichero sin navegador, con teclas simuladas |
| `scripts/prueba_phaser.py` | Arnés de pruebas para Phaser con Playwright y SwiftShader |
| `scripts/servidor.py` | Servidor local sin caché |
| `assets/plantilla-canvas-plumoncio.html` | Plumoncio completo, plantilla para un juego Canvas nuevo |
| `assets/ejemplo_sprites.py` | Sprites de Plumoncio escritos como texto |

## Uso

En Claude Code, copia la carpeta a `~/.claude/skills/`. En la app de Claude, comprime el repositorio en un `.zip` y súbelo como skill. Los scripts necesitan Python 3 (`pip install -r requirements.txt`) y, para `smoke_canvas.js`, Node.js.

```bash
python3 scripts/sprites_texto.py assets/ejemplo_sprites.py salida/
```

Proyecto hermano: [zx-spriter](https://github.com/JoaquinSiabra/zx-spriter), para extraer los gráficos de cintas reales de Spectrum y estudiar cómo están guardados.

## Autoría

Joaquín Siabra ([@JoaquinSiabra](https://github.com/JoaquinSiabra)), con Claude como coautor. Plumoncio, sus sprites, niveles y sonidos son originales.
