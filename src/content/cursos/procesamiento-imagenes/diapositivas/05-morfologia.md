---
title: "Lección 5: Morfología"
---

### Contar peces sin IA · Lección 5

# Morfología

Erosión, dilatación y apertura

Note:
Tras el umbral quedan manchas que no son peces. Hoy las borramos mirando su forma, no su gris.

---

## Las manchas que quedan

- Cuadro 300 tras el umbral: **10 manchas**
- 4 manchas de pez (5 peces) y **6 manchas de 1 a 10 píxeles**
- Contador: apertura con la cruz de 3 × 3

$$
B = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 1 & 1 \\ 0 & 1 & 0 \end{bmatrix}
$$

Note:
La «elipse» de 3 × 3 de OpenCV es una cruz: el píxel y sus 4 vecinos de lado. Es el vecindario de la conectividad 4.

---

## Erosión y dilatación

$$
\begin{aligned}
(b \ominus B)(x, y) &= \min_{(i, j) \in B} b(x + i, y + j) \\
(b \oplus B)(x, y) &= \max_{(i, j) \in B} b(x + i, y + j)
\end{aligned}
$$

- Erosión: queda 1 si la cruz **cabe** entera
- Dilatación: 1 si la cruz **toca** algún 1

Note:
En la matriz de juguete, la erosión deja 8 de 29 píxeles y la dilatación lleva a 56. Al erosionar, OpenCV cuenta lo de fuera de la imagen como 1; al dilatar, como 0.

---

## Apertura y cierre

- **Apertura** = erosión + dilatación: borra lo que la cruz no puede cubrir
- **Cierre** = dilatación + erosión: rellena huecos pequeños
- Juguete: 29 → apertura **24**, cierre 31

Note:
Aquí se usa la aplicación interactiva de la lección: probar las cuatro operaciones y cambiar celdas. La apertura quita el punto suelto, la cola fina y 2 píxeles del pez junto al hueco. Con el cuadrado de 3 × 3 quedarían solo 9: la cruz es más suave.

---

## En el cuadro 300

| | Píxeles | Manchas |
|---|---|---|
| Umbral | 16 585 | 10 |
| Erosión | 15 356 | 5 |
| **Apertura** | **16 529** | **4** |
| Cierre | 16 605 | 10 |

Note:
La apertura deja exactamente las 4 manchas de pez y ninguna pierde más de 11 píxeles. La erosión sola encoge los peces entre el 5 y el 10 por ciento. El cierre no borra nada.

---

## ¿Por qué no un cierre?

- Un cierre puede **pegar** dos peces vecinos
- Dos peces separados por una columna → **una** mancha
- Los huecos se rellenan aparte (lección 7)

Note:
Pregunta al grupo: ¿qué pasa con dos peces separados por un píxel si cerramos? La dilatación llena la separación y la erosión ya no la vacía.

---

## Para recordar

- Elemento estructurante: la **cruz** de 3 × 3
- Erosión = mínimo · dilatación = máximo
- **Apertura** borra puntos y colas finas, casi no toca los peces
- Cuadro 300: 10 manchas → **4 manchas de pez**

Note:
Siguiente lección: componentes conexos. Vamos a etiquetar cada mancha, medir su área y descartar las que no se mueven.
