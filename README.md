# Mel Sensei

Sitio docente estático hecho con [Astro](https://astro.build) 5. Cada curso es una carpeta;
cada lección es un archivo `.mdx` con su presentación en `.md`.

> **Trabajo con Claude Code:** las instrucciones para el asistente están en `CLAUDE.md`; el temario y
> el estado de cada curso, en `docs/plan-<curso>.md`; las skills del proyecto, en `.claude/skills/`.

## Comandos

```bash
npm install          # solo la primera vez
npm run dev          # servidor de desarrollo en http://localhost:4321 (muestra borradores)
npm run build        # genera el sitio en dist/
npm run preview      # sirve dist/ para revisarlo
npm run check        # revisa todas las páginas en un navegador (escritorio y celular)
npm run shot -- /cursos/bayes-filter/creencia/   # capturas en .capturas/
```

La primera vez en un PC nuevo: `npx playwright install chromium` (para `check` y `shot`).

## Estructura

```
src/content/cursos/
└── bayes-filter/
    ├── curso.md                    # ficha del curso (frontmatter + texto «Sobre este curso»)
    ├── imagenes/                   # imágenes; se optimizan solas (WebP, varios tamaños)
    ├── lecciones/01-creencia.mdx   # una lección por archivo; el número solo ordena el archivo
    └── diapositivas/01-creencia.md # presentación de esa lección
public/cursos/bayes-filter/
    ├── videos/                     # MP4 y su imagen de portada (.jpg)
    └── materiales/                 # descargables (código, ejercicios, PDF…)
src/site.config.ts                  # nombre del sitio, bio, enlaces, cursos «próximamente»
docs/plan-<curso>.md                # temario, decisiones y estado de cada curso
fuentes/                            # PDF y transcripciones de clase (solo local, no se publica)
scripts/                            # revisión automática y capturas (Playwright)
```

La URL de una lección es `/cursos/<carpeta-del-curso>/<nombre-sin-número>/`, por ejemplo
`lecciones/02-prediccion-y-creencia.mdx` → `/cursos/bayes-filter/prediccion-y-creencia/`.

## Agregar una lección (≈ 10 minutos)

1. Copia una lección existente en `lecciones/` y renómbrala, por ejemplo `06-mi-tema.mdx`.
2. Edita el frontmatter: `title`, `order: 6`, `duration`, `objectives`, `updated`.
   Añade `optional: true` si la lección es opcional (se marca en el temario).
3. Escribe el contenido en Markdown. Matemáticas con `$...$` y `$$...$$` (KaTeX).
   No pongas fórmulas en los títulos (`##`): el índice lateral las mostraría mal.
4. Para la presentación, crea `diapositivas/06-mi-tema.md` y pon `slides: bayes-filter/mi-tema` en la lección.
5. Archivos descargables: cópialos a `public/cursos/bayes-filter/materiales/` y lístalos en `materials`.
6. `npm run build`. Si falta un campo obligatorio o un archivo, el build dice cuál.

### Componentes disponibles en las lecciones (sin importar nada)

```mdx
<Callout type="idea" title="Opcional">Texto</Callout>          {/* nota | idea | cuidado */}
<Quiz question="..." options={['A', 'B']} answer={1} explanation="..." />
<Figure src="bayes-filter/imagenes/foto.png" alt="Descripción" caption="Opcional" />
<BayesCorridorDemo />                                          {/* aplicación interactiva del corredor */}
<DynamicBayesNet />                                            {/* figura de la red bayesiana dinámica */}
<BeliefHistogram kind="pred" x="x₂" values={[0.1, 0.046, …]} caption="…" />  {/* histograma fijo de una creencia (pred = dorado, bel = azul) */}
0.100 <Ayuda>Cómo se calcula: $0.1(0.038) + \dots$</Ayuda>     {/* icono «?» con explicación; en tablas, sin «|» */}
```

Ejercicios con solución oculta: usa `<details><summary>Pregunta</summary> ... </details>`.

### Formato de las presentaciones

- Las diapositivas se separan con una línea que solo contiene `---`.
- Las notas del presentador empiezan en una línea `Note:` (se ven pulsando `S`).
- Admite tablas, código y fórmulas como las lecciones.
- PDF: abre `…/presentacion/?print-pdf` y usa Imprimir → Guardar como PDF.

## Publicación

El sitio se publica en **https://mel-capcha-c.github.io/mel-sensei/** con GitHub Pages.
Cada `git push` a la rama `main` lo compila y publica solo (`.github/workflows/deploy.yml`);
el progreso se ve en la pestaña **Actions** del repositorio y tarda 1–2 minutos.

- Configuración única en GitHub: **Settings → Pages → Source: GitHub Actions**.
- Enlaces internos: usa siempre `url('/ruta/')` en las páginas `.astro`, porque el sitio vive
  bajo `/mel-sensei/`. En el frontmatter de las lecciones (video, materiales) usa rutas relativas
  como `videos/archivo.mp4`, sin `/` al inicio.
- Dominio propio más adelante: en `astro.config.mjs` cambia `site` al dominio y borra `base`;
  luego configúralo en **Settings → Pages → Custom domain**.
