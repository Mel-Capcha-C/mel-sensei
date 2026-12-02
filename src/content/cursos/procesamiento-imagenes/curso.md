---
title: "Procesamiento digital de imágenes: contar peces sin IA"
description: "Cómo un programa cuenta los peces que cruzan un canal con técnicas clásicas: campo plano, umbral, morfología, componentes, transformada de distancia, tracking y conteo. Cada lección es una etapa de un contador real, con videos reales de peces."
level: Intermedio
language: es
tags: [procesamiento de imágenes, visión por computadora, OpenCV, NumPy, acuicultura, Python]
cover: ./imagenes/portada.png
coverAlt: "Canal retroiluminado visto desde arriba, con cuatro lubinas oscuras sobre el fondo blanco"
status: borrador
order: 3
prerequisites:
  - Python básico (listas, funciones, bucles); NumPy ayuda pero no es obligatorio
  - Matrices y vectores (indexar, sumar, multiplicar por un número)
  - "Para la Parte 4: el curso «Filtro de Bayes» y la Parte 1 de «Filtro de Kalman»"
---

## Sobre este curso

En una piscigranja hay que saber cuántos peces pasan de un estanque a otro. Contarlos a mano es lento
y cansa; un error de pocos por ciento, con miles de alevines, es mucho dinero. Este curso construye,
pieza a pieza, un **contador automático** para un canal retroiluminado: una cámara mira desde arriba,
cada pez es una sombra oscura sobre un fondo blanco, y el programa lo detecta, lo sigue de un cuadro al
siguiente y lo cuenta una sola vez.

Todo con **procesamiento digital de imágenes clásico**, sin redes neuronales: cada etapa es una
operación que puedes calcular a mano en una matriz pequeña, ver en una imagen y ajustar con un
parámetro.

El curso sigue el código de un contador real,
[Fish_Counter_PDI](https://github.com/Mel-Capcha-C/Fish_Counter_PDI), en el mismo orden en que procesa
cada cuadro. Al terminar sabrás qué hace cada etapa y por qué cada parámetro tiene el valor que tiene.

- **Parte 1. La imagen y su preparación:** la imagen como matriz, el fondo y el campo plano, el filtrado.
- **Parte 2. Segmentación:** umbral, morfología, componentes conexos y objetos estáticos.
- **Parte 3. Separar peces que se tocan:** forma, transformada de distancia y persistencia.
- **Parte 4. Del cuadro al video:** modelo de movimiento, asociación y conteo.

## Los datos

Los ejemplos usan videos de **FCDataZJU**: Zhou, Jialong (2022), *FCDataZJU*, figshare, conjunto de
datos, <https://doi.org/10.6084/m9.figshare.21601548.v2>, con licencia
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tiene 52 videos de lubinas
(*Micropterus salmoides*) y carpines (*Carassius auratus*) cruzando un canal, agrupados en carpetas
según cuántos peces pasan (200, 500, 800, 1000…). Las figuras con cuadros de estos videos indican si se modificaron (recorte, gris,
umbral…). Para ejecutar los scripts del curso, descarga el conjunto de datos y descomprímelo.
