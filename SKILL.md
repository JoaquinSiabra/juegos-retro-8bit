---
name: juegos-retro-8bit
description: Crea videojuegos web de estética 8 bits / ZX Spectrum (plataformas por pantallas, sprites pixel art, beeper) en Canvas o Phaser 3; decide resolución y motor, dibuja o redibuja sprites, diseña y prueba niveles y entrega como artefacto, carpeta, repo o HTML autónomo.
---

# Juegos retro de 8 bits (estética ZX Spectrum)

Recoge lo aprendido en dos proyectos: un **plataformas en Phaser 3** (640×360, cuatro pantallas probadas con Playwright) y **Plumoncio** (Canvas puro, 256×192, un solo HTML publicado como artefacto). Úsala para cualquier juego nuevo de ese estilo, para ampliar uno existente o para empaquetarlo.

Scripts en `scripts/` y plantilla en `assets/`. Llámalos por la ruta absoluta de la skill (`S=<carpeta de la skill>/scripts`).

## 0. Antes de escribir código: tres decisiones (pregunta si no están claras)

1. **¿Spectrum de verdad o solo su estética?** Para que corra en un Spectrum o en un emulador, las opciones son MK1/La Churrera (Mojon Twins, sobre z88dk) o z88dk + SP1; cambian todo lo demás. Casi siempre se quiere solo la estética: 15 colores, un color por sprite, píxel grueso, borde de color y beeper. El *colour clash* (tinta + papel por celda de 8×8) es opcional: da mucho carácter, pero cuesta mucho diseñar con él.
2. **Resolución y escala.** Siempre con zoom entero y sin suavizado.

   | Interna | Escala | Para | Efecto |
   |---|---|---|---|
   | 256×192 | ×2–×4 (4:3) | demo, artefacto, purista | Spectrum exacto; deja bandas en 16:9 |
   | **640×360** | **×3 = 1920×1080** | proyecto para llenar un monitor 16:9 | píxel grueso, 40×22 tiles de 16; la elegida en el proyecto Phaser |
   | 384×216 | ×5 | muy Spectrum en 16:9 | cabe poco mundo |
   | 960×540 | ×2 | sprites pequeños | más 16 bits que Spectrum; pantallas enormes de llenar |

3. **Motor.** Ventajas e inconvenientes, dichos de forma explícita:
   - **Canvas puro**: unos KB, control total del píxel, un solo fichero de unas 400 líneas. Todo es a mano: física, animación, escenas. Ideal para demos de una pantalla y artefactos. Parte de `assets/plantilla-canvas-plumoncio.html`.
   - **Phaser 3** (~1 MB): física Arcade, animaciones, escenas, entrada unificada (teclado, mando, táctil), escalado y mapas de Tiled. Compensa si el juego va a crecer (varias pantallas, mecánicas, enemigos con comportamiento). Configúralo con `pixelArt: true`, `roundPixels: true` y zoom entero, y pon la fuente del marcador a su tamaño nativo.
   - Si el usuario no programa, el lenguaje le da igual: elige tú y justifícalo.

## 1. Gráficos

- **Personajes de terceros, nunca.** No metas personajes con copyright (Monty Mole, etc.) en un juego nuevo, ni redibujados ni "como homenaje", aunque sea para uso privado. Los gráficos extraídos con la skill `extraer-sprites-spectrum` sirven de referencia de proporciones y animación. El estilo sí es libre: la paleta, el tamaño de 16×16 o las mecánicas. Si lo piden, explica en una frase que el personaje está protegido y ofrece uno original.
- **Sprites como texto.** Cada sprite es una lista de filas de caracteres (`.` = transparente, una letra por color). Se edita a mano, se revisa en el diff y se regenera.
  - En Canvas van dentro del código: función `mk(filas, color)`, y la versión volteada para mirar a la izquierda con `flip()`.
  - En Phaser, `python3 -I $S/sprites_texto.py definiciones.py assets/sprites/` genera una tira PNG por grupo, `sprites.json` (nombre del fotograma → índice) y `preview_x4.png` para revisar. Falla con un mensaje claro si una fila no mide lo que debe. Hay un ejemplo en `assets/ejemplo_sprites.py`.
- **Criterio Spectrum.** Un color por personaje sobre transparente. Tiles de 8×8 de una sola tinta, o de 16×16 respetando más o menos una tinta por celda de 8×8. Paleta: negro, azul, rojo, magenta, verde, cian, amarillo y blanco, cada uno con dos brillos (`#cd` y `#ff`).
- **Animación mínima.** Quieto; andar en 2–4 fotogramas; salto y caída; acciones especiales (trepar, aletear). Enemigos en 2 fotogramas.
- **Hojas de referencia del usuario** (a menudo generadas por IA). Casi nunca se pueden recortar tal cual: la rejilla es irregular, hay antialias y colores fuera de paleta. Analízalas primero con `python3 -I $S/detectar_celdas.py hoja.png salida/`, que encuentra las celdas enmarcadas, estima el tamaño del píxel de origen y guarda recortes ampliados. Después **redibuja a tamaño nativo** usando la hoja como guía. Si el usuario señala una hoja favorita o una maqueta, esa manda en estilo y composición: tiles más piezas grandes de atrezo (tiendas, árboles, tejados) como decorado.
- Comprueba siempre el resultado mirando una imagen: combina varias vistas en una sola antes de leerla.

## 2. Diseño de niveles (pantallas fijas)

- **Regla de las 3×3 zonas.** Divide la pantalla en 9 zonas (1 2 3 / 4 5 6 / 7 8 9). El recorrido obligatorio cruza al menos 6, y los atajos se bloquean con muros, pozos o con la altura de salto. Documenta el recorrido en un comentario sobre el mapa (p. ej. `1 → 4 → 7 (llave) → 8 → 9 → 6 → 3 (salida)`). Llena la pantalla de alturas.
- **Objetivo y piezas.** Llave + salida, u objetos + nido. Coleccionables, peligros fijos (pinchos, agua, espinos) y una mecánica propia por pantalla: escaleras, tejados sin suelo (caer cuesta una vida), toldos que hacen de trampolín (`REBOTE_TOLDO`), cintas transportadoras (`VEL_CINTA`) o aleteo y planeo.
- **Alcanzabilidad con números**, no a ojo. La altura de salto es `v²/(2g)`: con la plantilla Canvas, 3,1²/(2·0,16) ≈ 30 px, casi 4 tiles de 8. Cada aleteo suma unos 16 px (2,3²/(2·0,16)). Separa las plataformas para que lo obligatorio quepa con margen y lo prohibido no quepa por mucho.
- **Mapas.** En Canvas, mejor como listas de colocación (`[fila, col1, col2, tipo]`) que como ASCII: no se descuadran las columnas. En Phaser sirven mapas de texto de 40 columnas con leyenda, un fichero por pantalla (`src/nivelN.js` hace `window.NIVELES.push({...})`) y capas `fondo` / `juego` / `atrezo`.
- **Enemigos justos.** Las patrullas detectan muros y bordes; no uses límites fijos, que se atascan. Los ataques se avisan antes y se pueden esquivar: un parpadeo de aviso y luego un picado en línea recta (`AVISO_PICADO`, `PAUSA_PICADO`, `VEL_PICADO`). Invulnerabilidad breve al reaparecer.
- **Constantes de ajuste** con nombre en MAYÚSCULAS al principio del código y documentadas, para que el usuario ajuste la dificultad sin tocar la lógica.

## 3. Motor: piezas que ya funcionan

- **Bucle de paso fijo** a 50 Hz (`acc += dt; while (acc >= 20) step(); render()`). Física determinista.
- **Plataformas de un solo sentido**: se aterriza solo al bajar, cuando los pies cruzan el borde superior del tile en ese paso. Saltar desde abajo las atraviesa.
- **Entrada**: O/P/Q/A y flechas, espacio para saltar (cola de pulsaciones para no perder toques breves), H para pausa, M para silencio, pausa automática al perder el foco y mando táctil con `pointer:coarse` y `setPointerCapture`.
- **Beeper**: WebAudio con onda cuadrada y barridos de frecuencia. El contexto se crea en el primer gesto del usuario. Sin sonido si no hay WebAudio.
- **Marcador**: fuente Press Start 2P a 8 px (o múltiplo) en posiciones enteras. Récord en `localStorage` dentro de try/catch.
- **Borde de color** fuera del canvas que destella con los eventos (coger, morir, abrir la salida).
- **Pantalla completa** (Phaser): tecla F y botón en el marcador; esquinas hacia fuera para entrar, hacia dentro para salir, resaltado al pasar el ratón.
- **Atajos de prueba**: `#N` en la URL salta a la pantalla N, y las teclas 1–9 también en modo desarrollo.

## 4. Probar (siempre, antes de entregar)

- **Canvas de un fichero**:
  ```bash
  node $S/smoke_canvas.js juego.html --frames 1500 \
       --keys "50:Space,200:+ArrowRight,260:Space,600:-ArrowRight" --expose "state,score,lives,level"
  ```
  Ejecuta el script del juego con un DOM mínimo, simula teclas (`F:Code` pulsa y suelta, `+` mantiene, `-` suelta) e imprime variables. Falla ante cualquier excepción. Sirve para comprobar que la partida arranca, se puntúa y se pierden vidas, no para revisar el aspecto.
- **Phaser**: copia y adapta `$S/prueba_phaser.py`. Levanta el servidor, abre Chromium con SwiftShader (`--use-gl=swiftshader --enable-unsafe-swiftshader`; sin eso no hay WebGL en el contenedor), lee la escena con `game.scene.getScene('pantalla')`, **teletransporta** al jugador a cada salto o peligro (origen en los pies, la fila se calcula con `body.bottom`), desactiva enemigos para aislar las pruebas de plataformas y guarda una captura. Escribe casos para todo el recorrido obligatorio **y** para cada atajo que debe ser imposible. Incluye uno que deba fallar para comprobar que el arnés detecta errores.
- Cuando la prueba de un salto falla, revisa también el caso: un cabezazo contra un sólido o un tiempo de pulsación demasiado corto se parecen a un fallo del nivel.
- Mira al menos una captura de cada pantalla nueva. Cuando el usuario dé su opinión al jugar ("se atasca", "no se puede esquivar"), conviértela en un caso de prueba antes de arreglarlo.

## 5. Entregar

- **Artefacto (página publicada en claude.ai)**. Diséñalo como una "carcasa": la pantalla del juego dentro de un marco con barra de estado, leyenda de teclas y mando táctil.
  - **Canvas de un fichero**: sprites dibujados en código, publicado como página única. Antes de publicar, `smoke_canvas.js`.
  - **Phaser**, comprobado en el visor real: publícalo **desde ficheros** (`publish_files`, hasta 256 por subida) con `index.html`, `src/*.js`, `lib/phaser.min.js` y `assets/*.png|json`, cargados por **ruta relativa**. Las imágenes remotas están bloqueadas; las propias funcionan.
    - **La librería**: Phaser puede ir desde cdnjs, pero como fichero propio no depende de la red y se puede comprobar aquí.
    - **Motor**: `type: Phaser.AUTO`. Si no hay WebGL cae a Canvas sin cambios visibles en pixel art.
    - **Foco**: pon `autoFocus: false`. Si no, Phaser llama a `window.focus()` al arrancar y el visor lo registra como error, porque no hubo gesto del usuario. El teclado responde tras un clic en el juego.
    - **Gestos del usuario**: el sonido (`AudioContext` creado o reanudado en un clic) y la pantalla completa (`game.scale.startFullscreen()` desde un clic, con los eventos `fullscreenfailed` y `fullscreenunsupported` y un try/catch) funcionan en el visor. También `localStorage` (en try/catch) y `#N` con `hashchange`.
    - **Texto**: no uses `setResolution()` en los textos con el motor Canvas, porque salen enormes. Lo mejor para el marcador es una fuente de mapa de bits.
  - **Comprobarlo**: con la skill `artifact-emulator` se abre en el visor real (sin WebGL). Pulsa el lienzo, mantén teclas con `page.keyboard` y lee el estado del juego desde el marco del artefacto.
- **Proyecto en el ordenador del usuario** (una carpeta propia): `index.html` + `src/` + `lib/` (Phaser y la fuente con su licencia OFL) + `assets/` + `fuentes/` (hojas originales para regenerar). Desde `file://` el navegador bloquea las imágenes y el JSON, así que hace falta servidor: `python3 $S/servidor.py 8000` (sin caché) y un `jugar.bat` que lo arranque. Añade `?v=N` a los recursos si el navegador insiste en la caché.
- **Para jugar sin instalar nada**: un `index.html` autónomo con los recursos en base64 y Phaser incrustado; funciona con doble clic y sin red. itch.io admite el juego aunque el repositorio sea privado; GitHub Pages exige repo público o plan de pago. Electron/Tauri son desproporcionados para esto.
- **GitHub**:
  - Crea el repositorio con el navegador del usuario (Claude in Chrome) abriendo `github.com/new?name=…&visibility=private&description=…`. Si no hay sesión, **el usuario inicia sesión él mismo; tú nunca escribes contraseñas**.
  - Pregunta la visibilidad antes de pulsar "Create".
  - Crea el repositorio vacío (sin README ni licencia) y sube desde la nube con un commit por pantalla o por cambio.
  - Firma los commits como el usuario, con su email *noreply* de GitHub (lo indica en Settings → Emails), y añade `Co-Authored-By: Claude`.
  - Pon una captura en el README (`docs/`).
- Si trabajas con git en una carpeta del usuario desde la shell del equipo, sin permiso de borrado se quedan ficheros `.lock` en `.git`: muévelos o pide el permiso, o deja que el usuario use git desde su sistema.

## Notas

- **Cuota.** El usuario la controla: pocas capturas, combinadas en una imagen, y pruebas automáticas en vez de idas y vueltas. Pregunta las tres decisiones del paso 0 en un solo mensaje.
- **Los gráficos son el cuello de botella, no el código.** Ofrece al principio dos vías: redibujar tú en tamaño nativo (más tosco, pero coherente) o que el usuario los rehaga en Aseprite sobre una rejilla real mientras tú haces el código.
