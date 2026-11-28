---
title: "Lección 2: La distribución normal"
---

### Filtro de Kalman · Lección 2

# La distribución normal

Dos parámetros para toda la campana

Note:
La gaussiana queda descrita completamente por su media y su varianza. Por eso Kalman puede guardar la creencia con tan pocos números.

---

## La fórmula

$$
\mathcal{N}(x;\, \mu, \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\!\left[-\frac{(x - \mu)^2}{2\sigma^2}\right]
$$

- $\mu$: el centro
- $\sigma$: el ancho

Note:
Ejemplo: altitud por GPS con μ = 100 m y σ = 15 m.

---

## La probabilidad es un área

$$
P(a < X < b) = \int_a^b \mathcal{N}(x;\, \mu, \sigma^2)\, \mathrm{d}x
$$

$$
\operatorname{erf}(z) = \frac{2}{\sqrt{\pi}} \int_0^z e^{-t^2}\, \mathrm{d}t
$$

Note:
La integral no tiene una forma elemental; se expresa con la función de error.

---

## Entre μ y μ + σ

$$
t = \frac{x - \mu}{\sqrt{2}\,\sigma}
\quad\Longrightarrow\quad
P(\mu < X < \mu + \sigma) = \tfrac{1}{2}\operatorname{erf}(1/\sqrt{2}) \approx 0.341
$$

Igual para **cualquier** μ y σ

Note:
El cambio de variable lleva cualquier gaussiana a la misma integral. El mismo cambio demuestra que el área total es 1.

---

## La regla 68-95-99.7

| Intervalo | Probabilidad |
|---|---|
| $\mu \pm \sigma$ | 0.683 |
| $\mu \pm 2\sigma$ | 0.954 |
| $\mu \pm 3\sigma$ | 0.997 |

Note:
Abre la aplicación interactiva y cambia σ: el área de μ ± σ no cambia.

---

## Media y varianza

$$
E[X] = \mu \qquad Var[X] = \sigma^2
$$

- Media: la parte impar de la integral se cancela
- Varianza: integración por partes y $\int e^{-t^2}\,\mathrm{d}t = \sqrt{\pi}$

Note:
Las dos demostraciones están completas en la lección, en las secciones desplegables.
