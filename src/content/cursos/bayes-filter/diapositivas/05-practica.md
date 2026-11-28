---
title: "Lección 5: Práctica"
---

### Filtro de Bayes · Lección 5

# Programa el corredor

El filtro en unas 20 líneas de NumPy

Note:
Descarguen corredor.py desde la lección; vamos a construirlo paso a paso.

---

## Predecir

```python
def predecir(bel, u):
    if u == 0:
        return bel.copy()
    return sum(p * np.roll(bel, u + d)
               for d, p in NUCLEO.items())
```

Sumar caminos, dando la vuelta al corredor

Note:
np.roll desplaza de forma circular. Las tres versiones desplazadas, ponderadas por 0.1, 0.8 y 0.1, son la suma de la fórmula.

---

## Corregir

```python
def corregir(bel_barra, z):
    sin_normalizar = prob_medicion(z) * bel_barra
    eta = 1.0 / sin_normalizar.sum()
    return eta * sin_normalizar
```

Multiplicar y normalizar

Note:
prob_medicion("pared") es 1 menos la de puerta: 0.4 en puertas, 0.8 en paredes.

---

## El ciclo

```python
bel = np.full(N, 1.0 / N)
bel_barra, bel = filtro_bayes(bel, 0, "puerta")
bel_barra, bel = filtro_bayes(bel, 5, "puerta")
print(np.argmax(bel), bel.max().round(3))  # 7 0.222
```

Note:
Pide que lo ejecuten y comparen con la tabla de la lección 4.

---

## Errores frecuentes

- No normalizar: la suma deja de ser 1
- `np.roll(bel, -u)`: mueve hacia el lado equivocado
- Desplazar rellenando con ceros: la probabilidad se pierde por el final

Note:
El tercero hace que, tras varias predicciones, la suma llegue a 0 y el programa divida entre cero.

---

## Ejercicios

1. Segunda medición «pared»
2. `P_ACIERTO = 0.9`
3. ¿Por qué predecir nunca concentra?

Note:
Respuestas: 1) celdas 0 y 12 con 0.110; 2) la celda 7 con 0.337; 3) predecir es un promedio.
