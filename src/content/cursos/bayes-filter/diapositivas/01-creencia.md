---
title: "Lección 1: ¿Dónde está el dron?"
---

### Filtro de Bayes · Lección 1

# ¿Dónde está el dron?

Una probabilidad para cada posición

Note:
Hoy respondemos una pregunta: ¿cómo sabe un dron dónde está cuando todos sus sensores se equivocan un poco?

---

## Un dron sin GPS

- Interiores, túneles, bajo puentes: **sin GPS**
- La IMU acumula error cada segundo
- La cámara ve puntos de referencia… y a veces los confunde

> Todo sensor se equivoca un poco. El filtro decide cuánto creerle a cada uno.

Note:
Pregunta al grupo: ¿dónde han visto un dron perder el GPS? Lee una o dos respuestas.

---

## Nuestro corredor

- **20 celdas**, de 0 a 19, en **círculo**: después de la 19 viene la 0
- **Puertas** en las celdas 2, 7 y 15
- El dron empieza en la celda 2, pero *no lo sabe*

Note:
Este mismo ejemplo se usa en todo el curso, con los mismos números. El corredor es circular, como un pasillo alrededor de un patio.

---

## Estado, medición y control

| Símbolo | Nombre | En el dron |
|---|---|---|
| $x_k$ | estado | celda en $t_k$ |
| $z_k$ | medición | «puerta» o «pared» |
| $u_k$ | control | «quieto» o «avanzar 5» |

Medir **aumenta** lo que sabemos; moverse lo **reduce**.

Note:
El tiempo avanza en instantes t_k, con k = 0 el inicio. Estas tres letras aparecen en todas las fórmulas del curso.

---

## Creencia, no certeza

$bel(x_k)$: una probabilidad para **cada** celda

- Una barra por celda
- Más alta la barra → más convencido el dron

Note:
El cambio de mentalidad: el dron no guarda «estoy en la 7», guarda cuánto cree estar en cada celda. La definición exacta llega en la lección 2.

---

## Al inicio: no sé nada

$$
bel(x_0) = \frac{1}{20} = 0.05
\qquad
\sum_{x_0} bel(x_0) = 1
$$

Note:
Aquí se reproduce la animación BeliefIntro. Señala que las barras suman 1 y que eso debe seguir siendo cierto después de cada paso.

---

## Para recordar

1. La posición es una **distribución**, no un número
2. Sin información: **uniforme**, 0.05 en cada celda
3. Una creencia válida siempre **suma 1**

Note:
Cierre: en la próxima lección definimos la predicción y la creencia, y hacemos dos iteraciones a mano.
