---
name: mathslides
description: Writes the reveal.js slide deck (Markdown with speaker notes) for a Mel Sensei lesson, builds it and checks every slide. Use whenever the user wants slides, a presentation, a deck, "diapositivas" or "presentación" for a lesson, or to fix an existing deck. Replaces the old PowerPoint workflow — do not generate .pptx unless the user explicitly asks for a PowerPoint file.
---

# mathslides — presentaciones de las lecciones

Cada lección tiene su presentación en Markdown, que el sitio convierte en reveal.js (sección
«Presentación» de la lección, pantalla completa, notas con `S`, PDF con `?print-pdf`).

## Entradas

- Lección (`src/content/cursos/<curso>/lecciones/NN-<slug>.mdx`). Lee la lección primero: las
  diapositivas **resumen** la lección y usan exactamente sus números y su notación.
- Audiencia (principiante / ingeniería / ambas): cambia el tono de las notas, no los números.

## Archivo

`src/content/cursos/<curso>/diapositivas/NN-<slug>.md` (mismo nombre que la lección) y en la lección
`slides: <curso>/<slug>`.

```markdown
---
title: "Lección N: Título"
---

### Curso · Lección N

# Título

Subtítulo de una línea

Note:
Lo que dice el presentador (2–4 frases, lenguaje hablado).

---

## Siguiente diapositiva
…
```

- Las diapositivas se separan con una línea que solo contiene `---`. Las notas empiezan en `Note:`.
- Admite tablas, código con ``` y fórmulas `$…$` / `$$…$$` (KaTeX).

## Reglas

- 5–8 diapositivas por lección: portada, una idea por diapositiva, cierre «Para recordar».
- Título ≤ 6 palabras; ≤ 5 viñetas; el detalle va en las notas.
- Toda fórmula larga partida con `\begin{aligned}`: el lienzo es de 1280×720.
- Si hay animación, la diapositiva donde se reproduce lo dice en la nota
  («Aquí se reproduce la animación <Escena>»).
- Las notas pueden incluir la respuesta de las preguntas al grupo.

## Revisión

```bash
npm run build
npm run shot -- "/cursos/<curso>/<slug>/presentacion/#/<n>"   # una captura por diapositiva, n = 0, 1, …
```

Mira cada captura: nada cortado por la derecha o por abajo, tablas legibles. (Las capturas esperan a
que termine la transición; si haces las tuyas, espera ~1.5 s tras cambiar de diapositiva.)
