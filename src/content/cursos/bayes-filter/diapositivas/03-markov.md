---
title: "Lección 3 (opcional): Markov y deducciones"
---

### Filtro de Bayes · Lección 3 · Opcional

# La suposición de Markov

Y de dónde salen las fórmulas

Note:
Lección formal. Quien solo quiera usar el filtro puede pasar a la lección 4.

---

## Red bayesiana dinámica

- $u_k \rightarrow x_k$: el control cambia el estado
- $x_{k-1} \rightarrow x_k$: el estado evoluciona
- $x_k \rightarrow z_k$: el estado produce la medición

Note:
Dibuja la red: fila de controles arriba, estados al centro, mediciones abajo. En la lección hay una figura.

---

## Suposición de Markov

$$
p(x_k \mid x_{0:k-1}, z_{1:k-1}, u_{1:k}) = p(x_k \mid x_{k-1}, u_k)
$$

$$
p(z_k \mid x_{0:k}, z_{1:k-1}, u_{1:k}) = p(z_k \mid x_k)
$$

> Pasado y futuro son independientes si se conoce el estado actual

Note:
Es una aproximación. Un viento que dura varios pasos la rompe, pero en la práctica funciona muy bien.

---

## Deducción: predicción

$$
\begin{aligned}
\overline{bel}(x_k) &= p(x_k \mid z_{1:k-1}, u_{1:k}) \\
&= \textstyle\int p(x_k, x_{k-1} \mid z_{1:k-1}, u_{1:k})\, dx_{k-1} \\
&= \textstyle\int p(x_k \mid x_{k-1}, z_{1:k-1}, u_{1:k})\, p(x_{k-1} \mid z_{1:k-1}, u_{1:k})\, dx_{k-1} \\
&= \textstyle\int p(x_k \mid x_{k-1}, u_k)\, p(x_{k-1} \mid z_{1:k-1}, u_{1:k-1})\, dx_{k-1} \\
&= \textstyle\int p(x_k \mid u_k, x_{k-1})\, bel(x_{k-1})\, dx_{k-1}
\end{aligned}
$$

Note:
Pasos: definición, probabilidad total, probabilidad condicional, Markov e independencia de u_k con x_{k-1}, definición de creencia.

---

## Deducción: corrección

$$
\begin{aligned}
bel(x_k) &= p(x_k \mid z_{1:k}, u_{1:k}) \\
&= \frac{p(z_k \mid x_k, z_{1:k-1}, u_{1:k})\, p(x_k \mid z_{1:k-1}, u_{1:k})}{p(z_k \mid z_{1:k-1}, u_{1:k})} \\
&= \eta\, p(z_k \mid x_k)\, p(x_k \mid z_{1:k-1}, u_{1:k}) \\
&= \eta\, p(z_k \mid x_k)\, \overline{bel}(x_k)
\end{aligned}
$$

Note:
Pasos: definición, regla de Bayes, el denominador no depende de x_k y pasa a ser η, Markov, definición de predicción.

---

## El normalizador

$$
\eta = \frac{1}{\sum_{x_k} p(z_k \mid x_k)\, \overline{bel}(x_k)}
$$

En el ejemplo, k = 1: $\eta = 1/0.26$

Note:
0.26 es la probabilidad de ver una puerta antes de saber dónde está el dron.
