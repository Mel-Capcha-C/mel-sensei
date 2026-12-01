# Plan del curso: Filtro de Kalman: el dron con creencias gaussianas

- **Carpeta:** `src/content/cursos/filtro-kalman/`
- **Estado:** publicado (Parte 1); Parte 2 pendiente
- **Fuentes:** `fuentes/filtro-kalman/` — Tema 3.3 (`tema3p3_expectations_gaussian.md`) y Tema 3.4
  (`tema3p4_kalman_filter.md`) de Xin Chen (URJC). Leer las transcripciones, no los PDF.
- **Nivel:** intermedio · **Idioma:** español

## Decisiones tomadas

- Convención de las diapositivas (Thrun): **R = ruido de proceso, Q = ruido de medición**. Añadir una
  nota en la Parte 2 porque muchos libros (Labbe) usan la contraria.
- Se quitó la lección opcional de física (inercia, Maxwell) a pedido de Mel; se añadió la deducción
  de la gaussiana multivariada (lección 5), que va después de transformaciones porque usa el jacobiano.
- Las erratas de las diapositivas no se copian: el sitio usa la versión correcta (|det J|, covarianza
  cero ≠ independencia, ℓ < n, PDF = density). Lista en las transcripciones.
- EKF: las diapositivas no traen ejemplo numérico; usar uno propio: el dron mide la **distancia a una
  baliza** (medición no lineal).

## Ejemplo común (diapositivas 9 y 13 del Tema 3.4)

Estado en el plano $\mathbf{x} = [x, y]^T$. $\boldsymbol{\mu}_0 = [1, 1]^T$, $\boldsymbol{\Sigma}_0 = \mathbf{I}$, $\mathbf{u} = [1, 1]^T$,
$\mathbf{A} = \mathbf{I}$, $\mathbf{B} = 5\mathbf{I}$, $\mathbf{R} = [1\ 0; 0\ 3]$ ⇒ $\overline{\boldsymbol{\mu}} = [6, 6]^T$, $\overline{\boldsymbol{\Sigma}} = [2\ 0; 0\ 4]$.
$\mathbf{z} = [7, 7]^T$, $\mathbf{C} = \mathbf{I}$. Con $\mathbf{Q} = \mathbf{I}$: $\mathbf{K} = \mathrm{diag}(2/3, 4/5)$, $\boldsymbol{\mu} = [6.67, 6.80]^T$,
$\boldsymbol{\Sigma} = \mathrm{diag}(0.67, 0.80)$. Con $\mathbf{Q} = 8\mathbf{I}$: $\mathbf{K} = \mathrm{diag}(0.2, 0.33)$, $\boldsymbol{\mu} = [6.2, 6.33]^T$.
Parte 1: números en `public/cursos/filtro-kalman/materiales/gaussiana.py`. Parte 2: crear `kalman.py`.

## Temario

| # | Lección | Fuente | Estado |
|---|---|---|---|
| 1 | `01-esperanza.mdx` — esperanza, momentos, ν₂ = μ₂ − μ² | 3.3 diap. 3–5 | publicada |
| 2 | `02-normal.mdx` — normal, erf, 68-95-99.7 (NormalDemo) | 3.3 diap. 8–9 | publicada |
| 3 | `03-covarianza.mdx` — covarianza, franjas, Σ, elipses (EllipseLab) | 3.3 diap. 11–20 | publicada |
| 4 | `04-transformaciones.mdx` — p(y)\|dy\| = p(x)\|dx\|, jacobiano, AΣAᵀ | 3.3 diap. 22–24 | publicada |
| 5 | `05-deduccion-gaussiana.mdx` — deducción con x = μ + Lz | — | publicada |
| 6 | Del filtro de Bayes al de Kalman: modelos A, B, C, ε, δ, R, Q; supuestos | 3.4 diap. 3–7 | pendiente |
| 7 | Predicción: μ̄ = Aμ + Bu, Σ̄ = AΣAᵀ + R | 3.4 diap. 8–10 | pendiente |
| 8 | Corrección: innovación, S, K; Q = I vs 8I; casos límite | 3.4 diap. 11–15 | pendiente |
| 9 | Ciclo completo + aplicación 2D (elipses de predicción y corrección, R, Q, z ajustables) | 3.4 diap. 16–17 | pendiente |
| 10 | Rendimiento: GNC, R y Q, MMSE, Monte Carlo, RMSE, consistencia | 3.4 diap. 18–23 | pendiente |
| 11 | EKF: no linealidad, Taylor, jacobianos G y H (ejemplo de la baliza) | 3.4 diap. 24–35 | pendiente |
| 12 | Práctica: KF y EKF en Python + Monte Carlo | — | pendiente |

## Pendientes

- Animación Manim de la Parte 1 (la nube redonda que L estira hasta la elipse) — ofrecida, no pedida.
- Portada: `imagenes/portada.png`, escena `KalmanCover` en `public/cursos/filtro-kalman/materiales/animaciones_manim.py`.
