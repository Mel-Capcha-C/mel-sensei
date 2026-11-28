---
title: "Lección 3: Predicción"
---

### Filtro de Bayes · Lección 3

# Predicción

El modelo de movimiento

Note:
El dron recibe la orden de avanzar 5 celdas. ¿Qué le pasa a su creencia?

---

## Los motores no son perfectos

| Avanza | Probabilidad |
|---|---|
| 4 celdas | 0.1 |
| **5 celdas** | **0.8** |
| 6 celdas | 0.1 |

Núcleo de movimiento: $[0.1,\ 0.8,\ 0.1]$

Note:
80 % de las veces llega donde se le pidió; 10 % se queda corto, 10 % se pasa.

---

## Sumar todos los caminos

$$
\overline{bel}(x_t) = \sum_{x_{t-1}} p(x_t \mid u_t, x_{t-1}) \, bel(x_{t-1})
$$

1. **Desplazar** 5 celdas
2. **Difuminar** con el núcleo

Note:
La sumatoria es probabilidad total: de cuántas formas puedo llegar a cada celda.

---

## El borde del corredor

- Hipótesis en las celdas 15–19 → saldrían del corredor
- Sabemos que el dron sigue dentro → se **descartan**
- Queda el 72.7 % → se **renormaliza**

Note:
Es una decisión de modelado. Con un corredor circular no se perdería nada.

---

## Antes y después

| Celda | Antes | Después |
|---|---|---|
| 7 | 0.115 | 0.138 |
| 12 | 0.038 | 0.138 |
| 15 | 0.115 | 0.053 |

Picos *más bajos y más anchos*

Note:
Los picos de 2 y 7 se mudan a 7 y 12. El de la 15 se pierde por el borde.

---

## Para recordar

> Predecir siempre **añade duda**.
> Solo el sensor puede **quitarla**.

Note:
Como caminar con los ojos cerrados. Puente a la lección 4: juntamos los dos pasos en un ciclo.
