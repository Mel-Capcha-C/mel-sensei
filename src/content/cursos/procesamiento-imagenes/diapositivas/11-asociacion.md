---
title: "Lección 11: Asociación"
---

### Contar peces sin IA · Lección 11

# Asociación

Qué detección es qué pez

Note:
Cada pista predice dónde estará su pez. Cada detección nueva puede ser el pez de una pista o uno que acaba de entrar. Hoy: cómo puntuar cada pareja y cómo elegir el mejor conjunto de parejas.

---

## Dos hipótesis

$$
s = \log \frac{P(\text{det.} \mid \text{mismo pez})}{P(\text{det.} \mid \text{otro pez})}
$$

$$
s = s_{\text{vis}} + \ell_x + \ell_y + \ell_{\text{talla}} - \ell_{\text{entrada}}
$$

- $s > 0$: mejor «mismo pez»

Note:
Visibilidad: ¿sigue el pez dentro del canal? Posición: ¿cae donde se predijo? Talla: ¿tiene la caja el tamaño de la anterior? Entrada: ¿podría aparecer ahí un pez nuevo? Con logaritmos, los factores se suman.

---

## Un puntaje desglosado

| Pista 149 | det. 2 | det. 3 |
|---|---|---|
| posición $x$, $y$ | −6.75, −3.54 | −4.39, −3.42 |
| talla | 2.03 | −3.18 |
| visibilidad − entrada | 3.67 + 17.52 | 3.67 + 17.51 |
| **puntaje** | **12.93** | **10.19** |

Note:
A la salida del canal, un pez nuevo es casi imposible: el término de entrada suma 17.5. La posición prefiere la detección 3; la talla, la 2. Un puntaje de 12.93 es una razón de unas 412 000 veces.

---

## Colas pesadas y puerta

- Mezcla: 95 % normal $\sigma$ + 5 % normal $3\sigma$
- Desvío de 6σ: normal −18.92, con colas **−7.01**
- Puerta: más de $5\sigma$ en $x$ o $6\sigma$ en $y$ → imposible

Note:
Una caja mal medida no debe romper una pista. A cambio, la puerta descarta lo que de verdad es imposible, y además ahorra cálculo.

---

## Voraz contra óptima

| | det. 2 | det. 3 | det. 4 |
|---|---|---|---|
| 149 | 12.93 | 10.19 | — |
| 150 | 10.38 | 2.93 | 12.19 |
| 152 | 0.07 | — | 7.98 |

- Voraz: 149 → 2, 150 → 4: **25.12**, la 152 sin pareja
- Óptima: 149 → 3, 150 → 2, 152 → 4: **28.55**

Note:
Cuadro 355 de m4: tres peces se amontonan a la salida. Ninguna pareja de la óptima es la mejor de su fila, pero el conjunto sí es el mejor. Aquí se reproduce la animación Asociacion.

---

## El algoritmo húngaro

1. Coste $C = -\max(s, 0)$; restar el mínimo de cada **fila**
2. Restar el mínimo de cada **columna**
3. Tapar los ceros con el menor número de líneas
4. Si hay menos de $n$: restar el menor libre (1.81), sumarlo en los cruces
5. Con $n$ líneas: asignación de ceros = **óptima**

Note:
Restar una constante a una fila o columna entera no cambia qué asignación es la óptima, porque toda asignación usa un elemento de cada fila y de cada columna. El contador usa scipy.optimize.linear_sum_assignment y luego descarta las parejas con puntaje negativo.

---

## Después de emparejar

- Pista con pareja: avanza y guarda su residuo
- Sin pareja: se la espera **1 cuadro** si $p_v > 0.3$
- Detección sin pareja: **pista nueva**
- m4: 205 pistas, **198** con 2 vistas o más

Note:
En los 26 videos hay 7468 cuadros con alguna pareja posible. En 305, un 4 %, la elección voraz sería distinta, con 112 enlaces menos.

---

## Para recordar

- Puntaje = log de una **razón de verosimilitudes**
- Colas pesadas + puerta
- Óptimo de la **suma**, no de cada pareja: algoritmo húngaro
- Puntaje ≤ 0: no es el mismo pez

Note:
Siguiente lección: contar. Pistas nuevas, perdidas y terminadas; por qué se exigen dos vistas; cómo se recuperan los peces ocultos; y qué tan bien cuenta el contador.
