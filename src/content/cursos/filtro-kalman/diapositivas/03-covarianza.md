---
title: "Lección 3: Covarianza y la gaussiana multivariada"
---

### Filtro de Kalman · Lección 3

# Covarianza

y la gaussiana multivariada

Note:
El dron vuela en un plano: necesitamos describir la incertidumbre de dos coordenadas a la vez.

---

## Densidad conjunta

$$
P(X \in [x, x+\mathrm{d}x],\, Y \in [y, y+\mathrm{d}y]) = p(x, y)\,\mathrm{d}x\,\mathrm{d}y
$$

- Probabilidad = **volumen**
- Marginal: $p(x) = \int p(x, y)\,\mathrm{d}y$

Note:
Independientes si p(x, y) = p(x) p(y).

---

## La covarianza

$$
Cov[X, Y] = E[(X - \mu_x)(Y - \mu_y)] = E[XY] - \mu_x\mu_y
$$

- Positiva: se mueven juntas
- Negativa: en sentidos opuestos
- Cero: sin relación **lineal**

Note:
Correlación ρ = Cov / (σx σy), entre −1 y 1.

---

## Cero no es independencia

| Franja | Covarianza |
|---|---|
| en «V»: $\lvert x\rvert \le y \le \lvert x\rvert + 20$ | 0 |
| $x \le y \le x + 20$ | 225 |
| $-x \le y \le -x + 20$ | −225 |

Note:
En la V, saber x dice mucho de y, pero la relación no es lineal. En una gaussiana, en cambio, covarianza cero sí implica independencia.

---

## Matriz de covarianza

$$
\boldsymbol{\Sigma} = E\!\left[(\mathbf{x} - \boldsymbol{\mu})(\mathbf{x} - \boldsymbol{\mu})^T\right]
= \begin{bmatrix} \sigma_x^2 & \rho\sigma_x\sigma_y \\ \rho\sigma_x\sigma_y & \sigma_y^2 \end{bmatrix}
$$

Varianzas en la diagonal; **simétrica**

Note:
Fuera de la diagonal, las covarianzas.

---

## Gaussiana multivariada

$$
\mathcal{N}(\mathbf{x};\, \boldsymbol{\mu}, \boldsymbol{\Sigma}) =
\frac{1}{\sqrt{\det(2\pi\boldsymbol{\Sigma})}}
\exp\!\left[-\tfrac{1}{2} (\mathbf{x} - \boldsymbol{\mu})^T \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})\right]
$$

Elipses: ejes = autovectores, semiejes = $\sqrt{\lambda_i}$

Note:
La deducción es la lección 5. Ejemplo: Σ = [1 1.5; 1.5 3] tiene autovalores 3.80 y 0.20. Muestra la aplicación interactiva.
