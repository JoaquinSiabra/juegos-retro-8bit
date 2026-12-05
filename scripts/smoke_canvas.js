// Prueba sin navegador de un juego Canvas de un solo fichero (como la plantilla Plumoncio).
//
//   node smoke_canvas.js juego.html [--frames 3000] [--keys "10:Space,60:+ArrowRight,200:-ArrowRight"]
//          [--expose "state,score,lives,P"]
//
// Extrae el último <script> del HTML, lo ejecuta con un DOM mínimo, avanza N fotogramas de
// 20 ms (50 Hz) y simula teclas: "F:Code" pulsa y suelta en el fotograma F, "F:+Code" la
// mantiene, "F:-Code" la suelta. Falla (código 1) ante cualquier excepción.
// --expose NOMBRES: inyecta al final del script una función que publica esas variables
// (deben existir en el ámbito del script) y las imprime cada 500 fotogramas y al final.
'use strict';
const fs = require('fs');
const args = process.argv.slice(2);
if (!args.length) { console.error('uso: node smoke_canvas.js juego.html [--frames N] [--keys ...] [--expose a,b]'); process.exit(2); }
const opt = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const html = fs.readFileSync(args[0], 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (!scripts.length) { console.error('no hay <script> en línea'); process.exit(2); }
let js = scripts[scripts.length - 1];
const expose = (opt('--expose', '') || '').split(',').filter(Boolean);
if (expose.length) {
  const body = expose.map(n => `${n}: (typeof ${n} === 'undefined' ? undefined : ${n})`).join(', ');
  js = js.replace(/}\s*$/, `\nglobalThis.__snap = () => ({${body}});\n}`);   // script envuelto en { }
}

// --- DOM mínimo -------------------------------------------------------------------
const handlers = {};
const ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : () => ({ width: 0 })), set: (t, k, v) => ((t[k] = v), true) });
function el() {
  const h = {};
  return { getContext: () => ctx, addEventListener: (t, f) => ((h[t] = h[t] || []).push(f)), _h: h,
    style: {}, classList: { add() {}, remove() {}, toggle() {} }, dataset: {}, focus() {}, setPointerCapture() {},
    width: 0, height: 0, textContent: '', querySelectorAll: () => [] };
}
const els = {};
global.document = { getElementById: id => (els[id] = els[id] || el()), createElement: () => el(),
  querySelectorAll: () => [], querySelector: () => el(), fonts: { ready: Promise.resolve(), load: () => Promise.resolve() } };
global.window = global;
global.addEventListener = (t, f) => (handlers[t] = handlers[t] || []).push(f);
global.localStorage = { _d: {}, getItem(k) { return this._d[k] ?? null; }, setItem(k, v) { this._d[k] = String(v); } };
global.location = { hash: '' };
let raf = null; global.requestAnimationFrame = f => { raf = f; return 1; };
let now = 0; global.performance = { now: () => now };
global.AudioContext = undefined;   // sin sonido en la prueba

// --- guion de teclas ---------------------------------------------------------------
const plan = {};
for (const s of (opt('--keys', '') || '').split(',').filter(Boolean)) {
  const [f, code] = s.split(':'); (plan[+f] = plan[+f] || []).push(code);
}
const fire = (type, code) => (handlers[type] || []).forEach(h => h({ code, key: code, repeat: false, preventDefault() {} }));

try {
  (0, eval)(js);
} catch (e) { console.error('ERROR al cargar:', e); process.exit(1); }
const frames = +opt('--frames', 3000);
const snap = () => (globalThis.__snap ? JSON.stringify(globalThis.__snap(), (k, v) => (typeof v === 'number' ? Math.round(v * 10) / 10 : v)) : '');
try {
  for (let f = 1; f <= frames; f++) {
    for (const c of plan[f] || []) {
      if (c[0] === '+') fire('keydown', c.slice(1));
      else if (c[0] === '-') fire('keyup', c.slice(1));
      else { fire('keydown', c); fire('keyup', c); }
    }
    now += 20; if (raf) { const r = raf; raf = null; r(now); }
    if (expose.length && f % 500 === 0) console.log('f' + f, snap());
  }
} catch (e) { console.error('ERROR en ejecución:', e); process.exit(1); }
console.log(`OK: ${frames} fotogramas sin errores` + (expose.length ? ' ' + snap() : ''));
