---
title: "Lección 13: Práctica"
---

### Contar peces sin IA · Lección 13

# Tu propio contador

Todo el curso en un archivo

Note:
Doce lecciones de piezas, ahora juntas: contador_didactico.py, unas 450 líneas, con los mismos conteos que el contador de Mel en los 52 videos.

---

## Del cuadro al conteo

1. Imagen: fondo, campo plano, suavizado (1–3)
2. Manchas: umbral, apertura, componentes, estáticos (4–6)
3. Peces: solidez, distancia, persistencia (7–9)
4. Video: movimiento, asociación, conteo (10–12)

Note:
Cada función del programa lleva el nombre de lo que hace y está en el orden del curso. Las constantes, al principio, agrupadas por lección.

---

## Ejecutarlo

```bash
python contador_didactico.py m4.mp4 --real 200
```

- 499 cuadros, 561 detecciones, 205 pistas
- 198 + 0 = **198** peces, error −1.00 %
- c3 (carpines): 494 + 7 = 501 de 500

Note:
La cuenta de m4 vale 0 hasta el cuadro 209 y sube casi en línea recta: 89 tras el cuadro 300, 193 tras el 400.

---

## Un cambio cada vez (lubinas de 800)

| Variante | Diferencia |
|---|---|
| sin separar | **−357** |
| sin recuperar ocultos | −46 |
| razón 0.80 | −33 |
| sin memoria | −28 |
| umbral 130 / 160 | +1 / +8 |

Note:
Antes de mostrar la tabla, pedir al grupo que prediga qué etapa pesa más. La separación es la clave; el umbral casi no importa gracias al campo plano. Base: 4706 de 4800.

---

## ¿Mejorar con estos datos?

- Umbral 160, área 200, razón 0.95: **+8 o +9** peces
- Elegirlos aquí sería **sobreajuste**
- Comprobar en videos de prueba aparte y en los demás grupos

Note:
Es la lección 12 en la práctica: un parámetro elegido por cómo cuenta en los mismos videos con que se mide da un error optimista.

---

## Retos

- Contar un grupo entero y su error medio
- Conectividad 8 en las manchas
- Elección voraz en lugar del húngaro
- Sin campo plano
- Tu propio canal: calibrar y apartar videos de prueba

Note:
Anotar la predicción antes de ejecutar cada reto. No hay una única respuesta.

---

## Para recordar

- Sin aprendizaje automático: cada número se explica, se mide y se cambia
- La **separación** es la etapa que más pesa
- El campo plano hace robusto el umbral
- En otro canal, hay que volver a medir

Note:
El contador funciona en un canal con fondo claro y cámara fija; esa es su ventaja y su límite. La lección 14 lo resume en una figura.
