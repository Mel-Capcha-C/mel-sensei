---
title: "Lección 2: Actualización"
---

### Filtro de Bayes · Lección 2

# Actualización

La regla de Bayes con evidencia

Note:
El dron mira hacia abajo y la cámara dice «veo una puerta». ¿Qué hacemos con eso?

---

## El modelo del sensor

| Situación real | p(«puerta» \| x) |
|---|---|
| Hay puerta | **0.6** |
| Hay pared | **0.2** |

Una cámara mediocre… y va a bastar.

Note:
60 % de aciertos y 20 % de falsas alarmas. Insistir: no necesitamos un sensor perfecto.

---

## La regla de Bayes

$$
bel(x) = \eta \; p(z \mid x) \; \overline{bel}(x)
$$

1. **Multiplicar** por la verosimilitud
2. **Normalizar** para que sume 1

Note:
Dos pasos. La η es solo el número que hace que todo vuelva a sumar 1.

---

## Multiplicar

- Celda con puerta: $0.05 \times 0.6 = 0.030$
- Celda con pared: $0.05 \times 0.2 = 0.010$

### Puerta = 3 veces más probable

Note:
El 3 sale de 0.6 / 0.2. Multiplicar es el «y» de la probabilidad: tenía que creerlo antes Y explicar lo que veo.

---

## Normalizar

$$
3(0.030) + 17(0.010) = 0.26
$$

$$
\frac{0.030}{0.26} \approx 0.115
\qquad
\frac{0.010}{0.26} \approx 0.038
$$

Note:
Como repartir de nuevo lo que quedó de una torta para que vuelva a ser una torta entera. La forma no cambia, solo la escala.

---

## Resultado: tres hipótesis

- Las tres puertas quedan en **0.115**
- Todas las paredes en **0.038**
- El filtro *no elige* todavía: espera más evidencia

Note:
Puente a la lección 3: ahora el dron se mueve, y la creencia se mueve con él.
