---
title: "Lección 2: Fondo y campo plano"
---

### Contar peces sin IA · Lección 2

# Fondo y campo plano

Iluminar parejo lo que la lámpara no ilumina parejo

Note:
En la lección 1 vimos que las esquinas del canal son más oscuras que el centro. Hoy lo arreglamos con una división: es la primera etapa real del contador.

---

## El fondo no es parejo

| Lugar (ROI) | Centro | Esquinas |
|---|---|---|
| Fondo $F$ | 227 | 124, 70, 61, 49 |

- **25 560** píxeles del canal **vacío** bajan de 146
- Con un umbral fijo, las esquinas serían «peces»

Note:
Causas: la lente oscurece los bordes (viñeteado), la lámpara no es pareja y las paredes hacen sombra. Pregunta al grupo: ¿subirían el umbral, lo bajarían, o harían otra cosa? Ninguna de las dos primeras funciona en todo el canal.

---

## La luz multiplica

$$
f(x, y) = F(x, y) \cdot t(x, y)
$$

| Mismo pez, $t = 0.385$ | Fondo 226 | Fondo 100 |
|---|---|---|
| Restar $F - f$ | 139.0 | 61.5 |
| Dividir $200 \cdot f / F$ | **77.0** | **77.0** |

Note:
t es la transmitancia: la fracción de luz que deja pasar el pez. Vale 1 en el agua. Restar da un contraste que depende del lugar; dividir no. Por eso se llama corrección de campo plano, como en astronomía.

---

## Fondo: la mediana temporal

- **60 cuadros** repartidos en el video (0, 8, 16, … 498)
- Cada píxel: ordenar sus 60 valores y tomar el del **medio**
- Píxel (75, 491): 4 muestras de pez
- Mediana **188** · media 181.90 (sin pez: 188.12)

Note:
Aquí se reproduce la animación MedianaTemporal (32 s, al principio de la lección). La mediana aguanta mientras menos de la mitad de las muestras sean de pez; la media se mueve con una sola. Si un objeto se queda quieto más de la mitad del tiempo, la mediana también lo toma por fondo: eso lo resuelve la lección 6. En vivo, el fondo se toma de los primeros 3 segundos con el canal vacío.

---

## Ganancia y corrección

$$
\begin{aligned}
G &= \frac{200}{\max(F, 1)} \\
g &= \big\lfloor \min(f \cdot G,\ 255) \big\rfloor
\end{aligned}
$$

| Píxel | $f$ | $F$ | $G$ | $g$ |
|---|---|---|---|---|
| esquina inf. der. | 49 | 49 | 4.0816 | 200 |
| pez | 87 | 226 | 0.8850 | 76 |

Note:
La ganancia se calcula una vez; en cada cuadro solo se multiplica. El mínimo con 255 satura los reflejos; el contador trunca, por eso el pez da 76 y no 77. Pregunta: ¿qué ganancia tiene un píxel con F = 50? Respuesta: 4.

---

## El resultado

| ROI, cuadro 300 | Moda | Menores que 146 |
|---|---|---|
| Sin corregir | 226 | 41 674 |
| Campo plano | **200** | **16 751** |

- Fondo oscuro: de 25 235 píxeles «oscuros» quedan **13**
- Desviación del fondo: 23.5 → **2.9**

Note:
Los 16 751 que quedan son casi todos peces. En la lección se ven las dos imágenes umbralizadas: la franja negra del borde desaparece.

---

## Para recordar

- La iluminación **multiplica**: se corrige **dividiendo** por el fondo
- Fondo = **mediana** temporal: resiste a los peces que pasan
- $G = 200/F$ una vez; cada cuadro, $g = \lfloor\min(f G, 255)\rfloor$
- Umbral 146 = el pez deja pasar **menos del 73 %** de la luz

Note:
Siguiente lección: antes de umbralizar, el contador suaviza la imagen con un filtro gaussiano de 3 × 3. Veremos qué es una convolución.
