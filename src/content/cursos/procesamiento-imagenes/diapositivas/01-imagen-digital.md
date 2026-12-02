---
title: "Lección 1: La imagen digital"
---

### Contar peces sin IA · Lección 1

# La imagen digital

Una matriz de números, su gris, su histograma y su ROI

Note:
Hoy empezamos un contador de peces real. Antes de buscar un solo pez, tenemos que entender qué ve el programa: una matriz de números.

---

## El problema

- Canal con el fondo **iluminado desde abajo**
- Cámara arriba: cada pez es una **sombra oscura**
- Video m4 de FCDataZJU: **200 lubinas**, 499 cuadros de 1280 × 720
- El contador cuenta **198**

> Sin redes neuronales: cada etapa se ve y cada parámetro significa algo.

Note:
Pregunta al grupo: ¿por qué no basta con contar las manchas oscuras de cada cuadro? Respuesta: un pez aparece en tres o cuatro cuadros, y a veces dos peces se tocan. Los dos que faltan en m4 nunca se separan de un grupo.

---

## Una imagen es una matriz

- Gris: **720 filas × 1280 columnas**, valores 0–255 (`uint8`)
- Color: forma `(720, 1280, 3)` → 2 764 800 números
- Origen arriba a la izquierda; $x$ → columna, $y$ ↓ fila
- NumPy: **`f[y, x]`** — la fila primero

Note:
El píxel del pez que usaremos está en x = 940, y = 309, así que en NumPy es gris[309, 940]. En el borde del pez el gris pasa de 216 en el fondo a 180 y luego a 122 en dos filas: el borde está difuminado.

---

## Del color al gris

$$
Y = 0.299\,R + 0.587\,G + 0.114\,B
$$

| Píxel | $(B, G, R)$ | Gris |
|---|---|---|
| fondo $(640, 360)$ | $(224, 227, 225)$ | 226 |
| pez $(940, 309)$ | $(69, 82, 105)$ | 87 |

OpenCV guarda **BGR**, no RGB

Note:
Los pesos suman 1 y favorecen el verde, como el ojo. Pregunta: ¿qué gris da un verde puro? 0.587 × 255 = 150. ¿Y un azul puro? Solo 29. El pez es oscuro porque tapa la luz que viene de abajo.

---

## El histograma

$h(v)$ = cuántos píxeles valen $v$

| | Moda | Más oscuros que 146 |
|---|---|---|
| Cuadro completo | 226 | 115 983 (12.58 %) |
| Solo la ROI | 226 | 41 674 (5.02 %) |

Note:
La moda, 226, es el fondo blanco. Los peces son pocos píxeles: por eso la gráfica de la lección usa escala logarítmica. El 146 es el umbral del contador, pero se aplica después de corregir la iluminación, en la lección 2: sin corregir, las esquinas también bajan de 146.

---

## La ROI: solo el canal

- Márgenes del perfil: izquierda **66**, arriba **36**
- `gris[36:720, 66:1280]` → **1214 × 684** (90.1 %)
- Quita el **64 %** de los píxeles oscuros: la pared
- Automática (fondo vacío): **52, 0, 0, 0**

Note:
La pared llega hasta la columna 43; la detección automática suma 8 de holgura y da 52. Arriba no recorta nada porque la sombra, que vale 88 en el borde, nunca baja del 25 % del fondo bien iluminado, 56.6. El 36 del perfil se eligió a mano.

---

## Coordenadas normalizadas

$$
f_x = \frac{1280}{1214} = 1.0544, \qquad f_y = \frac{720}{684} = 1.0526
$$

- Pez: $(940, 309)$ → ROI $(874, 273)$ → $(921.5,\ 287.4)$
- Canal vertical de la Raspberry Pi: $f_x = 1.899$, $f_y = 0.672$

Note:
El modelo de movimiento de la lección 10 mide en un cuadro de 1280 × 720. En la Raspberry Pi los peces suben por la imagen, se gira 90° y los factores cambian mucho: por eso en un canal nuevo hay que recalibrar el movimiento.

---

## Para recordar

- La imagen es una matriz: **`f[y, x]`**, valores 0–255
- Gris = luminancia, con OpenCV en orden **BGR**
- El histograma dice **cuántos**, no **dónde**
- La ROI quita lo que no es canal; $f_x$, $f_y$ llevan todo a 1280 × 720

Note:
Siguiente lección: el fondo no es parejo, las esquinas son más oscuras que el centro. Lo arreglaremos con la mediana temporal y el campo plano.
