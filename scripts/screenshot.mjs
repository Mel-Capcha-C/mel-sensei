// Capturas de pantalla para revisar una página a ojo (escritorio claro y celular oscuro).
//
//   npm run shot -- /cursos/bayes-filter/prediccion-y-creencia/
//   npm run shot -- /cursos/bayes-filter/prediccion-y-creencia/ "figure.bh"     solo ese elemento (el primero)
//   npm run shot -- /cursos/filtro-kalman/normal/presentacion/#/2              una diapositiva (espera la transición)
//   añade --live para capturar el sitio publicado, o --base http://127.0.0.1:4322/mel-sensei para `astro dev` (borradores)
//
// Guarda los PNG en .capturas/ (carpeta ignorada por git). Requiere el servidor corriendo (`npm run preview`).
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const argv = process.argv.slice(2);
const iBase = argv.indexOf('--base');
const base = iBase >= 0 ? argv[iBase + 1] : null;
const args = argv.filter((a, i) => a !== '--live' && i !== iBase && i !== iBase + 1);
const BASE = (argv.includes('--live') ? 'https://mel-capcha-c.github.io/mel-sensei' : base ?? 'http://127.0.0.1:4321/mel-sensei').replace(/\/$/, '');
const [path = '/', selector] = args;
mkdirSync('.capturas', { recursive: true });
const name = path.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'portada';
const browser = await chromium.launch();
for (const [w, h, scheme] of [[1366, 900, 'light'], [390, 844, 'dark']]) {
  const c = await browser.newContext({ viewport: path.includes('/presentacion/') ? { width: 1280, height: 720 } : { width: w, height: h }, colorScheme: scheme });
  const p = await c.newPage();
  await p.goto(BASE + path, { waitUntil: 'networkidle' });
  await p.waitForTimeout(path.includes('/presentacion/') ? 1500 : 300);
  const file = `.capturas/${name}-${w}.png`;
  if (selector) { const el = p.locator(selector).first(); await el.scrollIntoViewIfNeeded(); await el.screenshot({ path: file }); }
  else await p.screenshot({ path: file, fullPage: !path.includes('/presentacion/') });
  console.log(file);
  await c.close();
  if (path.includes('/presentacion/')) break;
}
await browser.close();
