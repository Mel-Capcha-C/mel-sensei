---
title: "Lección 10: El modelo de movimiento"
---

### Contar peces sin IA · Lección 10

# El modelo de movimiento

Adónde salta el pez

Note:
Empieza la Parte 4. Ya tenemos detecciones en cada cuadro; ahora hay que reconocer al mismo pez de un cuadro al siguiente. Para eso, primero hay que predecir adónde salta.

---

## Un pez, tres vistas

- m4: **561 detecciones** para 200 peces
- Cuadros 403 → 404 → 405: saltos de **429.7** y **486.6** px
- Coordenadas del seguimiento: ROI llevada a 1280 × 720

Note:
Cada pez se ve unas 2.8 veces. Un pez cruza el canal en unos tres cuadros: salta cientos de píxeles, no está «más o menos en el mismo sitio». Si una caja está cortada por el borde, el salto se mide con el lado que se ve.

---

## El salto depende del lugar

$$
\begin{aligned}
\text{salto} = c_0 &+ c_1 u + c_2 u^2 \\
&+ c_3 w + c_4 w^2
\end{aligned}
$$

- $u = \min(x, 700)/1000 - 0.3$, $\;w = y/720 - 0.5$
- 2210 pares aislados; solo $x < 560$ (censura): 1776

Note:
Centrar las variables hace que c0 sea el salto en x = 300, centro del canal. A la derecha de 560 los peces rápidos salen del canal y solo quedarían los lentos: por eso no se usan. El tope en 700 evita que la parábola se curve donde no hay datos.

---

## Mínimos cuadrados

- Ecuaciones normales: $A^\top A\, c = A^\top d$
- Juguete: $c_0 = 1460/3 = 486.67$, $c_1 = 16/0.08 = 200$
- Robusto: $\sigma = 1.4826 \cdot \text{mediana}|r|$, fuera si $|r| \ge 3.5\sigma$
- $c_0 = 499.64$, $\sigma_x = 53.51$; máximo en $y = 407$

Note:
Se descartan 8 pares atípicos. Los peces van más rápido hacia la derecha y en el centro del canal, como el agua, que corre más lenta junto a las paredes. Pero la dispersión es grande: el modelo da el salto típico de un lugar, no el de cada pez.

---

## La memoria del pez

$$
r_2 = \rho\, r_1 + e, \qquad \rho = \frac{\sum r_1 r_2}{\sum r_1^2} = 0.8488
$$

- Sin conocer al pez: $\sigma_x = 53.51$
- Conociendo su salto anterior: $\sigma_{x2} = 24.56$
- Vertical: $\rho_y = 0.6494$

Note:
Con 418 ternas aisladas. El pez lento sigue lento: conserva el 85 % de su desvío. Conocer un salto reduce la incertidumbre a menos de la mitad; el error medio baja de 43.2 a 21.1 píxeles.

---

## Predecir el cuadro 405

$$
\begin{aligned}
\Delta x &= 546.2 + 0.8488 \cdot (-60.2) \\
&= 495.2 \pm 24.6
\end{aligned}
$$

- Medido: **486.6** (error −8.6)
- Sin memoria: 546.2 ± 53.5 (error −59.6)
- Si falta un cuadro: $\sigma \cdot \text{pasos}^{0.75}$

Note:
El pez del cuadro 403 fue 60 píxeles más lento de lo esperado, y lo siguió siendo. La incertidumbre crece entre la raíz de los pasos (errores independientes) y los pasos (el mismo error repetido).

---

## Calibración automática

- **Votación:** 372 508 parejas votan su desplazamiento
- Pico: **(495.0, 15.3)**, unos 470 px por cuadro en la imagen
- Emparejamiento guiado + ajuste, 3 vueltas: **11 324 pares**
- Casi el mismo salto que con aislados: $c_0$ 502.95 frente a 499.64

Note:
En m4 solo hay 66 pares aislados; el contador pide 150. La votación funciona con peces en grupo: las parejas del mismo pez se amontonan en un pico. El contador usa los valores guardados en pez_lubina.json, calibrados con peces aislados.

---

## Para recordar

- Salto = polinomio de la posición, por **mínimos cuadrados robustos**
- Residuo **AR(1)**: el pez conserva su desvío, $\rho = 0.85$
- Conocer un salto: $\sigma$ de 53.5 a **24.6**
- Calibrar cambia números, no el algoritmo

Note:
Siguiente lección: con la predicción y su incertidumbre, decidir qué detección es qué pez. Razón de verosimilitudes y algoritmo húngaro.
