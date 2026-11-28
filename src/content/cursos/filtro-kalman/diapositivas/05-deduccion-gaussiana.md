---
title: "Lección 5: Deducción de la gaussiana multivariada"
---

### Filtro de Kalman · Lección 5

# Deducción de la gaussiana multivariada

Note:
Partimos de lo más simple y transformamos.

---

## 1. Gaussianas estándar

$$
p(\mathbf{z}) = \prod_{i=1}^{n} \frac{1}{\sqrt{2\pi}} e^{-z_i^2/2}
= \frac{1}{(2\pi)^{n/2}} \exp\!\left(-\tfrac{1}{2}\mathbf{z}^T\mathbf{z}\right)
$$

Media $\mathbf{0}$, covarianza $\mathbf{I}$

Note:
n variables independientes N(0, 1): la densidad conjunta es el producto.

---

## 2. Transformar

$$
\mathbf{x} = \boldsymbol{\mu} + \mathbf{L}\mathbf{z}
\quad\Longrightarrow\quad
E[\mathbf{x}] = \boldsymbol{\mu},\quad Cov[\mathbf{x}] = \mathbf{L}\mathbf{L}^T = \boldsymbol{\Sigma}
$$

Note:
L puede ser la descomposición de Cholesky de Σ. Geométricamente, L estira y gira la nube redonda.

---

## 3. Cambio de variable

$$
p(\mathbf{x}) = \frac{p(\mathbf{z})}{\lvert\det\mathbf{L}\rvert},
\qquad
\mathbf{z} = \mathbf{L}^{-1}(\mathbf{x} - \boldsymbol{\mu})
$$

Note:
El jacobiano de la transformación es L.

---

## 4. El exponente

$$
\mathbf{z}^T\mathbf{z} = (\mathbf{x} - \boldsymbol{\mu})^T (\mathbf{L}^{-1})^T\mathbf{L}^{-1} (\mathbf{x} - \boldsymbol{\mu})
= (\mathbf{x} - \boldsymbol{\mu})^T \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})
$$

Note:
Porque (L^-1)^T L^-1 = (L L^T)^-1 = Σ^-1. Es la distancia de Mahalanobis al cuadrado.

---

## 5. La constante

$$
\lvert\det\mathbf{L}\rvert = \sqrt{\det\boldsymbol{\Sigma}}
\quad\Longrightarrow\quad
(2\pi)^{n/2}\lvert\det\mathbf{L}\rvert = \sqrt{\det(2\pi\boldsymbol{\Sigma})}
$$

Note:
det Σ = det(L L^T) = (det L)^2, y det(2πΣ) = (2π)^n det Σ.

---

## Resultado

$$
\mathcal{N}(\mathbf{x};\, \boldsymbol{\mu}, \boldsymbol{\Sigma}) =
\frac{1}{\sqrt{\det(2\pi\boldsymbol{\Sigma})}}
\exp\!\left[-\tfrac{1}{2} (\mathbf{x} - \boldsymbol{\mu})^T \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})\right]
$$

Con $n = 1$ se recupera la normal de la lección 2

Note:
Ejemplo numérico de la lección: en x = [1, 2] con Σ = [1 1.5; 1.5 3], las dos formas dan 0.0944.
