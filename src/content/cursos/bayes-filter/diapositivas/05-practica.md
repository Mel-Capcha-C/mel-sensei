---
title: "Lección 5: Práctica"
---

### Filtro de Bayes · Lección 5

# Programa el corredor

El filtro en unas 15 líneas de NumPy

Note:
Descarguen corredor.py desde la lección; vamos a construirlo paso a paso.

---

## Actualizar

```python
def actualizar(bel, z):
    return normalizar(verosimilitud(z) * bel)
```

Multiplicar y normalizar

Note:
verosimilitud("pared") es 1 menos la de puerta: 0.4 en puertas, 0.8 en paredes.

---

## Predecir

```python
def predecir(bel, u):
    desplazada = np.zeros(N)
    desplazada[u:] = bel[:N - u]
    difuminada = np.convolve(desplazada, NUCLEO, mode="same")
    return normalizar(difuminada)
```

Desplazar, difuminar, renormalizar

Note:
mode="same" mantiene 20 celdas. Renormalizar descarta lo que salió del corredor.

---

## El ciclo

```python
bel = np.full(N, 1.0 / N)
bel = actualizar(bel, "puerta")
bel = predecir(bel, 5)
bel = actualizar(bel, "puerta")
```

### Resultado esperado: celda 7, bel ≈ 0.299

Note:
Que cada estudiante confirme el 0.299 antes de seguir.

---

## Ejercicios

1. Segunda lectura «pared» → ¿quién gana?
2. `P_ACIERTO = 0.9` → ¿qué tan rápido converge?
3. ¿Por qué predecir nunca afila la creencia?

Note:
Respuestas: celda 12 con 0.152; celda 7 con 0.442; porque la convolución solo promedia.

---

## Cierre del curso

> Predecir: **desplazar y difuminar**
> Actualizar: **multiplicar y normalizar**

Gracias. ¿Preguntas?

Note:
Recordar el archivo de ejercicios en Materiales.
