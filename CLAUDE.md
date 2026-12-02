# Mel Sensei — instrucciones para Claude Code

Sitio docente de Mel Capcha (Ingeniero Mecatrónico, UNI): cursos de matemáticas aplicadas a robótica y
drones, en **español**. Publicado en https://mel-capcha-c.github.io/mel-sensei/ (GitHub Pages,
repo `Mel-Capcha-C/mel-sensei`, rama `main`). Mel revisa cada cambio en el sitio y pide ajustes.

## Antes de empezar una tarea

1. Lee el plan del curso: `docs/plan-<curso>.md` (temario, decisiones, ejemplo común, estado de cada
   lección). Curso nuevo → copia `docs/plan-plantilla.md` y acuerda el temario con Mel antes de escribir.
2. Material fuente en `fuentes/<curso>/` (solo local, ignorado por git). Lee las transcripciones `.md`,
   no los PDF. Si un PDF no tiene transcripción, hazla una vez.
3. Skills del proyecto (`.claude/skills/`): **mathsession** (lección completa), **mathslides**
   (presentación), **sim3blue1brown** (animación Manim).

## Comandos

```bash
npm run build                 # genera dist/
npm run preview               # sirve dist/ en http://127.0.0.1:4321/mel-sensei/
npx astro dev --port 4322     # desarrollo; es el único modo que muestra cursos en borrador
npm run check                 # revisión en navegador de todas las páginas (escritorio y celular); debe dar 0 errores
npm run check -- --live       # lo mismo sobre el sitio publicado
npm run shot -- <ruta> [selector]   # capturas en .capturas/ para revisar a ojo (añade --live para el sitio publicado)
```

Publicar = `git push` a `main`. La Action `.github/workflows/deploy.yml` construye y publica en 1–2 min;
comprueba que termina en «success» (API pública:
`https://api.github.com/repos/Mel-Capcha-C/mel-sensei/actions/runs?per_page=1`) y luego `npm run check -- --live`.
Commits en español, explicando el porqué.

### Entorno del VPS (sin sudo)

- Node: `~/.local/node/bin` (añádelo al `PATH`).
- Python con NumPy, Manim y ffmpeg: `~/.local/micromamba/envs/manim/bin/` (el Python del sistema no tiene NumPy).
- LaTeX: TinyTeX en `~/.TinyTeX` (enlaces en `~/.local/bin`). PDF a imagen: `pdftoppm`/`pdfinfo` en `~/.local/bin`.
- Chromium de Playwright necesita librerías del entorno `browserlibs`; `scripts/run-browser.sh` las añade solo.
- En otro PC: `npm install`, `npx playwright install chromium`, `pip install manim numpy`.

## Estructura

```
src/content/cursos/<curso>/curso.md               ficha del curso (status: borrador | publicado)
src/content/cursos/<curso>/lecciones/NN-<slug>.mdx lección → URL /cursos/<curso>/<slug>/
src/content/cursos/<curso>/diapositivas/NN-<slug>.md presentación (reveal.js) de esa lección
src/content/cursos/<curso>/imagenes/              imágenes optimizadas (<Figure>), portada.png
public/cursos/<curso>/materiales/                 descargables: script de números, ejercicios, animaciones_manim.py
public/cursos/<curso>/videos/                     MP4 + póster JPG
src/content.config.ts                             esquema del frontmatter (zod)
src/components/                                   componentes para las lecciones (abajo)
```

El sitio vive bajo `/mel-sensei/`: en páginas `.astro` usa siempre `url('/ruta/')`; en el frontmatter,
rutas relativas sin `/` inicial (`videos/x.mp4`). KaTeX está fijado a la versión que usa rehype-katex
(0.16.47); no lo actualices por separado o los números de ecuación se descolocan.

## Componentes para las lecciones (se usan sin importar)

| Componente | Uso |
|---|---|
| `<Callout type="nota\|idea\|cuidado" title="…">` | recuadro destacado |
| `<Quiz question options answer explanation />` | autoevaluación (texto plano: usa subíndices Unicode xₖ, no `x_k`) |
| `<Ayuda>…</Ayuda>` | icono «?» que explica cómo se obtuvo un número; en tablas, en una línea y sin `\|` |
| `<Figure src="<curso>/imagenes/x.png" alt caption />` | imagen optimizada |
| `<BeliefHistogram kind="pred\|bel" x="x₂" values={[…]} highlight ymax doors caption />` | histograma con valor al pasar el cursor |
| `<NormalDemo />` · `<EllipseLab />` | aplicaciones de la normal y de gaussianas 2D / Y = AX |
| `<BayesCorridorDemo />` · `<DynamicBayesNet />` | aplicación del corredor y red bayesiana dinámica |
| `<ThresholdLab src="cursos/<curso>/datos/x.png" value otsu alt caption />` | umbral sobre una imagen real en gris (`public/`), con histograma y conteo de manchas |
| `<MorphGrid pattern={`…`} op="apertura" />` | matriz binaria editable (`#` = 1) con erosión, dilatación, apertura y cierre |
| `<PersistenceDemo src="cursos/<curso>/datos/x.json" />` | el agua baja sobre un campo de distancia: islas, nacimientos y fusiones (datos de `escena.py --web`) |

Ejercicios con solución oculta: `<details><summary>Mostrar solución</summary> … </details>`.

## Reglas de contenido (aprendidas con las revisiones de Mel)

- **Todo número sale de un script** en `public/cursos/<curso>/materiales/` que se ejecuta; nunca a mano.
  Texto, histogramas, presentaciones, animaciones y ejercicios usan los mismos valores.
- Sigue la notación de las diapositivas de clase del curso (ver plan). No copies sus erratas: corrígelas
  en el sitio y anótalas en el plan.
- Un ejemplo resuelto muestra cada paso; junto a cada número calculado, un `<Ayuda>` con la cuenta.
  Mel valora ver el resultado: añade histogramas o figuras tras los cálculos importantes.
- Ecuaciones: si una línea no cabe en la columna (≈ 68 caracteres de texto; en celular ≈ 340 px), pártela
  con `\begin{aligned}`. `npm run check` falla si alguna ecuación necesita desplazamiento horizontal.
- **Sin fórmulas en los títulos** `##`/`###` (el índice lateral las muestra mal).
- Autoevaluaciones claras y sin ambigüedad; si una pregunta es confusa, mejor un ejercicio con solución.
- Lecciones formales o de deducción: `optional: true` en el frontmatter (se marcan en el temario).
- Interactivos: probarlos en escritorio y celular (táctil), tema claro y oscuro, también en los bordes
  (primera y última celda, valores extremos).

## Al terminar una sesión

Actualiza la tabla de estados y los pendientes de `docs/plan-<curso>.md`, haz commit y push, y verifica
el sitio publicado.
