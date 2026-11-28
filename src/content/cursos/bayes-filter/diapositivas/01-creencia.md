---
title: "Lección 1: La creencia"
---

### Filtro de Bayes · Lección 1

# La creencia

Una probabilidad para cada posición

Note:
Hoy respondemos una pregunta: ¿cómo sabe un dron dónde está cuando todos sus sensores se equivocan un poco?

---

## Un dron sin GPS

- Interiores, túneles, bajo puentes: **sin GPS**
- La IMU acumula error cada segundo
- La cámara ve puntos de referencia… y a veces los confunde

> Todo sensor miente un poco. El filtro decide cuánto creerle a cada uno.

Note:
Pregunta al grupo: ¿dónde han visto un dron perder el GPS? Lee una o dos respuestas.

---

## Nuestro corredor

- **20 celdas**, numeradas de 0 a 19
- **Puertas** en las celdas 2, 7 y 15
- El dron empieza en la celda 2, pero *no lo sabe*

Note:
Este mismo ejemplo se usa en todo el curso, con los mismos números.

---

## Creencia, no certeza

$$
bel(x_t) = p(x_t \mid z_{1:t},\, u_{1:t})
$$

- Una barra por cada celda
- Más alta la barra → más convencido el dron

Note:
El cambio de mentalidad: el dron no guarda «estoy en la 7», guarda cuánto cree estar en cada celda.

---

## Al inicio: no sé nada

$$
bel(x_0) = \frac{1}{20} = 0.05
\qquad
\sum_x bel(x) = 1
$$

Note:
Aquí se reproduce la animación BeliefIntro. Señala que las barras suman 1: lo vamos a romper y arreglar en la próxima lección.

---

## Para recordar

1. La posición es una **distribución**, no un número
2. Sin información: **uniforme**
3. Una creencia válida siempre **suma 1**

Note:
Cierre: en la próxima lección el sensor ve una puerta y la creencia cambia de forma.
