---
title: "Lección 6: Componentes conexos y objetos estáticos"
---

### Contar peces sin IA · Lección 6

# Componentes conexos

De píxeles a manchas, y las manchas que no se mueven

Note:
Hasta ahora decidimos píxel por píxel. Hoy agrupamos los píxeles en manchas, medimos cada una y descartamos dos tipos de manchas que no son peces: las pequeñas y las quietas.

---

## Conectividad 4 y 8

- **4**: vecinos que comparten un **lado**
- **8**: también los de la **esquina**
- Juguete: 4 manchas con 4, **3** con 8
- Contador: **4** para las manchas, 8 para las cimas (lección 9)

Note:
Con conectividad 4, dos peces que se rozan por una esquina quedan separados. Es la misma cruz de la apertura.

---

## Etiquetado en dos pasadas

1. Recorrer fila a fila: etiqueta nueva, copiada o **equivalencia**
2. Reemplazar cada etiqueta por la de su grupo

- U del juguete: brazos 1 y 2 → en $(5, 2)$: **1 ≡ 2**
- Equivalencias con **unión-búsqueda**

Note:
La lista padre guarda a qué etiqueta apunta cada una; anotar 1 ≡ 2 es poner padre[2] = 1. Al final hay 4 manchas de 14, 1, 1 y 4 píxeles.

---

## Área, caja y centro

| Mancha | Área | Toca |
|---|---|---|
| 1 | 2433 | — |
| 2 | 3204 | — |
| 3 | 7235 | izquierda |
| 4 | 3657 | — |

Note:
Son las 4 manchas del cuadro 300 tras la apertura, con cv2.connectedComponentsWithStats. La 3 son los dos peces pegados a la pared y toca el borde izquierdo: el contador lo anota para las lecciones 8 y 12.

---

## El área mínima: 350

- m4: **751** manchas en 499 cuadros
- **217** menores que 350: mediana 11 px, máxima **296**
- Las que quedan: mínima **403**
- El umbral cae en un **hueco**: robusto

Note:
Entre 296 y 403 no hay ninguna mancha. Cualquier valor en ese hueco da el mismo resultado: así se elige un parámetro con datos.

---

## Objetos que no se mueven

- c3: mancha borrosa desde el cuadro **451** hasta el final
- Solo 28 de 60 cuadros del fondo la ven: la mediana **no** la absorbe
- Regla: celdas de 4 × 4 oscuras en **6 de 10** cuadros
- Estática si **≥ 60 %** de la mancha es persistente

Note:
Se marca desde el cuadro 458, en 360 de los 388 cuadros. En los demás, un pez pasa por encima y la mancha unida se conserva: mejor eso que perder un pez. El límite: un pez que se detiene más de 6 cuadros se tomaría por estático.

---

## Para recordar

- Manchas = componentes con **conectividad 4**
- Dos pasadas + unión-búsqueda
- `area_min` = 350, en un hueco del histograma
- Estático = oscuro en el mismo sitio **6 de 10** cuadros

Note:
Siguiente lección: algunas manchas tienen varios peces. Empezamos a separarlos mirando su forma: la solidez y el relleno de huecos.
