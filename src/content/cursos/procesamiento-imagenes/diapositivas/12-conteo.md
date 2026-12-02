---
title: "Lección 12: Contar"
---

### Contar peces sin IA · Lección 12

# Contar

Pistas, peces ocultos y error

Note:
Ya seguimos a cada pez de un cuadro al siguiente. Hoy: qué pistas se cuentan, cómo se recuperan los peces que estuvieron ocultos en un grupo y qué tan bien cuenta el contador.

---

## Contar pistas, no detecciones

| Vistas | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Pistas de m4 | 7 | 48 | 142 | 8 |

- Se cuentan las de **2 vistas o más**: 198 de 200

Note:
Una pista de una vista puede ser un trozo de pez, un pez cortado en el borde o una mancha suelta. En m4 hay 7: dos manchas pequeñas en la entrada, dos piezas de separaciones dudosas y tres manchas enteras sin enlazar.

---

## Peces ocultos

1. Vista **clara**: razón ≤ 0.4
2. Su posición (adelante o atrás) cae en **otra detección**
3. Esa detección mide ≥ **1.25 ×** lo habitual de su pez

- m8, pista 396: mancha de 7683 px, **2.73 ×** → se recupera

Note:
Dos peces cruzados en el cuadro 243 forman una sola mancha; en el 244 uno se ve suelto una sola vez. Conteo = confirmadas + recuperadas.

---

## Tres formas de medir el error

- Error de un video: $e_v = (C_v - N_v)/N_v$
- Error medio: media de $e_v$ (se **cancelan**)
- Error absoluto medio: media de $|e_v|$

| | Total | Absoluto medio |
|---|---|---|
| lubinas | −1.27 % | 1.12 % |
| carpines | +0.41 % | 0.66 % |

Note:
Los 52 videos dan exactamente los mismos conteos que el contador. Las lubinas se cuentan siempre de menos: 22 de menos, 4 exactos. Los carpines, de más y de menos: la suma de errores es de 125 peces y en el total solo quedan 75. Eso es la compensación.

---

## ¿Ayuda la recuperación?

- Lubinas: −1.93 % → **−1.27 %** (+105 peces)
- Carpines: −0.43 % → **+0.41 %** (+154 peces)
- Carpín 879: absoluto medio 0.47 % → **0.88 %**

Note:
En promedio ayuda, pero no siempre: en el grupo de 879 carpines el contador ya contaba de más, y los peces recuperados lo empeoran.

---

## Una validación honesta

- Los 52 videos se usaron para **desarrollar**: sobreajuste
- El número real sale del nombre de la carpeta
- Una cámara, un canal, una luz
- Canal nuevo: separar videos **solo para la prueba**

Note:
Medir el error con los mismos datos con que se ajustó el algoritmo da un número optimista. En un canal nuevo: grabar, apartar videos de prueba, calibrar con el resto, contar a mano los de prueba y medir una sola vez.

---

## Para recordar

- Conteo = **confirmadas** (≥ 2 vistas) + **recuperadas**
- Recuperar: vista clara, dentro de otra mancha, mancha ≥ 1.25 ×
- Dar el error **de cada video**, no solo el total
- Sin datos de prueba aparte, el error es optimista

Note:
Siguiente y última lección: la práctica. Un contador didáctico completo en Python y OpenCV sobre un video de FCDataZJU, comparado con el conteo real.
