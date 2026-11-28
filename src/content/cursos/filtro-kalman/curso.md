---
title: "Filtro de Kalman: el dron con creencias gaussianas"
description: "El filtro de Bayes cuando la creencia es una gaussiana: esperanza, covarianza, la gaussiana multivariada y después el filtro de Kalman y su versión extendida, con un dron que vuela en un plano."
level: Intermedio
language: es
tags: [probabilidad, gaussiana, covarianza, filtro de Kalman, EKF, drones, Python]
cover: ./imagenes/portada.png
coverAlt: "Elipses de una gaussiana 2D: la predicción en dorado, la medición z_k y la creencia corregida en azul, junto a las ecuaciones del filtro de Kalman"
status: publicado
order: 2
prerequisites:
  - "Curso «Filtro de Bayes: ¿dónde está el dron?»"
  - Álgebra lineal básica (matrices, transpuesta, inversa, determinante)
  - Cálculo integral de una variable
---

## Sobre este curso

En el curso del filtro de Bayes, la creencia era un histograma: una barra por celda.
Funciona, pero con un estado continuo (posición y velocidad en metros) harían falta
infinitas barras. El **filtro de Kalman** resuelve esto guardando la creencia como una
**gaussiana**, descrita solo por su **media** y su **matriz de covarianza**.

La **Parte 1** construye esas herramientas: esperanza, varianza, covarianza, la
gaussiana multivariada (con su deducción) y cómo cambia una gaussiana al transformarla.
La **Parte 2** las usa para el filtro de Kalman y el filtro de Kalman extendido.
