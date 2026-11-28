---
title: "Filtro de Bayes: ¿dónde está el dron?"
description: "Cómo un robot combina movimiento y sensores imperfectos para saber dónde está. Teoría, código, animaciones y una demo interactiva, todo con un mismo ejemplo: un dron en un corredor."
level: Introductorio
language: es
tags: [probabilidad, robótica, drones, estimación de estado, Python]
cover: ./imagenes/creencia-final.png
coverAlt: "Histograma de la creencia del dron con una barra alta en la celda 7 y el rótulo «más probable: celda 7»"
status: publicado
order: 1
prerequisites:
  - Probabilidad básica (qué es una distribución, probabilidad condicional)
  - Python básico (listas, funciones); NumPy ayuda pero no es obligatorio
---

## Sobre este curso

Un dron sin GPS vuela por un corredor con tres puertas. Su sensor se equivoca a veces
y sus motores nunca avanzan exactamente lo que se les pide. Aun así, en dos ciclos
de **predecir** y **corregir** el dron pasa de «no tengo idea» a «la celda 7 es, con
diferencia, la más probable».

La lección 3 es opcional: deduce las fórmulas a partir de la suposición de Markov.

Cada lección tiene su presentación, y todas usan los mismos números,
para que puedas comprobar cada paso a mano o con código.
