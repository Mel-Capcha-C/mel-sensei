# Plan del curso: Filtro de Bayes: ¿dónde está el dron?

- **Carpeta:** `src/content/cursos/bayes-filter/`
- **Estado:** publicado
- **Fuentes:** `fuentes/filtro-bayes/` — Tema 3.2 de Xin Chen (URJC) y su transcripción `tema3p2_bayes_filter.md`
- **Nivel:** introductorio · **Idioma:** español

## Decisiones tomadas

- Notación de las diapositivas de clase: tiempo discreto $k$, estado $x_k$, control $u_k$, medición $z_k$;
  «predicción» $\overline{bel}(x_k)$ y «corrección» / creencia $bel(x_k)$.
- El corredor es **circular** (después de la celda 19 viene la 0). Así la predicción conserva la
  probabilidad total; con un corredor cerrado, varias predicciones seguidas dejaban la suma en 0.
- Kalman y filtros de partículas quedan fuera: tienen su propio curso.
- La lección 3 (Markov y deducciones) es opcional (`optional: true`).

## Ejemplo común

20 celdas, puertas en 2, 7 y 15. $p(\text{puerta}\mid\text{puerta}) = 0.6$, $p(\text{puerta}\mid\text{pared}) = 0.2$.
Control «quieto» (se queda con probabilidad 1) o «+5» (avanza 4, 5 o 6 con 0.1, 0.8, 0.1).
k = 1: quieto y ve puerta → $bel(x_1)$ = 0.115 (puertas) / 0.038 (paredes).
k = 2: +5 y ve puerta → $\overline{bel}(x_2)$ = 0.100 en las celdas 0, 7 y 12; $bel(x_2 = 7)$ = 0.222.
Fuente de verdad: `public/cursos/bayes-filter/materiales/corredor.py`.

## Temario

| # | Lección | Estado |
|---|---|---|
| 1 | `01-creencia.mdx` — ¿Dónde está el dron? (video BeliefIntro) | publicada |
| 2 | `02-prediccion-y-creencia.mdx` — definiciones, modelo, ejemplo k = 1 y 2 con 4 histogramas, ejercicio con solución | publicada |
| 3 | `03-markov.mdx` — red bayesiana dinámica y deducciones (opcional) | publicada |
| 4 | `04-ciclo-completo.mdx` — algoritmo, fantasmas, aplicación interactiva (video PredictUpdateCycle) | publicada |
| 5 | `05-practica.mdx` — código NumPy y ejercicios | publicada |

## Pendientes

- Animaciones: fuente en `public/cursos/bayes-filter/materiales/animaciones_manim.py`.
