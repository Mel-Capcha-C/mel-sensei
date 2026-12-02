---
title: "Lección 8: La transformada de distancia"
---

### Contar peces sin IA · Lección 8

# La transformada de distancia

Cada pez, una montaña

Note:
La pareja de la pared del cuadro 300 cruza el canal junta. En el 302 forman una V. Hoy convertimos la mancha en un relieve donde cada pez es una montaña.

---

## La pareja de la pared

- Cuadro 300: pegados a la pared
- Cuadro 301: todavía solapados
- Cuadro 302: en **V**, una mancha de 6858 px
- Solidez 0.562: **sospechosa**

Note:
Los peces de FCDataZJU cruzan el canal en unos 3 cuadros. La lección tiene la tira de los tres cuadros.

---

## Distancia al fondo

$$
D(p) = \min_{q \,\in\, \text{fondo}} \lVert p - q \rVert
$$

- Borde = 1, centro de lo grueso = alto
- Pesa de juguete: cimas **4** y **2.24**, paso **1**

Note:
Dos peces que se tocan por una parte estrecha son dos montañas unidas por un paso bajo. El paso es la altura mínima del mejor camino entre las dos cimas; lo usaremos en la lección 9.

---

## OpenCV aproxima

- `cv2.distanceTransform(k, cv2.DIST_L2, 5)`
- Pasos: $a = 1$, $b = 1.4$, caballo $c = 2.1969$

| | Exacta | 5 × 5 |
|---|---|---|
| (3, 1) | 3.1623 | 3.1969 |
| (2, 2) | 2.8284 | 2.8000 |

Note:
Dos pasadas sumando pasos fijos. En la mancha del cuadro 302 el error es como mucho 0.35 píxeles y en promedio 0.05: no cambia dónde están las montañas.

---

## Tres umbrales

$$
f = \frac{D_{146} + D_{125} + D_{105}}{3}
$$

- 146: silueta completa, el contacto engorda
- 105: solo el **núcleo**, más separado
- Cuadro 302: dos máximos, **18.78** y **13.99**

Note:
Los umbrales estrictos usan la mancha con los huecos rellenados y se abren con la cruz. El promedio combina la estabilidad de 146 con la separación de 105.

---

## El corte de la ROI no es fondo

| Mancha 3, cuadro 300 | Máximo |
|---|---|
| el corte como fondo | 29.86 |
| contador: +12 px replicados | **33.79** |

Note:
Si el corte contara como fondo, el pez terminaría en la pared y su montaña sería más baja. El contador repite la última columna 12 píxeles: el pez sigue más allá. Y fíjense: en el cuadro 300 la pareja es una sola montaña en forma de C; en el 302, dos.

---

## Para recordar

- Distancia al fondo: peces = **montañas**, contacto = **paso**
- OpenCV: máscara 5 × 5, error de centésimas
- Promedio de 146, 125 y 105
- Corte de la ROI: se **extiende**, no es fondo

Note:
Siguiente lección: cuántas montañas son peces. El nivel del agua baja, las cimas nacen y se funden: persistencia.
