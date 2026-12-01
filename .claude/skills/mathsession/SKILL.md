---
name: mathsession
description: Plans and builds a complete Mel Sensei lesson or teaching session on a math topic — lesson page, worked numbers, interactive elements, exercises, slides (/mathslides), Manim animation (/sim3blue1brown) and, for live classes, a timed session plan. Use when the user wants a new lesson, a new course, a full class or "sesión", or to turn source material (PDFs in fuentes/) into lessons.
---

# mathsession — de un tema a una lección publicada

Lee primero `CLAUDE.md` (reglas del sitio) y el plan del curso `docs/plan-<curso>.md`. Si el curso es
nuevo, copia `docs/plan-plantilla.md`.

## 1. Acordar antes de escribir

- Fuentes: `fuentes/<curso>/`. Si hay PDF sin transcribir, transcríbelo una vez a `fuentes/<curso>/<tema>.md`
  (con las fórmulas en LaTeX y las erratas anotadas) y trabaja desde el `.md`.
- Propón el temario (lecciones, contenido, fuente de cada una) y **espera la aprobación** de Mel.
  Anótalo en el plan junto con las decisiones (notación, ejemplo común, qué queda fuera).
- Una sesión de Claude Code = una o dos lecciones. Al terminar, actualiza la tabla de estados del plan.

## 2. Números primero

Crea o amplía `public/cursos/<curso>/materiales/<script>.py` con **todos** los números de la lección,
ejecútalo y copia los valores desde su salida (en el VPS: `~/.local/micromamba/envs/manim/bin/python`).
Ese script se publica como material descargable.

## 3. La lección (`lecciones/NN-<slug>.mdx`)

Frontmatter: `title`, `course`, `order`, `duration`, `description`, `objectives` (≥ 1), `prerequisites`,
`slides`, `video?`, `materials`, `updated`, `optional?`. Contenido según `CLAUDE.md`:
explicación → fórmulas → ejemplo resuelto con `<Ayuda>` junto a cada número calculado → figura o
aplicación interactiva → código → «Comprueba lo aprendido» (`<Quiz>` y ejercicios con
`<details><summary>Mostrar solución</summary>`).

## 4. Presentación y animación

- Presentación: sigue la skill **mathslides**.
- Animación (si aporta): sigue la skill **sim3blue1brown**. Al menos una por curso; ideal una cada ~2 lecciones.

## 5. Revisar y publicar

```bash
npm run build && npm run check        # 0 errores; los avisos de tablas en celular son aceptables
npm run shot -- /cursos/<curso>/<slug>/     # mira las capturas: escritorio claro y celular oscuro
git add -A && git commit && git push  # publica; confirma que la Action de GitHub termina en «success»
```

Cursos nuevos: `status: borrador` hasta que Mel los apruebe (se ven con `npx astro dev --port 4322`).

## 6. Sesión en vivo (solo si se pide)

`docs/sesion-<tema>.md` con: cronograma minuto a minuto (tabla Tiempo | Actividad | Recurso | Nota),
una animación cada ~10 min, pausas `[Preguntas: 2 min]`, guiones de transición hacia y desde cada
animación, lista técnica (sitio abierto, presentación en pantalla completa, video de respaldo) y
material de seguimiento (2–3 ejercicios y un resumen para el chat).
