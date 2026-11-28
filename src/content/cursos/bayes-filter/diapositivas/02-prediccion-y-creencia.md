---
title: "Lección 2: Predicción y creencia"
---

### Filtro de Bayes · Lección 2

# Predicción y creencia

Dos distribuciones en cada instante

Note:
Hoy definimos con precisión las dos distribuciones del filtro y las calculamos a mano desde 0.05.

---

## Las definiciones

$$
\overline{bel}(x_k) = p(x_k \mid z_{1:k-1},\, u_{1:k})
$$

$$
bel(x_k) = p(x_k \mid z_{1:k},\, u_{1:k})
$$

La única diferencia: $bel$ ya usa la medición $z_k$

Note:
Predicción: después de mover, antes de medir. Creencia: después de medir. Las dos suman 1.

---

## Probabilidad de transición

| $u_k$ | Avance real | $p(x_k \mid u_k, x_{k-1})$ |
|---|---|---|
| quieto | 0 | 1 |
| +5 | 4 | 0.1 |
| +5 | 5 | 0.8 |
| +5 | 6 | 0.1 |

Note:
Ejemplo: desde la celda 2 con +5, llega a la 7 con 0.8 y a la 8 con 0.1. El corredor es circular: desde la 16 llega a la 1.

---

## Probabilidad de medición

| $x_k$ | $p(\text{puerta} \mid x_k)$ | $p(\text{pared} \mid x_k)$ |
|---|---|---|
| puerta | 0.6 | 0.4 |
| pared | 0.2 | 0.8 |

Note:
Cada fila suma 1. La cámara reconoce mejor las paredes que las puertas.

---

## Las dos fórmulas

$$
\overline{bel}(x_k) = \sum_{x_{k-1}} p(x_k \mid u_k, x_{k-1})\, bel(x_{k-1})
$$

$$
bel(x_k) = \eta\, p(z_k \mid x_k)\, \overline{bel}(x_k)
$$

Note:
Predicción: sumar todos los caminos que llegan a cada celda. Corrección: multiplicar y normalizar. La deducción está en la lección 3, opcional.

---

## k = 1: quieto, ve «puerta»

- Predicción: $\overline{bel}(x_1) = bel(x_0) = 0.05$
- Puerta: $0.6 \times 0.05 = 0.030$ · Pared: $0.2 \times 0.05 = 0.010$
- Suma: $3(0.030) + 17(0.010) = 0.26$, $\eta \approx 3.85$
- $bel(x_1)$: **0.115** en puertas, **0.038** en paredes

Note:
Las puertas quedan 3 veces más probables que las paredes: 0.6 entre 0.2.

---

## k = 2: avanza 5, ve «puerta»

$$
\overline{bel}(x_2 = 7) = 0.1(0.038) + 0.8(0.115) + 0.1(0.038) = 0.100
$$

| Celda | $\overline{bel}(x_2)$ | $\times p(z_2 \mid x_2)$ | $bel(x_2)$ |
|---|---|---|---|
| 7 | 0.100 | 0.6 | **0.222** |
| 0 y 12 | 0.100 | 0.2 | 0.074 |

Note:
Tres picos en la predicción: 0, 7 y 12. La medición «puerta» favorece solo la 7. Suma antes de normalizar: 0.271.

---

## Para recordar

1. $\overline{bel}$: **antes** de medir; $bel$: **después**
2. Predecir = **sumar caminos**
3. Corregir = **multiplicar** y **normalizar**

Note:
Cierre: la lección 3 (opcional) deduce estas fórmulas; la 4 las pone en un bucle con una aplicación interactiva.
