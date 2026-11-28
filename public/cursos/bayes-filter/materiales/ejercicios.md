# Filtro de Bayes: ejercicios con solución

Curso: Filtro de Bayes · Mel Sensei
Usa el corredor del curso salvo que el ejercicio diga otra cosa:
20 celdas (0–19), puertas en 2, 7 y 15, p(puerta | puerta) = 0.6, p(puerta | pared) = 0.2,
movimiento de 5 celdas con núcleo [0.1, 0.8, 0.1].

---

## Ejercicio 1 (a mano)
Un corredor de 10 celdas tiene una sola puerta, en la celda 4. El sensor dice «puerta»
con probabilidad 0.8 si hay puerta y 0.1 si no la hay. Partiendo de una creencia uniforme,
¿cuánto vale bel(celda 4) después de una lectura «puerta»?

**Solución.** Prior = 0.1 en cada celda.
Sin normalizar: celda 4 → 0.1 × 0.8 = 0.08; cada una de las otras 9 → 0.1 × 0.1 = 0.01, total 0.09.
η = 1 / (0.08 + 0.09) = 1 / 0.17.
bel(4) = 0.08 / 0.17 ≈ **0.47**.

## Ejercicio 2 (con `corredor.py`)
Repite el ejemplo del curso (puerta → mover 5 → ?), pero ahora la segunda lectura es «pared».
¿Qué celda es la más probable y con qué creencia?

**Solución.** La celda **12**, con bel ≈ **0.152** (la celda 7 baja a ≈ 0.076).
Ahora la hipótesis «fantasma» gana: venir de la puerta 7 y terminar frente a una pared
explica mejor la lectura que venir de la puerta 2 y terminar frente a la puerta 7.

## Ejercicio 3 (con `corredor.py`)
Cambia `P_ACIERTO` a 0.9 y repite el ejemplo original (puerta → mover 5 → puerta).

**Solución.** Tras la primera lectura, cada celda con puerta queda en ≈ 0.148 (antes 0.115).
Al final, la celda 7 llega a ≈ **0.442** (antes 0.299). Un sensor más fiable separa más
rápido las hipótesis, pero el algoritmo es exactamente el mismo.

## Ejercicio 4 (para pensar)
¿Por qué el paso de predicción nunca puede hacer la creencia más «aguda» que antes?

**Solución.** La predicción solo desplaza y promedia (convoluciona) la creencia con el
núcleo de movimiento. Promediar reparte probabilidad entre vecinos y nunca la concentra;
solo la actualización con un sensor puede volver a concentrarla.
