"""Servidor local sin caché para probar juegos web (Phaser carga imágenes y JSON, y desde
file:// el navegador lo bloquea; con http.server normal el navegador cachea y "no se ven"
los cambios).

  python3 servidor.py [puerto=8000] [carpeta=.]

Abre http://localhost:PUERTO/  (añade #2 a la URL si el juego admite saltar de pantalla).
"""
import functools, http.server, sys


class SinCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    carpeta = sys.argv[2] if len(sys.argv) > 2 else '.'
    h = functools.partial(SinCache, directory=carpeta)
    with http.server.ThreadingHTTPServer(('127.0.0.1', puerto), h) as s:
        print('Juego en http://localhost:%d/  (Ctrl+C para parar)' % puerto)
        s.serve_forever()
