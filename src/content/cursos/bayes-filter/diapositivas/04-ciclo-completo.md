---
title: "Lección 4: El ciclo completo"
---

### Filtro de Bayes · Lección 4

# El ciclo completo

Predecir, corregir, repetir

Note:
Juntamos las dos piezas de la lección 2 en un bucle.

---

## El algoritmo

```text
Filtro_Bayes_recursivo(bel(x_{k-1}), u_k, z_k):
  para cada x_k:
    bel̄(x_k) = Σ p(x_k | u_k, x_{k-1}) bel(x_{k-1})
    bel(x_k)  = η p(z_k | x_k) bel̄(x_k)
  devolver bel(x_k)
```

Note:
La salida de una iteración es la entrada de la siguiente. Gracias a Markov, basta la creencia anterior.

---

## Predicción vs. corrección

| | Predicción | Corrección |
|---|---|---|
| Datos | control $u_k$ | medición $z_k$ |
| Información | relativa | absoluta |
| Operación | suma de caminos | producto y normalización |
| Incertidumbre | aumenta | disminuye |

Note:
Predicción como unión de orígenes: reparte. Corrección como intersección: concentra.

---

## Sigamos la creencia

| Paso | 0 | 2 | 7 | 12 | 15 |
|---|---|---|---|---|---|
| $bel(x_0)$ | 0.050 | 0.050 | 0.050 | 0.050 | 0.050 |
| $bel(x_1)$ | 0.038 | 0.115 | 0.115 | 0.038 | 0.115 |
| $\overline{bel}(x_2)$ | 0.100 | 0.038 | 0.100 | 0.100 | 0.038 |
| $bel(x_2)$ | 0.074 | 0.085 | **0.222** | 0.074 | 0.085 |

Note:
Aquí se reproduce la animación PredictUpdateCycle.

---

## Hipótesis fantasma

- Celda 7: venir de la puerta 2 → **puerta** (la verdad)
- Celda 12: venir de la puerta 7 → pared
- Celda 0: venir de la puerta 15 → pared

La medición decide

Note:
El filtro no adivina: mantiene todas las hipótesis hasta que los datos las separan.

---

## Pruébalo

1. «puerta» → predecir → «puerta»: celda 7, **0.222**
2. «puerta» → predecir → «pared»: ¿quién gana?
3. Sensor con 0.9: ¿qué cambia?
4. Predecir muchas veces sin medir

Note:
Abre la aplicación interactiva de la lección y comparte pantalla. Respuestas: 2) celdas 0 y 12 empatan en 0.110; 3) la celda 7 llega a 0.337; 4) la creencia se vuelve casi uniforme.
