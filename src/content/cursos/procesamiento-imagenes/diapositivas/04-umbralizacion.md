---
title: "Lección 4: Umbralización"
---

### Contar peces sin IA · Lección 4

# Umbralización

Pez o fondo: una comparación por píxel

Note:
Hasta ahora preparamos la imagen. Hoy tomamos la primera decisión: qué píxeles son pez. Es una sola comparación, pero elegir el número es lo difícil.

---

## Del gris al binario

$$
b(x, y) = \begin{cases} 1 & g(x, y) < T \ \text{(pez)} \\ 0 & \text{si no} \end{cases}
$$

- Contador: **T = 146**, inverso y global
- `cv2.threshold(g, 145, 1, cv2.THRESH_BINARY_INV)`

Note:
THRESH_BINARY_INV pone 0 donde g > thresh. Con 145, es pez g ≤ 145, que es lo mismo que g < 146. Pregunta: ¿qué da un píxel de 146? Respuesta: 0, fondo.

---

## El histograma manda

- Fondo: media **198.7**, desviación **2.81**
- 146 está a **19 desviaciones** del fondo
- Peces: de 32 a más de 180
- Valle: solo 11 579 píxeles entre 140 y 189

Note:
Aquí se usa la aplicación interactiva de la lección: mover el umbral y ver los peces en rojo y el número de manchas. Probar 100, 146 y 190.

---

## Probar umbrales

| T | Bajo T | Manchas |
|---|---|---|
| 100 | 9 378 | 27 |
| **146** | **16 585** | **10** |
| 190 | 27 653 | 118 |

- Bajo: los peces se rompen · Alto: entra el fondo
- Entre 140 y 160: **estable**

Note:
Con 90 el pez más claro desaparece; con 100 los peces se parten en trozos; con 190 el ruido del fondo pasa. El 146 se ajustó con las cajas dibujadas a mano en 16 videos.

---

## El método de Otsu

$$
\sigma_B^2(T) = \omega_0\, \omega_1\, (\mu_0 - \mu_1)^2
$$

- Elige el $T$ que mejor separa dos clases
- Cuadro 300: **Otsu = 145** → la misma regla
- Cuadro 100 (vacío): Otsu = 199 → **139 199** píxeles «pez»

Note:
Otsu siempre parte en dos, aunque haya una sola clase. En un canal vacío marca la mitad oscura del ruido: 2879 manchas. Por eso el contador usa un umbral fijo, que funciona gracias al campo plano.

---

## La exposición debe quedar fija

| Luz | Fondo | Manchas |
|---|---|---|
| 100 % | 200 | 10 |
| 80 % | 160 | 65 |
| 70 % | 139 | todo el canal |

Note:
La ganancia se calculó con el fondo anterior. Si entra menos luz, el fondo corregido baja y se acerca al umbral. Por eso el README pide fijar exposición, ganancia y balance antes de contar, y volver a estimar el fondo si cambian.

---

## Para recordar

- Umbral inverso global: pez si $g < 146$
- Elegirlo donde el resultado es **estable** (140–160)
- Otsu acierta con peces y **falla sin peces**
- Umbral fijo = campo plano + **exposición fija**

Note:
Siguiente lección: la morfología. Las manchas pequeñas que quedan se borran con una apertura.
