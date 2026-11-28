---
title: "Lección 1: Esperanza, media y varianza"
---

### Filtro de Kalman · Lección 1

# Esperanza, media y varianza

Resumir una distribución con pocos números

Note:
En el curso de Bayes la creencia era un histograma. Kalman la resume con media y covarianza; hoy definimos esos números.

---

## La esperanza

$$
E[g(X)] = \int_{-\infty}^{\infty} g(x)\, p(x)\, \mathrm{d}x
$$

Un **promedio ponderado** por la probabilidad

Note:
En el caso discreto, la integral es una suma. p(x) hace de peso: los valores más probables cuentan más.

---

## Ejemplo: ventas

| Unidades | Ganancia | Probabilidad |
|---|---|---|
| 0 | 0 £ | 0.10 |
| 1 | 50 £ | 0.40 |
| 2 | 120 £ | 0.30 |
| 3 | 180 £ | 0.20 |

$E[\text{ganancia}] = 92$ £

Note:
0 por 0.10, más 50 por 0.40, más 120 por 0.30, más 180 por 0.20: 92. Ningún día se gana exactamente 92.

---

## Linealidad

$$
E[aX + b] = a\,E[X] + b
$$

Note:
La integral se separa en dos y la de p(x) vale 1. Esta propiedad es la base del filtro de Kalman.

---

## Momentos

| | Ordinario $\mu_k = E[X^k]$ | Central $\nu_k = E[(X-\mu)^k]$ |
|---|---|---|
| $k = 1$ | media $\mu$ | 0 |
| $k = 2$ | $E[X^2]$ | varianza |

$$
\nu_2 = \mu_2 - \mu^2 \qquad \sigma = \sqrt{\nu_2}
$$

Note:
Los momentos ordinarios se miden desde el origen y los centrales desde la media. La desviación típica tiene las unidades de X.

---

## Error de altura del dron

| $e$ | −1 m | 0 m | +1 m | +2 m |
|---|---|---|---|---|
| $p$ | 0.2 | 0.5 | 0.2 | 0.1 |

$\mu = 0.20$ m · $E[e^2] = 0.80$ m² · $Var = 0.76$ m²

Note:
El error medio no es cero: el sensor está sesgado. La varianza sale con la fórmula ν₂ = μ₂ − μ².
