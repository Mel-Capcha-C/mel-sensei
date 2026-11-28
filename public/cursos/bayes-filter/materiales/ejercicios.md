# Filtro de Bayes: ejercicios con solución

Curso: Filtro de Bayes · Mel Sensei

Usa el modelo del curso salvo que el ejercicio diga otra cosa:

- Corredor **circular** de 20 celdas (0–19); después de la 19 viene la 0. Puertas en 2, 7 y 15.
- Probabilidad de medición: p(z = puerta | puerta) = 0.6, p(z = puerta | pared) = 0.2.
- Probabilidad de transición: con u = «quieto» el dron no se mueve; con u = +5 avanza
  4, 5 o 6 celdas con probabilidades 0.1, 0.8 y 0.1.
- Creencia inicial uniforme: bel(x₀) = 0.05 en cada celda.

---

## Ejercicio 1 (a mano)
Un corredor de 10 celdas tiene una sola puerta, en la celda 4. El sensor dice «puerta»
con probabilidad 0.8 si hay puerta y 0.1 si no la hay. Partiendo de una creencia uniforme
y sin moverse, ¿cuánto vale bel(x₁ = 4) después de una lectura «puerta»?

**Solución.** La predicción con «quieto» deja la creencia igual: bel̄(x₁) = 0.1 en cada celda.
Sin normalizar: celda 4 → 0.8 × 0.1 = 0.08; cada una de las otras 9 → 0.1 × 0.1 = 0.01, total 0.09.
η = 1 / (0.08 + 0.09) = 1 / 0.17 ≈ 5.88.
bel(x₁ = 4) = 0.08 / 0.17 ≈ **0.47**.

## Ejercicio 2 (a mano)
Partiendo de bel(x₁) del curso (0.115 en las puertas, 0.038 en las paredes), calcula la
predicción bel̄(x₂ = 1) con u₂ = +5.

**Solución.** A la celda 1 se llega desde la 15 (avanzando 6), la 16 (avanzando 5) y la 17
(avanzando 4), dando la vuelta al corredor:
bel̄(x₂ = 1) = 0.1 × bel(15) + 0.8 × bel(16) + 0.1 × bel(17)
= 0.1 × 0.115 + 0.8 × 0.038 + 0.1 × 0.038 ≈ **0.046**.

## Ejercicio 3 (con `corredor.py`)
Repite el ejemplo del curso (k = 1: quieto y «puerta»; k = 2: +5), pero ahora la segunda
lectura es «pared». ¿Qué celdas son las más probables?

**Solución.** Empatan las celdas **0 y 12**, con bel ≈ **0.110** cada una; la celda 7 baja a
≈ 0.055. Ahora las hipótesis «fantasma» (venir de la puerta 15 o de la puerta 7) explican
mejor la lectura que venir de la puerta 2 y terminar frente a la puerta 7.

## Ejercicio 4 (con `corredor.py`)
Cambia `P_ACIERTO` a 0.9 y repite el ejemplo original.

**Solución.** Tras la primera lectura, cada celda con puerta queda en ≈ 0.148 (antes 0.115).
Al final, la celda 7 llega a ≈ **0.337** (antes 0.222). Un sensor más fiable separa más
rápido las hipótesis, pero el algoritmo es exactamente el mismo.

## Ejercicio 5 (para pensar)
¿Por qué el paso de predicción nunca puede hacer la creencia más «aguda» que antes?

**Solución.** La predicción desplaza la creencia y la promedia con la probabilidad de
transición (una convolución). Promediar reparte probabilidad entre vecinos y nunca la
concentra; solo la corrección con una medición puede volver a concentrarla.
