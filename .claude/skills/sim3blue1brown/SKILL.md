---
name: sim3blue1brown
description: Creates Manim Community Edition animations in the style of 3Blue1Brown for a Mel Sensei lesson, renders them, checks every frame for overlaps and installs the MP4 and poster in the site. Use whenever the user wants to animate or visualize a math concept, a Manim scene, a "3Blue1Brown-style" video, a course cover image, or to fix/re-render an existing animation. Triggers on: "animate", "animación", "visualize", "Manim", "3Blue1Brown", "video de la lección", "portada del curso".
---

# sim3blue1brown — animaciones Manim para Mel Sensei

## Entradas

- **Tema** y **lección** a la que pertenece la animación (curso y archivo `.mdx`).
- **Idea visual** (opcional): qué debe ver el estudiante al final.

Si la animación usa números del curso, sácalos del script de materiales del curso
(`public/cursos/<curso>/materiales/*.py`) o del plan `docs/plan-<curso>.md`. Nunca inventes valores:
el video, el texto y las diapositivas tienen que coincidir.

## Estilo

- Fondo `#1C1C2E`; azul `#58C4DD`, dorado `#FFD700`, blanco para texto, rojo para resaltar.
- `Write`, `Create`, `FadeIn`, `Transform`, `GrowFromCenter`; 2–4 s por idea; `self.wait()` generoso;
  terminar con `self.wait(2)`.
- `MathTex` para fórmulas, `Text` para rótulos. **Rótulos en español** y la **misma notación que la
  lección** (por ejemplo $x_k$, $u_k$, $z_k$, $\overline{bel}$; en Kalman, R = ruido de proceso y Q = de medición).
- Reserva zonas fijas para que nada se superponga: rótulo de paso arriba a la izquierda, fórmulas en
  su propia fila debajo (no en la esquina del rótulo), objetos principales en el centro-abajo.
- Más de ~80 líneas: divide en varias escenas y numéralas antes de escribir código.

## Dónde va el código

Un archivo por curso, que también es material descargable:
`public/cursos/<curso>/materiales/animaciones_manim.py` (cabecera con el comando de render de cada escena).

## Render

```bash
# VPS de Mel (sin sudo; Manim vive en un entorno micromamba):
export PATH=$HOME/.local/bin:$PATH
~/.local/micromamba/envs/manim/bin/manim -qh --disable_caching --media_dir .manim \
  public/cursos/<curso>/materiales/animaciones_manim.py <Escena>
# Otro PC: `pip install manim` (+ LaTeX) y el mismo comando con `manim`.
# Imagen fija (portadas): añade -s
```

La salida queda en `.manim/` (ignorada por git).

## Revisión obligatoria antes de instalar

1. Hoja de contactos cada 1.5 s y mírala entera buscando textos o fórmulas superpuestos o cortados:
   ```bash
   ffmpeg -loglevel error -i .manim/videos/animaciones_manim/1080p60/<Escena>.mp4 \
     -vf "fps=1/1.5,scale=480:-1,tile=4x7" -frames:v 1 .capturas/<Escena>-hoja.jpg
   ```
   (En el VPS, ffmpeg está en `~/.local/micromamba/envs/manim/bin/ffmpeg`.)
2. Corrige y vuelve a renderizar hasta que no haya superposiciones.

## Instalar en el sitio

```bash
V=public/cursos/<curso>/videos && mkdir -p $V
cp .manim/videos/animaciones_manim/1080p60/<Escena>.mp4 $V/
ffmpeg -y -loglevel error -sseof -0.5 -i $V/<Escena>.mp4 -frames:v 1 -vf scale=1280:-1 -q:v 3 $V/<Escena>.jpg
```

En el frontmatter de la lección:

```yaml
video:
  src: videos/<Escena>.mp4
  poster: videos/<Escena>.jpg
  title: "…"
  caption: "…"
```

Portada de curso: imagen fija en `src/content/cursos/<curso>/imagenes/portada.png` + `cover`/`coverAlt` en `curso.md`.

Después: `npm run build`, `npm run check` y `npm run shot -- /cursos/<curso>/<leccion>/ video`.
