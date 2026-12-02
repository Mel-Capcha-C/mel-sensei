---
title: "Lección 9: Persistencia: cuántas montañas son peces"
---

### Contar peces sin IA · Lección 9

# Persistencia

Cuántas montañas son peces

Note:
El relieve de la distancia tiene montañas y montículos. Hoy decidimos cuáles son peces, inundando el relieve y bajando el agua.

---

## El agua que baja

- Nivel $t$: de 0.4 en 0.4, desde la cima más alta
- Islas: $f > t$, conectividad 8
- **Nace** una cima · **se funden** dos islas en el **paso**

Note:
Aquí se reproduce la animación AguaQueBaja. Cada cima vive desde que nace hasta que se funde con una más alta: es la persistencia topológica.

---

## La regla del contador

$$
\begin{aligned}
&t / c < 0.88 \\
&c \ge 7.5 \\
&\text{área} \ge 60
\end{aligned}
$$

- Dos colinas, paso 5: $4.8/13 = 0.369$ → **dos peces**
- Paso 12.5: $12.4/13 = 0.954$ → **un pez**

Note:
La razón es relativa: vale para peces grandes y pequeños. La cima mínima pide unos 15 píxeles de grosor. Islas que nunca se funden se aceptan con razón 0.01.

---

## La V del cuadro 302

- Cimas de **18.78** y **13.99**
- Se funden en $t = 1.18$: razón **0.084** → **dos peces**
- Montículos de 13.78 y 13.66: razón 0.956 y 0.965 → no
- Cima de 2.80: no llega a 7.5

Note:
Aquí se usa la aplicación interactiva de la lección: bajar el agua sobre la V y sobre la pareja de la pared, y leer la lista de eventos.

---

## La pareja de la pared (cuadro 300)

- Solo **nace una cima**: 33.79
- Los dos cuerpos son **una sola montaña**
- El contador ve **un pez** en este cuadro
- El pez curvo de arriba: montículos de razón ~0.97 → uno

Note:
Ninguna regla de forma separa lo que es una sola montaña. El seguimiento ayudará a juntar lo que se ve en varios cuadros. En m4, el contador cuenta 198 de 200: los que faltan nunca se separan de su grupo.

---

## Repartir los píxeles

1. Semillas: discos de radio 2 en las cimas
2. Bajar de 0.8 en 0.8: cada píxel descubierto toma la etiqueta de un vecino
3. Al final, todos los que queden

- Cuadro 302: 6858 → **3544 + 3314**

Note:
Se crece desde lo alto: cada pez se queda con su cuerpo y las regiones se encuentran en el paso. El primer prototipo usaba cv2.watershed y solo asignaba un 22 % del área; el contador reparte todos los píxeles.

---

## Para recordar

- Persistencia: cuánto vive una cima antes de fundirse
- Pez aparte si razón **< 0.88**, cima **≥ 7.5**, área **≥ 60**
- m4: 208 sospechosas → **27 peces** recuperados
- Reparto por niveles desde las cimas

Note:
Con esto termina la Parte 3. Ya tenemos detecciones en cada cuadro. La Parte 4 las une de un cuadro al siguiente para contar cada pez una sola vez.
