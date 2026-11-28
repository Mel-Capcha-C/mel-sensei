---
title: "Lección 4: El ciclo completo"
---

### Filtro de Bayes · Lección 4

# El ciclo completo

Actualizar → predecir → actualizar

Note:
Juntamos las dos piezas de las lecciones 2 y 3.

---

## Dos ecuaciones en bucle

$$
\overline{bel}(x_t) = \sum_{x_{t-1}} p(x_t \mid u_t, x_{t-1}) \, bel(x_{t-1})
$$

$$
bel(x_t) = \eta \; p(z_t \mid x_t) \; \overline{bel}(x_t)
$$

Note:
Predecir es la lección 3, actualizar es la lección 2. Eso es todo el algoritmo.

---

## Suposición de Markov

- $x_t$ resume todo lo relevante del pasado
- Cada paso solo necesita la creencia anterior
- Misma memoria y cálculo, dure lo que dure el vuelo

Note:
En un dron real este bucle corre cientos de veces por segundo.

---

## Sigamos la creencia

| Paso | 2 | 7 | 12 | 15 |
|---|---|---|---|---|
| Inicio | 0.050 | 0.050 | 0.050 | 0.050 |
| Puerta | 0.115 | 0.115 | 0.038 | 0.115 |
| +5 | 0.000 | 0.138 | 0.138 | 0.053 |
| Puerta | 0.000 | **0.299** | 0.100 | 0.115 |

Note:
Aquí se reproduce la animación PredictUpdateCycle. Pausa en los tres momentos: tres picos, el desplazamiento difuminado y el pico final.

---

## Las hipótesis fantasma

- Celda 7: viene de la puerta 2 → predice *puerta*
- Celda 12: viene de la puerta 7 → predice *pared*
- La cámara ve una puerta → el fantasma **pierde**

Note:
Mantener varias hipótesis vivas es una fortaleza, no una debilidad.

---

## Para recordar

1. Predecir: **desplazar y difuminar**
2. Actualizar: **multiplicar y normalizar**
3. Repetir: la creencia **se afila**

Note:
Invita a probar la demo interactiva de la lección: puerta → mover → pared.
