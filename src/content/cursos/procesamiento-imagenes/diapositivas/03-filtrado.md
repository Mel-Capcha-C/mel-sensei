---
title: "Lección 3: Filtrado: el suavizado gaussiano"
---

### Contar peces sin IA · Lección 3

# El suavizado gaussiano

Promediar cada píxel con sus vecinos antes del umbral

Note:
El umbral decide píxel por píxel. Hoy vemos cómo hacer que esa decisión dependa de la vecindad, con la operación más usada del procesamiento de imágenes: filtrar con un núcleo.

---

## El problema: manchas sueltas

- El umbral decide **píxel por píxel**
- Cuadro 300 con campo plano: **27 manchas** bajo 146
- **21** tienen menos de 10 píxeles: no son peces
- En el contador: `cv2.GaussianBlur(img, (3, 3), 0)`

Note:
Esas manchas salen del ruido y de los bordes finos de las colas. Pregunta al grupo: ¿qué harían para que un píxel aislado no cuente? Respuesta esperada: mirar a sus vecinos.

---

## Filtrar con un núcleo

$$
s(x, y) = \sum_{i=-1}^{1} \sum_{j=-1}^{1} h(i, j)\, g(x + i,\, y + j)
$$

- Centrar el núcleo, multiplicar, sumar, **deslizar**
- Convolución = núcleo girado 180°: con núcleo **simétrico**, igual

Note:
Lo que está escrito es una correlación; cv2.filter2D calcula eso. La convolución gira el núcleo, pero el gaussiano es simétrico y da lo mismo.

---

## El núcleo de OpenCV

$$
h = \frac{1}{16}\begin{bmatrix} 1 & 2 & 1 \\ 2 & 4 & 2 \\ 1 & 2 & 1 \end{bmatrix}
$$

- Tamaño 3 y $\sigma = 0$: núcleo **binomial** $[1, 2, 1]/4$
- Los pesos suman 1: el fondo de 200 sigue en 200
- $\sigma = 0.707$ px: solo los vecinos inmediatos

Note:
Con tamaño hasta 7 y sigma cero, OpenCV usa núcleos fijos en lugar de muestrear la campana. Con sigma 0.8 muestreado saldría 0.239, 0.522, 0.239: parecido, no igual.

---

## Un píxel a mano

$$
\begin{bmatrix} 191 & 191 & 191 \\ 159 & 159 & 159 \\ 108 & 107 & 116 \end{bmatrix}
\to \frac{2474}{16} = 154.625 \to 155
$$

- Separable: filas $191,\ 159,\ 109.5$ → columna $154.625$
- 6 multiplicaciones en vez de 9

Note:
Es el borde superior del pez de la lección 1. Fila de arriba 764, del medio 1272, de abajo 438. OpenCV redondea las mitades hacia arriba. Con núcleos de n × n, la separación cuesta 2n en vez de n².

---

## El borde: reflejar

$$
\dots,\ 3,\ 5 \;\big|\; 7,\ 5,\ 3,\ 1 \;\big|\; 3,\ 5,\ \dots
$$

- `BORDER_REFLECT_101`: refleja **sin repetir** el borde
- Esquina $(0, 0)$ de la ROI: $3052/16 = 190.75 \to 191$

Note:
Fuera de la imagen no hay píxeles: OpenCV los inventa por reflexión. El píxel del borde se promedia con su vecino real, que cuenta dos veces.

---

## Qué gana el contador

| Cuadro 300 | Bajo 146 | Manchas | &lt; 10 px |
|---|---|---|---|
| Campo plano | 16 751 | 27 | 21 |
| Suavizado | 16 585 | **10** | **5** |

- Peces: áreas casi iguales (−1 %)
- Ruido del fondo: 2.88 → 2.81 (casi nada)

Note:
El suavizado quita lo fino: puntos sueltos, huecos de un píxel. No quita las variaciones grandes del fondo, que son bloques de la compresión. Con ruido independiente bajaría a un tercio. Las 5 manchas que quedan las quita la apertura de la lección 5.

---

## Para recordar

- Filtrar = **promedio ponderado** de la vecindad, deslizando el núcleo
- Núcleo $[1, 2, 1]/4 \otimes [1, 2, 1]/4$: suma 1, simétrico, **separable**
- Bordes: reflexión sin repetir (REFLECT_101)
- Quita manchas sueltas antes del umbral

Note:
Siguiente lección: el umbral. Veremos por qué 146 y qué pasaría con el método de Otsu.
