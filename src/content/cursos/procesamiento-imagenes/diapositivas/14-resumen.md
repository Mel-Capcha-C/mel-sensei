---
title: "Lección 14: Resumen"
---

### Contar peces sin IA · Lección 14

# El algoritmo en una figura

Cinco etapas, del cuadro al conteo

Note:
Cierre del curso: el contador completo en un diagrama de flujo, el mismo que iría en un artículo.

---

## El diagrama

![Diagrama de flujo del contador: preprocesamiento, segmentación y separación en cada cuadro; seguimiento y conteo del video](/mel-sensei/cursos/procesamiento-imagenes/materiales/diagrama_algoritmo.png)

Note:
Recorrer la figura de arriba abajo: la columna izquierda, cuadro a cuadro; la flecha a «Detecciones» y la columna derecha; el bucle «¿más cuadros?»; el conteo al final. Para verla en detalle, abrir el PDF de los materiales.

---

## Dos columnas, dos trabajos

- **Cada cuadro:** (a) preprocesamiento → (b) segmentación → (c) separación → detecciones
- **El video:** (d) seguimiento → (e) conteo
- El **perfil** guarda los números; la **calibración** los ajusta

Note:
La columna izquierda no mira otros cuadros, salvo el filtro de estáticos. La derecha une detecciones de cuadros seguidos en pistas y las cuenta al final.

---

## Qué hace cada etapa

| Etapa | Idea clave |
|---|---|
| (a) | campo plano: el fondo a gris 200 |
| (b) | $g < 146$, apertura, área ≥ 350 |
| (c) | solidez, distancia, persistencia |
| (d) | predicción, razón de verosimilitudes, húngaro |
| (e) | ≥ 2 vistas + ocultos recuperados |

Note:
Cada fila es una parte del curso: lecciones 1 a 3, 4 a 6, 7 a 9, 10 y 11, y 12.

---

## m4 de principio a fin

| Paso | m4 |
|---|---|
| manchas ≥ 350 px | 534 |
| sospechosas | 208 |
| peces de más (persistencia) | +27 |
| detecciones | 561 |
| pistas | 205 |
| **conteo** (real 200) | **198** |

Note:
De 751 manchas tras la apertura, 217 son restos pequeños. La separación añade 27 peces. Cada pez se ve unas tres veces, así que 561 detecciones forman 205 pistas; 7 de una sola vista no se cuentan.

---

## Supuestos

1. Cámara fija, fondo claro y uniforme
2. Fondo que cambia despacio
3. Peces que avanzan sin pararse
4. Cada pez se ve varias veces
5. Dos peces pegados = dos cimas

Note:
Si una condición falla, falla el contador. Es la parte que no debe faltar en la sección de métodos de un artículo.

---

## Para recordar

- 5 etapas: (a) imagen, (b) manchas, (c) peces, (d) pistas, (e) conteo
- Lubinas −1.27 %, carpines +0.41 % (total)
- Validación no independiente: los 52 videos se usaron para desarrollar
- Figura en PDF, español e inglés, lista para un artículo

Note:
Fin del curso. La figura y su fuente TikZ están en los materiales de la lección.
