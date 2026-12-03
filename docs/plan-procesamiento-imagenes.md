# Plan del curso: Procesamiento digital de imágenes: contar peces sin IA

- **Carpeta:** `src/content/cursos/procesamiento-imagenes/`
- **Estado:** temario **aprobado por Mel (13 lecciones, 2026-12-01)**; curso en `borrador`; las 14 lecciones escritas (la 14, pedida por Mel el 2026-12-03) (2026-12-02).
- **Fuentes:** el contador de peces de Mel, repositorio público
  <https://github.com/Mel-Capcha-C/Fish_Counter_PDI> (copia local:
  `/home/mel/data/claude/fish_count_PDI/Fish_Counter_v02`): `README.md`, `CLAUDE.md`, `CLAUDE_HP.md`,
  `CHANGELOG.md` y el núcleo `fishcounter/core/` (`segmentacion.py`, `separacion.py`, `tracking.py`,
  `oclusiones.py`, `motor.py`). Referencia: rama **`vivo-camara`** (commit `5b500b4`, futura 2.0.0),
  porque solo ella tiene `autocalibracion.py` y `roi.py`; el algoritmo de conteo es el de
  `algoritmo-v1` (mismos conteos: m4 198, m8 495, m21 986). No hay PDF de clase: la «diapositiva» de
  referencia es el código. Las reseñas de `Paper/Review/` (Li 2020, Cui 2025) solo para el contexto de
  la lección 1; no se transcriben ni se suben.
- **Dataset:** FCDataZJU, Zhou, Jialong (2022), figshare,
  <https://doi.org/10.6084/m9.figshare.21601548.v2>, licencia **CC BY 4.0**. Local en
  `Fish_Counter_v02/21601548/FCDataZJU/` (`MicropterusSalmoides/{200,500,800,1000}` y
  `CarassiusAuratus/{500,805,879}`; cada uno con `videos/`, `images/<video>/<n>.jpg` 1280×720 y
  `labels/<video>/<n>.xml` con cajas VOC).
- **Público y nivel:** estudiantes de ingeniería (mecatrónica) con Python básico; intermedio.
- **Idioma:** español.

## Idea del curso

Cada lección es **una etapa del contador real**, en el mismo orden que `core/motor.py`:
imagen → campo plano → suavizado → umbral → apertura → componentes → estáticos → separación →
tracking → oclusiones → conteo. Al final del curso el estudiante ha construido, pieza a pieza, una
versión didáctica del contador y sabe por qué cada parámetro del perfil (`umbral`, `area_min`,
`solidez_libre`, `razon`…) tiene el valor que tiene.

## Decisiones tomadas (aprobadas por Mel el 2026-12-01)

- **13 lecciones**, en cuatro partes (abajo).
- **Solo técnicas clásicas**, como el proyecto («Solución A»: sin CNN ni YOLO). La lección 1 explica por
  qué, con las reseñas como contexto.
- **Imágenes reales de FCDataZJU** donde la lección lo aproveche (Mel, 2026-12-01). Es CC BY 4.0: se
  pueden publicar con atribución. Reglas:
  - Solo **cuadros sueltos o recortes** elegidos por un script (`materiales/escena.py`), nunca el
    dataset ni videos completos. Pocos cuadros, optimizados con `<Figure>`.
  - Cada figura con un cuadro del dataset lleva en el `caption` «Cuadro de FCDataZJU (Zhou, 2022),
    CC BY 4.0». La ficha del curso y la lección 1 tienen la cita completa con el DOI. Indicar si la imagen
    fue modificada (recortada, umbralizada…).
  - Los scripts descargables leen el dataset desde una ruta que el estudiante configura (con el enlace
    de descarga), no lo incluyen.
  - **Matrices pequeñas sintéticas** (8×8, recortes de 12×12) para las cuentas a mano, porque un cuadro
    real no se puede seguir píxel a píxel; cuando sea posible, el recorte sale de un cuadro real.
- **Enlaces al repositorio del contador:** cada lección enlaza el archivo y la función de su etapa en
  GitHub, fijados a la rama `vivo-camara` mientras no se publique la 2.0.0; después, a la etiqueta
  `v2.0.0` (pendiente: cambiar los enlaces cuando exista).
- **Notación de OpenCV y del código:** imagen $f(x, y)$ con $x$ = columna (hacia la derecha) e
  $y$ = fila (hacia abajo); en NumPy `f[y, x]`. Gris en $[0, 255]$; binaria en $\{0, 1\}$ con
  **1 = pez** (umbralización inversa: pez oscuro sobre fondo claro).
- **Nombres de los parámetros** iguales a los del perfil (`nivel`, `umbral`, `apertura`, `area_min`,
  `solidez_libre`, `hueco_max`, `razon`, `cima_min`…), para que el curso sirva de manual del contador.
- **Código didáctico, no el del contador:** cada lección implementa la técnica en pocas líneas (NumPy
  primero, luego la función de OpenCV equivalente) y compara con el resultado de OpenCV. El código
  optimizado del contador (bisección de niveles, bloques de filas, estáticos «holgados») queda fuera.
- **Tracking:** se enlaza con los cursos del filtro de Bayes y de Kalman (predicción + corrección,
  verosimilitud gaussiana) en vez de repetirlos.
- Fuera del curso: interfaz Qt, Raspberry Pi y cámara en vivo, rendimiento (quizá un anexo al final).

## Ejemplo común

Script `public/cursos/procesamiento-imagenes/materiales/escena.py`:

- **Video de referencia:** `MicropterusSalmoides/200/videos/m4.mp4` (200 lubinas, el contador cuenta
  198; 499 cuadros, MPEG-4, «30 fps» según el archivo). **Cuadro 300**: cuatro peces (uno aislado arriba,
  dos sueltos abajo a la derecha, dos pegados a la pared). Píxel de pez (940, 309), BGR (69, 82, 105),
  gris 87; borde superior del pez en la columna 940 entre y = 287 (180) e y = 288 (122). Fondo: mediana
  de 60 cuadros repartidos en el video.
- **Ojo:** las imágenes de `images/<video>/` del dataset **no** son los cuadros del video: están
  recortadas al canal (≈ 81 px a la izquierda, 54 arriba, un poco giradas) y reescaladas a 1280×720;
  sus cajas de `labels/` están en esas coordenadas. El sitio usa los cuadros del **video** (lo que ve el
  contador). Si se usan las cajas como verdad de terreno, hay que transformarlas.
- **Matriz de juguete 8×8** para las cuentas a mano (umbral, erosión, etiquetado, distancia).
- Parámetros con los valores de `canal_fcdatazju` + `pez_lubina` (`nivel` = 200, `gauss` = 3,
  `fondo_cuadros` = 60, `umbral` = 146, `apertura` = 3, `area_min` = 350, `solidez_libre` = 0,94,
  `razon` = 0,88, `cima_min` = 7,5): los mismos del contador, porque los cuadros son 1280×720 reales.

## Temario aprobado

| # | Lección (archivo) | Contenido | Fuente (contador) | Estado |
|---|---|---|---|---|
| **Parte 1** | **La imagen y su preparación** | | | |
| 1 | `01-imagen-digital.mdx` | El problema (contar truchas en un canal), por qué sin IA; el dataset FCDataZJU; imagen como matriz, píxel, coordenadas, luminancia Y desde BGR, histograma, ROI (a mano y automática con el fondo vacío) y giro de 90° / cambio de escala a 1280×720 | README, `segmentacion.recortar`, `roi.detectar`, `perfil.fx/fy` | escrita (falta revisión de Mel) |
| 2 | `02-campo-plano.mdx` | Retroiluminación no uniforme; fondo por **mediana temporal** (por qué la mediana y no la media cuando pasa un pez); ganancia nivel/fondo; saturación a 255 | `ganancia`, `campo_plano` | escrita (falta revisión de Mel) |
| 3 | `03-filtrado.mdx` | Ruido; **convolución** y correlación; kernel gaussiano 3×3 separable; bordes de la imagen | `suavizar` | escrita (falta revisión de Mel) |
| **Parte 2** | **Segmentación** | | | |
| 4 | `04-umbralizacion.mdx` | Umbral global inverso (pez si $g < 146$; en OpenCV, `THRESH_BINARY_INV` con 145); elegirlo con el histograma (fondo en 200, pez < 146); Otsu como comparación; qué pasa si cambia la exposición (interactivo: deslizador de umbral) | `umbralizar`, README nivel 2 | escrita (falta revisión de Mel) |
| 5 | `05-morfologia.mdx` | Elemento estructurante (el del contador: elipse 3×3 de OpenCV); erosión, dilatación, **apertura** y cierre; quitar ruido sin perder el pez (interactivo en la matriz 8×8) | `abrir` | escrita (falta revisión de Mel) |
| 6 | `06-componentes.mdx` | Conectividad 4 y 8 (el contador usa 4 para las manchas y 8 para las cimas: por qué); **etiquetado en dos pasadas** (unión-búsqueda); área y caja; `area_min`; **supresión de estáticos** por persistencia temporal | `componentes`, `Estaticos` | escrita (falta revisión de Mel) |
| **Parte 3** | **Separar peces que se tocan** | | | |
| 7 | `07-forma.mdx` | Contorno, envolvente convexa, **solidez**; relleno de huecos (brillos que crean cuellos falsos) | `solidez`, `rellenar_huecos` | escrita (falta revisión de Mel) |
| 8 | `08-distancia.mdx` | **Transformada de distancia** (euclidiana, chamfer, máscara 5×5 de OpenCV); promedio en tres umbrales; cortes en el borde de la ROI | `campo_distancia` | escrita (falta revisión de Mel) |
| 9 | `09-persistencia.mdx` | Barrido de niveles: nacimiento y fusión de **cimas**, `razon` y `cima_min` (persistencia topológica); reparto por **crecimiento de regiones**; por qué no `cv2.watershed` (el defecto del prototipo). Animación Manim del «agua que baja» | `cimas_completo`, `repartir` | escrita (falta revisión de Mel) |
| **Parte 4** | **Del cuadro al video: seguir y contar** | | | |
| 10 | `10-movimiento.mdx` | Modelo de movimiento: salto polinomial en (x, y), residuo **AR(1)**, incertidumbre que crece con los pasos; ajuste por **mínimos cuadrados** (calibración) y votación de desplazamientos (calibración automática) | `_prediccion`, `perfil.salto`, `calibracion`, `autocalibracion` | escrita (falta revisión de Mel) |
| 11 | `11-asociacion.mdx` | **Razón de verosimilitudes** «mismo pez» vs «salió uno y entró otro»; colas pesadas (mezcla de gaussianas); **algoritmo húngaro** con un ejemplo 3×3 a mano | `_puntaje`, `paso` | escrita (falta revisión de Mel) |
| 12 | `12-conteo.mdx` | Pistas nuevas, perdidas y terminadas; confirmación con ≥ 2 vistas; **recuperación de oclusiones**; métricas (error total, error medio por video, compensación) y validación honesta (sobreajuste a FCDataZJU) | `motor`, `oclusiones`, README «Resultados y límites» | escrita (falta revisión de Mel) |
| 13 | `13-practica.mdx` | Práctica: el contador didáctico completo en Python + OpenCV sobre un video de FCDataZJU; comparar con el conteo real; ajustar un parámetro y ver qué cambia | — | escrita (falta revisión de Mel) |
| 14 | `14-resumen.mdx` | Resumen: el algoritmo en un diagrama de flujo para artículo (TikZ, español e inglés), qué hace cada etapa, m4 de principio a fin, tabla de parámetros, supuestos y resultados | todo el contador | escrita (falta revisión de Mel) |

Posibles `optional: true`: la deducción del etiquetado por unión-búsqueda (6), la máscara chamfer (8)
y la calibración por mínimos cuadrados (10).

Estados: pendiente → escrita → revisada por Mel → publicada.

## Interactivos y animaciones previstos

- `ThresholdLab`: deslizador de umbral sobre un cuadro real con su histograma (lecciones 4 y 6).
- `MorphGrid`: matriz 8×8 editable con erosión / dilatación / apertura paso a paso (lección 5).
- `PersistenceDemo`: el nivel baja y las cimas nacen y se funden (lección 9, **hecho**).
- Manim: portada del curso; la mediana temporal de un píxel (2, **hecha**); el barrido de niveles (9, **hecha**);
  predicción + asociación húngara (11, **hecha**: `Asociacion`, 54 s).

## Pendientes y notas para la próxima sesión

- **Lección 1 escrita** (2026-12-01): lección, presentación (8 diapositivas), figuras y `escena.py`.
  Esperando la revisión de Mel en `npx astro dev --port 4322` (el curso es borrador: no sale en el sitio
  publicado).
- **Entorno:** el entorno `manim` ya tiene OpenCV 5.1.0, SciPy y matplotlib (2026-12-01). El contador usa
  OpenCV 4.10 en la Pi: si un número difiere entre versiones, decir cuál se usó (el script lo imprime).
- `escena.py` necesita el dataset: `--datos /home/mel/data/claude/fish_count_PDI/Fish_Counter_v02/21601548/FCDataZJU`
  y `--figuras src/content/cursos/procesamiento-imagenes/imagenes` para regenerar las figuras.
- `npm run shot` admite ahora `--base http://127.0.0.1:4322/mel-sensei` para capturar borradores (con
  `astro dev` corriendo). Con `fullPage`, las imágenes de más abajo salen en blanco (carga diferida):
  capturarlas con un selector, p. ej. `"figure >> nth=2"`.
- **Portada provisional:** el cuadro 300 recortado a la ROI. Pendiente una portada Manim (`sim3blue1brown`).
- **Lección 2 escrita** (2026-12-01): modelo f = F·t, mediana temporal (píxel (75, 491) de m4: 4 de 60
  muestras con pez, mediana 188, media 181.90), ganancia y corrección con truncamiento (pez 87 → 76),
  resultado (< 146: 41 674 → 16 751; fondo oscuro 25 235 → 13). En m4 la media y la mediana difieren
  ≤ 6.85 (pocos peces); en m21 (1000 peces) ≤ 12.8: la ventaja de la mediana es sobre todo teórica en
  estos videos, y la lección lo dice.
- **Animación `MedianaTemporal`** (lección 2, 32 s, 2026-12-01): las 60 muestras del píxel (75, 491), la
  media, el ordenamiento y la mediana (puestos 30 y 31). Código en `materiales/animaciones_manim.py`
  (datos copiados de la salida de `escena.py`), video en `public/cursos/procesamiento-imagenes/videos/`.
- **Lección 3 escrita** (2026-12-01): con σ = 0 y tamaño 3, OpenCV usa el núcleo fijo [1, 2, 1]/4 (no la
  gaussiana muestreada) y redondea las mitades hacia arriba (floor(x + 0.5)). En el cuadro 300 el
  suavizado casi no baja el ruido del fondo (2.88 → 2.81: no es ruido independiente) pero sí las manchas
  bajo 146 (27 → 10; menores de 10 px, 21 → 5). La lección lo cuenta así.
- **Lección 4 escrita** (2026-12-01) con el interactivo `ThresholdLab` (imagen
  `public/cursos/procesamiento-imagenes/datos/suave-cuadro300.png`, generada con `escena.py --web`; sus
  conteos coinciden con el script, probado en escritorio y celular táctil, T = 0…255). Resultados: Otsu da
  145 en el cuadro 300 (la misma regla que el contador) pero 199 en el cuadro 100 vacío (139 199 píxeles
  «pez»); con un 20 % menos de luz, 65 manchas; con un 30 % menos, todo el canal.
- `escena.py` ahora se ejecuta con `--figuras src/content/cursos/procesamiento-imagenes/imagenes --web
  public/cursos/procesamiento-imagenes/datos`.
- **Lección 5 escrita** (2026-12-01) con el interactivo `MorphGrid`: matriz de juguete de **11 × 10** (no
  8 × 8: en 8 × 8 la apertura borraba casi todo el pez) con un pez con hueco, una cola de 1 px y un punto;
  bordes como OpenCV (fuera = 1 al erosionar, 0 al dilatar). Probado en escritorio y celular. Cuadro 300:
  la apertura deja 4 manchas de pez (10 → 4) y quita 56 píxeles.
- **Lección 6 escrita** (2026-12-02): conectividad 4/8, etiquetado en dos pasadas (versión propia en
  `escena.py`, igual a OpenCV), área mínima con todo m4 (751 manchas, 217 < 350; hueco entre 296 y 403) y
  estáticos con el video **c3** (carpines): una mancha borrosa desde el cuadro 451 se marca estática en
  360 cuadros, igual que la clase `Estaticos` del contador. Revisión exploratoria (no está en el script):
  con el contador, c3 es el **único** de los 52 videos con objetos estáticos.
- **Lección 7 escrita** (2026-12-02): solidez de las 4 manchas del cuadro 300 (el pez curvo de arriba
  también es sospechoso, 0.905); en m4, 326 de 534 manchas libres; relleno de huecos con el pez curvo
  de la mancha 1 del cuadro 285 (huecos de 1, 10 y 35 px a 105). Las funciones propias de `escena.py`
  dan los mismos conteos que `separacion.py`.
- **Lección 8 escrita** (2026-12-02). Hallazgo: la «pareja de la pared» del cuadro 300 cruza el canal
  junta y en el **cuadro 302** forma una V (mancha de 6858 px): es el ejemplo de separación de las
  lecciones 8 y 9. En el cuadro 300 el contador NO la separa (una sola cima). `campo_distancia` de
  `escena.py` es idéntico al del contador (diferencia 0.0) en las manchas de los cuadros 300 y 302.
  Los peces cruzan el canal en ~3 cuadros: no suponer que un pez sigue en el mismo sitio dos cuadros
  después.
- **Lección 9 escrita** (2026-12-02): barrido de niveles propio (`barrido` en `escena.py`, igual a
  `cimas_completo`) y reparto (`repartir`, igual al del contador): mismas cimas en las 208 sospechosas de
  m4 (183 con 1 cima, 23 con 2, 2 con 3 → 27 peces recuperados) y el mismo reparto del cuadro 302
  (3544 + 3314). La pareja de la pared del cuadro 300 tiene una sola cima (33.79): no se separa.
  Interactivo `PersistenceDemo` (datos en `datos/persistencia.json`, generados con `--web`; el número de
  islas coincide con OpenCV en todos los niveles) y animación `AguaQueBaja` (40 s, perfiles 1D de juguete;
  sus valores evitan los niveles del barrido, que caen en números pares).
- **Lección 10 escrita** (2026-12-02). `escena.py` tiene ahora la detección completa (`detectar_video`:
  mismas cajas que el `Motor` del contador en m21, m22 y m23, 0 cuadros distintos) y la corre en los 26
  videos de lubina en paralelo (unos 2 min con 4 núcleos; requiere SciPy para el emparejamiento húngaro).
  Calibración con peces aislados: 2210 pares y 425 ternas, c0 = 499.64, σx = 53.51, ρ = 0.8488,
  σx2 = 24.56; automática: 372 508 votos, pico (495.0, 15.3), 11 324 pares, c0 = 502.95, ρ = 0.764. Ambas
  iguales a `python -m fishcounter.calibrar --ver`. El perfil guardado (c0 = 499.31, ρ = 0.832) viene de
  una versión anterior de la detección: la lección lo dice y las lecciones 11 y 12 usarán los valores
  guardados. Ejemplo: el pez lento de m4, cuadros 403–405 (residuo −60.2; con memoria el error del
  siguiente salto baja de −59.6 a −8.6). `Estaticos` guarda ya las celdas reducidas (más rápido; las
  salidas de las lecciones 1 a 9 no cambian).
- **Lección 11 escrita** (2026-12-02). `Rastreador` de `escena.py` = `tracking.py` del contador (mismos ids
  cuadro a cuadro en m4, m21 y m10; m4: 205 pistas, 198 confirmadas, y el contador da 198 + 0 recuperadas).
  Ejemplo: cuadro 355 de m4, pistas 149/150/152 con detecciones 2/3/4: voraz 25.12 (la 152 sin pareja),
  óptima 28.55; su 3 × 3 necesita un ajuste (1.81) en el húngaro a mano (`hungaro_a_mano`). Ejercicio con
  el cuadro 223 (voraz 13.40 frente a 18.96). En los 26 videos: 7468 cuadros con parejas posibles, la voraz
  difiere en 305 y enlaza 112 menos. Animación `Asociacion` (54 s; datos copiados de la salida de
  `escena.py`). `escena.py` completo tarda ~1.5 min con 4 núcleos.
- **Lección 12 escrita** (2026-12-02). `escena.py` cuenta los 52 videos (detecciones con área y razón,
  `buscar_oclusion`, `contar`) con los **mismos** conteos, confirmadas y recuperadas, que el `Motor` del
  contador en los 52. Lubinas: 15 797 de 16 000 (−1.27 %), |error| medio 1.12 %, siempre de menos (22 de
  menos, 4 exactos). Carpines: 18 242 de 18 167 (+0.41 %), |error| medio 0.66 %, con compensación (125
  peces de error por video, 75 en el total). La recuperación empeora el grupo de 879 carpines (0.47 → 0.88 %).
  Ejemplo de pez oculto: m8, pista 396 (cuadros 243–244, mancha 2.73 × su área habitual).
  **Aviso para Mel:** el README dice «error medio de 0,7 a 1,3 % según el grupo de videos»; hoy los grupos
  van de 0.55 % (carpín 500) a 1.96 % (lubina 800). La lección da los números del script, sin citar el README.
- `escena.py` completo tarda ~3 min con 4 núcleos (detecta los 52 videos).
- **Lección 13 escrita** (2026-12-02): `materiales/contador_didactico.py` (448 líneas, un solo archivo,
  opciones `--umbral`, `--area-min`, `--razon`, `--sin-separar`, `--sin-memoria`, `--sin-recuperar`,
  `--pez carpin`, `--real`) da los mismos conteos que el contador en los **52** videos (comprobado aparte,
  no en `escena.py`). Experimentos con las 6 lubinas de 800 (`escena.py --experimentos`, ~3 min más):
  sin separar −357, sin recuperar −46, razón 0.80 −33, sin memoria −28, área 600 −13; umbral 130/160 +1/+8,
  área 200 +9, razón 0.95 +8 (la lección advierte que elegirlos así sería sobreajuste).
  Aviso técnico: el pool de los experimentos usa `spawn`; con `fork` después de usar OpenCV en el proceso
  padre los procesos se bloqueaban.
- **Lección 14 escrita** (2026-12-03, a pedido de Mel): resumen con el diagrama de flujo del algoritmo
  «como para un artículo». Fuente `materiales/diagrama_algoritmo.tex` (TikZ, `standalone`, Latin Modern Sans
  + `sansmathfonts`; `\def\ingles{}` da la versión en inglés), PDF vectorial de 18.3 cm de ancho (cabe en
  el ancho de texto de una revista a dos columnas con letra de 8 pt) y PNG a 220 ppp para el sitio y la
  presentación. En TinyTeX se instalaron `pgf` y `sansmathfonts`. Para recompilar:
  `pdflatex diagrama_algoritmo.tex` y `pdflatex -jobname=diagrama_algoritmo_en "\def\ingles{}\input{diagrama_algoritmo}"`,
  luego `pdftoppm -r 220 -png` y copiar a `imagenes/diagrama-algoritmo.png` y `materiales/diagrama_algoritmo.png`.
- **El curso está completo** (14 lecciones), en `borrador` hasta que Mel lo revise. Pendientes:
  1. Revisión de Mel de las 14 lecciones; después, `status: publicado` en `curso.md`.
  2. Portada Manim del curso (la actual es provisional).
  3. Enlaces de `vivo-camara` a `v2.0.0` cuando exista la etiqueta.
  4. README del contador: su «0,7 a 1,3 %» no coincide con los grupos de hoy (0.55–1.96 %); decidir si
     actualizarlo.
- Cuando exista la etiqueta `v2.0.0` del contador, cambiar los enlaces de `vivo-camara` a `v2.0.0`.
