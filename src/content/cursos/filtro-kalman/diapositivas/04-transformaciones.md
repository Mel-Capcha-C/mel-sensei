---
title: "Lección 4: Funciones de variables aleatorias"
---

### Filtro de Kalman · Lección 4

# Funciones de variables aleatorias

Y = AX + B

Note:
Esta lección contiene la fórmula central de la predicción de Kalman.

---

## La densidad no se copia

$$
p(y)\,\lvert\mathrm{d}y\rvert = p(x)\,\lvert\mathrm{d}x\rvert
\qquad
p(y) = p(x)\left\lvert\frac{\mathrm{d}x}{\mathrm{d}y}\right\rvert
$$

Note:
Ejemplo: X uniforme en [0, 1] e y = 2x. La densidad de Y es 1/2 en [0, 2], no 1.

---

## Lineal en una variable

$$
y = ax + b \;\Longrightarrow\; \mu_y = a\mu_x + b,\quad \sigma_y^2 = a^2\sigma_x^2
$$

Y sigue siendo **gaussiana**

Note:
La media se escala y se traslada; la varianza solo se escala.

---

## Varias variables

$$
p(\mathbf{y}) = \frac{p(\mathbf{x})}{\lvert\det\mathbf{J}\rvert}
\qquad
\mathbf{J} = \frac{\partial \mathbf{g}}{\partial \mathbf{x}}
$$

Note:
Para y = Ax + B, el jacobiano es A.

---

## Y = AX + B

$$
\boldsymbol{\mu}_y = \mathbf{A}\boldsymbol{\mu}_x + \mathbf{B}
\qquad
\boldsymbol{\Sigma}_y = \mathbf{A}\,\boldsymbol{\Sigma}_x\,\mathbf{A}^T
$$

Note:
Vale para cualquier A, también rectangular. La predicción de Kalman es esto más el ruido R.

---

## El movimiento crea correlación

$$
\mathbf{A} = \begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix},\;
\boldsymbol{\Sigma}_x = \begin{bmatrix} 1 & 0 \\ 0 & 0.25 \end{bmatrix}
\;\Longrightarrow\;
\boldsymbol{\Sigma}_y = \begin{bmatrix} 1.25 & 0.25 \\ 0.25 & 0.25 \end{bmatrix}
$$

Note:
Posición y velocidad empiezan sin correlación; tras moverse, ρ ≈ 0.45. Esto permite a Kalman estimar la velocidad midiendo solo la posición.
