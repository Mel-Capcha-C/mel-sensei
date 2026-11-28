# Filtro de Kalman, Parte 1: ejercicios con solución

Curso: Filtro de Kalman · Mel Sensei

---

## Lección 1: esperanza, media y varianza

### Ejercicio 1
Con la tabla de ventas de la lección (0, 50, 120 y 180 £ con probabilidades 0.10, 0.40, 0.30
y 0.20), calcula E[g²], la varianza y la desviación típica de la ganancia.

**Solución.** E[g²] = 0(0.10) + 2500(0.40) + 14 400(0.30) + 32 400(0.20) = 11 800.
Var = 11 800 − 92² = 3 336 £², σ ≈ **57.8 £**.

### Ejercicio 2
El error de altura del dron tiene media 0.20 m y varianza 0.76 m². Si lo expresamos en
centímetros (e_cm = 100 e), ¿cuáles son su media y su varianza?

**Solución.** Por la linealidad, E[100 e] = 100 · 0.20 = **20 cm**. La varianza se multiplica
por 100²: Var = 10 000 · 0.76 = **7 600 cm²** (σ ≈ 87 cm, igual que antes).

## Lección 2: la distribución normal

### Ejercicio 3
El GPS mide la altitud con μ = 100 m y σ = 15 m. ¿Qué probabilidad hay de que una lectura
esté entre 70 y 130 m?

**Solución.** Es el intervalo μ ± 2σ: P = erf(2/√2) ≈ **0.954**.

### Ejercicio 4
Con el mismo GPS, ¿qué probabilidad hay de que una lectura supere los 130 m?

**Solución.** Por simetría, la probabilidad fuera de μ ± 2σ se reparte igual a cada lado:
(1 − 0.954) / 2 ≈ **0.023**.

## Lección 3: covarianza

### Ejercicio 5
X e Y valen 0 o 1, con p(0,0) = 0.4, p(0,1) = 0.1, p(1,0) = 0.1, p(1,1) = 0.4.
Calcula Cov[X, Y] y el coeficiente de correlación.

**Solución.** μx = μy = 0.5. E[XY] = 1 · 1 · 0.4 = 0.4, así que Cov = 0.4 − 0.25 = **0.15**.
Var[X] = Var[Y] = 0.5 − 0.25 = 0.25, y ρ = 0.15 / (0.5 · 0.5) = **0.6**.

### Ejercicio 6
Escribe Σ para σx = 2, σy = 1 y ρ = 0.5, y calcula sus autovalores.

**Solución.** Σ = [4 1; 1 1]. λ = 2.5 ± √(1.5² + 1) = 2.5 ± 1.80, es decir **4.30 y 0.70**.
Los semiejes de la elipse de 1σ miden √4.30 ≈ 2.07 y √0.70 ≈ 0.83.

## Lección 4: funciones de variables aleatorias

### Ejercicio 7
X ~ 𝒩(1, 4). ¿Cuál es la distribución de Y = −3X + 2?

**Solución.** Sigue siendo normal, con μy = −3 · 1 + 2 = **−1** y σy² = 9 · 4 = **36**:
Y ~ 𝒩(−1, 36).

### Ejercicio 8
Con Σx = I (2 × 2) y A = [1 2; 0 1], calcula Σy = A Σx Aᵀ y la correlación de Y.

**Solución.** Σy = A Aᵀ = **[5 2; 2 1]**. ρ = 2 / √(5 · 1) ≈ **0.89**.

## Lección 5: deducción de la gaussiana multivariada

### Ejercicio 9
Encuentra la matriz de Cholesky L de Σ = [4 2; 2 2] y comprueba que |det L| = √det Σ.

**Solución.** Con L = [a 0; b c]: a² = 4, ab = 2, b² + c² = 2. Entonces a = 2, b = 1, c = 1:
**L = [2 0; 1 1]**. det Σ = 8 − 4 = 4 y det L = 2 = √4.

### Ejercicio 10
¿Cuánto vale la densidad de 𝒩(x; 0, diag(4, 9)) en su media?

**Solución.** En la media el exponente es 0, así que p = 1/√det(2πΣ) = 1/(2π · √36) =
1/(12π) ≈ **0.0265**.
