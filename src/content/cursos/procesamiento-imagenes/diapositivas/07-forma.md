---
title: "Lección 7: Forma: solidez y relleno de huecos"
---

### Contar peces sin IA · Lección 7

# Solidez y relleno de huecos

El primer paso para separar peces que se tocan

Note:
La mancha 3 del cuadro 300 son dos peces. Hoy empezamos a separarlos: primero decidimos qué manchas analizar y preparamos su interior.

---

## Separar en cinco pasos

1. **Solidez**: ¿vale la pena analizar?
2. **Relleno de huecos**: tapar brillos
3. Distancia (lección 8)
4. Persistencia de cimas (lección 9)
5. Crecimiento de regiones (lección 9)

Note:
Es el orden de separacion.py. Los dos primeros pasos son baratos; los tres últimos son el análisis caro, y solo se hacen en las manchas sospechosas.

---

## Contorno y envolvente

- **Contorno**: `cv2.findContours`, por los centros del borde
- **Envolvente convexa**: la liga elástica, `cv2.convexHull`

$$
\text{solidez} = \frac{\text{área (píxeles)}}{\text{área de la envolvente}}
$$

Note:
Un pez recto es casi convexo: solidez cerca de 1. Dos peces que se tocan forman entradas que la liga salta: la solidez baja.

---

## Solidez en el cuadro 300

| Mancha | Solidez | |
|---|---|---|
| 1 (pez curvo) | 0.905 | sospechosa |
| 2 | 0.972 | libre |
| 3 (dos peces) | 0.892 | sospechosa |
| 4 | 0.957 | libre |

Note:
Umbral solidez_libre = 0.94. La mancha 1 es un solo pez, pero curvado: también es sospechosa. La solidez no cuenta peces, solo filtra. En todo m4, 326 de 534 manchas (61 %) son libres.

---

## Los huecos del lomo

- Umbrales estrictos 125 y 105: el **núcleo** del pez
- Los brillos dejan **huecos** → parecen estrechamientos
- Regla: región clara **≤ 60 px** y **encerrada** → gris 90
- En orden: T = 146, 125, 105

Note:
Ejemplo de la lección: un pez curvo del cuadro 285 con tres huecos de 1, 10 y 35 píxeles a 105; se rellenan los 46. En m4, 116 de las 208 sospechosas tienen algún hueco rellenado.

---

## ¿Por qué no un cierre?

- El cierre rellena **cualquier** entrada pequeña: puede pegar peces
- El relleno solo toca lo **encerrado** y pequeño
- El contorno exterior no cambia

Note:
Una región clara que toca la caja de la mancha comunica con el exterior: es fondo o la entrada entre dos peces, justo lo que no hay que tapar.

---

## Para recordar

- Solidez = área / envolvente convexa; libre si **> 0.94**
- Sospechosa ≠ varios peces: solo se **analiza**
- Huecos: claros, **≤ 60 px**, encerrados → se pintan de 90
- Puede pasar de 1: píxeles frente a centros

Note:
Siguiente lección: la transformada de distancia. Cada píxel recibe su distancia al borde, y los peces aparecen como montañas.
