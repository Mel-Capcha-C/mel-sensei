// Revisión automática del sitio en un navegador real (Playwright + Chromium).
//
//   npm run check              revisa el build local (arranca `astro preview` si no está corriendo)
//   npm run check -- --live    revisa el sitio publicado en GitHub Pages
//   npm run check -- --base http://127.0.0.1:4322/mel-sensei   otra URL (p. ej. `astro dev`, que muestra borradores)
//
// Recorre todas las páginas enlazadas desde la portada y, en escritorio (1366 px, tema claro)
// y celular (390 px, tema oscuro), comprueba:
//   ERRORES  enlaces o archivos rotos, errores de JavaScript, fórmulas KaTeX inválidas,
//            desplazamiento horizontal de la página, ecuaciones más anchas que la columna
//   AVISOS   tablas que se desplazan de lado (normal en celular si tienen muchas columnas)
// Sale con código 1 si hay errores.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';

const args = process.argv.slice(2);
const arg = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const BASE = (args.includes('--live') ? 'https://mel-capcha-c.github.io/mel-sensei' : arg('--base') ?? 'http://127.0.0.1:4321/mel-sensei').replace(/\/$/, '');
const origin = new URL(BASE).origin, basePath = new URL(BASE).pathname;

// Arranca `astro preview` si se revisa localhost y no hay servidor
let server;
const up = async () => { try { return (await fetch(BASE + '/')).ok; } catch { return false; } };
if (/127\.0\.0\.1|localhost/.test(BASE) && !(await up())) {
  console.log('Arrancando astro preview…');
  server = spawn('npx', ['astro', 'preview', '--port', new URL(BASE).port || '4321', '--host', '127.0.0.1'], { stdio: 'ignore', detached: true });
  for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
  if (!(await up())) { console.error('No se pudo arrancar el servidor. ¿Ejecutaste `npm run build`?'); process.exit(2); }
}

const errors = [], warnings = [];
const browser = await chromium.launch();

// 1) Descubrir páginas y comprobar enlaces y archivos
const pages = new Set(), files = new Set(), queue = [basePath + '/'];
const ctx = await browser.newContext();
while (queue.length) {
  const path = queue.shift();
  if (pages.has(path)) continue;
  pages.add(path);
  const p = await ctx.newPage();
  const res = await p.goto(origin + path, { waitUntil: 'networkidle' });
  if (!res || !res.ok()) errors.push(`${res?.status() ?? '???'} ${path}`);
  const links = await p.evaluate(() => [...document.querySelectorAll('a[href], iframe[src], video source[src], video[src], img[src]')]
    .map((a) => new URL(a.getAttribute('href') ?? a.getAttribute('src'), location.href))
    .filter((u) => u.origin === location.origin).map((u) => u.pathname));
  for (const l of links) {
    if (/\.[a-z0-9]{2,4}$/i.test(l)) files.add(l);
    else if (l.startsWith(basePath) && !pages.has(l)) queue.push(l);
  }
  await p.close();
}
for (const f of files) {
  const r = await ctx.request.get(origin + f);
  if (!r.ok()) errors.push(`${r.status()} ${f}`);
}
await ctx.close();

// 2) Revisar cada página en escritorio y celular
for (const [w, h, scheme] of [[1366, 900, 'light'], [390, 844, 'dark']]) {
  const c = await browser.newContext({ viewport: { width: w, height: h }, colorScheme: scheme });
  for (const path of pages) {
    if (path.endsWith('/presentacion/')) continue; // las presentaciones tienen su propio lienzo de 1280×720
    const p = await c.newPage();
    p.on('pageerror', (e) => errors.push(`${w}px ${path}: JS ${e.message}`));
    await p.goto(origin + path, { waitUntil: 'networkidle' });
    const r = await p.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - innerWidth,
      katex: [...document.querySelectorAll('.katex-error')].map((e) => e.textContent.slice(0, 60)),
      eqs: [...document.querySelectorAll('.prose .katex-display')].filter((e) => e.scrollWidth > e.clientWidth + 2)
        .map((e) => `${e.scrollWidth - e.clientWidth}px de más: ${(e.querySelector('annotation')?.textContent ?? '').replace(/\s+/g, ' ').slice(0, 60)}`),
      tables: [...document.querySelectorAll('.prose table')].filter((e) => e.scrollWidth > e.clientWidth + 2)
        .map((e) => `${e.scrollWidth - e.clientWidth}px: ${e.textContent.trim().slice(0, 40)}`),
    }));
    if (r.overflow > 0) errors.push(`${w}px ${path}: la página se desplaza ${r.overflow}px de lado`);
    r.katex.forEach((k) => errors.push(`${w}px ${path}: KaTeX inválido «${k}»`));
    r.eqs.forEach((e) => errors.push(`${w}px ${path}: ecuación ancha, ${e}`));
    r.tables.forEach((t) => warnings.push(`${w}px ${path}: tabla desplazable ${t}`));
    await p.close();
  }
  await c.close();
}
await browser.close();
if (server) process.kill(-server.pid);

console.log(`\nRevisadas ${pages.size} páginas y ${files.size} archivos en ${BASE}`);
if (warnings.length) console.log(`\nAvisos (${warnings.length}):\n  ` + warnings.join('\n  '));
if (errors.length) { console.log(`\nERRORES (${errors.length}):\n  ` + [...new Set(errors)].join('\n  ')); process.exit(1); }
console.log('\nSin errores.');
