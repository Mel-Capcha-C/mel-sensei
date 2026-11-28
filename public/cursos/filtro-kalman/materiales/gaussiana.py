"""Esperanza, varianza, covarianza y gaussianas: los números de la Parte 1 del curso.

Curso: Filtro de Kalman, Mel Sensei.
Ejecutar:  python gaussiana.py
Requiere:  numpy
"""
import math
import numpy as np

rng = np.random.default_rng(0)


def titulo(t):
    print(f"\n=== {t} ===")


# --- Lección 1: esperanza, media y varianza ----------------------------------
titulo("Lección 1: ventas")
ganancia = np.array([0, 50, 120, 180])          # £ según las unidades vendidas
prob = np.array([0.10, 0.40, 0.30, 0.20])
media = np.sum(ganancia * prob)                  # E[X]
mu2 = np.sum(ganancia**2 * prob)                 # E[X^2], segundo momento ordinario
var = mu2 - media**2                             # nu_2 = mu_2 - mu^2
print(f"E[ganancia] = {media:.0f} £   E[X^2] = {mu2:.0f}   Var = {var:.0f}   sigma = {math.sqrt(var):.2f} £")

titulo("Lección 1: error de altura del dron")
err = np.array([-1, 0, 1, 2])                    # metros
p = np.array([0.2, 0.5, 0.2, 0.1])
m = np.sum(err * p)
m2 = np.sum(err**2 * p)
print(f"E[e] = {m:.2f} m   E[e^2] = {m2:.2f} m^2   Var = {m2 - m**2:.2f} m^2   sigma = {math.sqrt(m2 - m**2):.3f} m")
print(f"Primer momento central nu_1 = {np.sum((err - m) * p):.2e} (siempre 0)")


# --- Lección 2: la distribución normal ---------------------------------------
titulo("Lección 2: probabilidades de la normal")
for k in (1, 2, 3):
    print(f"P(mu - {k} sigma < X < mu + {k} sigma) = erf({k}/sqrt2) = {math.erf(k / math.sqrt(2)):.4f}")
print(f"P(mu < X < mu + sigma) = erf(1/sqrt2)/2 = {math.erf(1 / math.sqrt(2)) / 2:.4f}")
x = rng.normal(100, 15, 200_000)
print(f"Monte Carlo con mu = 100, sigma = 15: P(100 < X < 115) = {np.mean((x > 100) & (x < 115)):.4f}")
print(f"  media muestral = {x.mean():.2f}   varianza muestral = {x.var():.1f} (debe ser 225)")


# --- Lección 3: covarianza ---------------------------------------------------
titulo("Lección 3: covarianza con las tres franjas (sigma_x = 15)")
xs = rng.normal(0, 15, 400_000)
franja = rng.uniform(0, 20, xs.size)             # y uniforme en una franja de ancho 20
for nombre, ys in (("V:        |x| <= y <= |x|+20", np.abs(xs) + franja),
                   ("diagonal: x <= y <= x+20", xs + franja),
                   ("inversa: -x <= y <= -x+20", -xs + franja)):
    print(f"{nombre:<30} Cov = {np.cov(xs, ys)[0, 1]:7.1f}")

titulo("Lección 3: matrices de covarianza de la diap. 5")
for R in ([[1, 0], [0, 3]], [[1, 1.5], [1.5, 3]], [[1, -1.5], [-1.5, 3]]):
    R = np.array(R, float)
    rho = R[0, 1] / math.sqrt(R[0, 0] * R[1, 1])
    lam = np.linalg.eigvalsh(R)
    print(f"R = {R.tolist()}  rho = {rho:+.3f}  autovalores = {np.round(lam, 3)}  semiejes 1 sigma = {np.round(np.sqrt(lam), 3)}")
print(f"P(dentro de la elipse de 1 sigma, 2D) = 1 - e^(-1/2) = {1 - math.exp(-0.5):.4f}")
print(f"P(dentro de la elipse de 2 sigma, 2D) = 1 - e^(-2)   = {1 - math.exp(-2):.4f}")


# --- Lección 4: funciones de variables aleatorias ----------------------------
titulo("Lección 4: y = a x + b")
a, b, mx, sx = 2.0, 1.0, 3.0, 0.5
y = a * rng.normal(mx, sx, 200_000) + b
print(f"teoría: mu_y = {a * mx + b}, sigma_y^2 = {a**2 * sx**2}   muestras: {y.mean():.3f}, {y.var():.3f}")

titulo("Lección 4: dron con velocidad constante, A = [[1, dt], [0, 1]]")
dt = 1.0
A = np.array([[1, dt], [0, 1]])
Sx = np.diag([1.0, 0.25])                        # posición (m^2) y velocidad ((m/s)^2), independientes
Sy = A @ Sx @ A.T
print(f"Sigma_y = A Sigma_x A^T = {Sy.tolist()}   rho = {Sy[0, 1] / math.sqrt(Sy[0, 0] * Sy[1, 1]):.3f}")
muestras = rng.multivariate_normal([0, 0], Sx, 200_000) @ A.T
print(f"covarianza muestral = {np.round(np.cov(muestras.T), 3).tolist()}")

titulo("Lección 4: ejemplo de la diap. 9 (predicción sin ruido)")
mu, S, B, u = np.array([1.0, 1.0]), np.eye(2), 5 * np.eye(2), np.array([1.0, 1.0])
print(f"A mu + B u = {(np.eye(2) @ mu + B @ u).tolist()}   A Sigma A^T = {(S).tolist()}")


# --- Lección 5: deducción de la gaussiana multivariada -----------------------
titulo("Lección 5: Sigma = L L^T y x = mu + L z")
Sigma = np.array([[1.0, 1.5], [1.5, 3.0]])
L = np.linalg.cholesky(Sigma)
print(f"L = {np.round(L, 4).tolist()}   L L^T = {(L @ L.T).tolist()}")
print(f"det Sigma = {np.linalg.det(Sigma):.4f}   |det L| = {abs(np.linalg.det(L)):.4f} = sqrt(det Sigma) = {math.sqrt(np.linalg.det(Sigma)):.4f}")
print(f"Sigma^-1 = {np.round(np.linalg.inv(Sigma), 4).tolist()}")


def gauss_formula(x, mu, Sigma):
    d = x - mu
    return math.exp(-0.5 * d @ np.linalg.solve(Sigma, d)) / math.sqrt(np.linalg.det(2 * math.pi * Sigma))


def gauss_cambio_variable(x, mu, L):
    z = np.linalg.solve(L, x - mu)                 # z = L^-1 (x - mu)
    pz = math.exp(-0.5 * z @ z) / (2 * math.pi) ** (len(z) / 2)
    return pz / abs(np.linalg.det(L))              # p(x) = p_z(z) / |det L|


xp = np.array([1.0, 2.0])
print(f"p(x = [1, 2]) con la fórmula = {gauss_formula(xp, np.zeros(2), Sigma):.5f}")
print(f"p(x = [1, 2]) por cambio de variable = {gauss_cambio_variable(xp, np.zeros(2), L):.5f}")
