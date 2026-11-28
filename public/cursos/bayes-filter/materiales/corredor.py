"""Filtro de Bayes discreto (filtro de histograma) para un dron en un corredor circular.

Curso: Filtro de Bayes, Mel Sensei.
Ejecutar:  python corredor.py
Requiere:  numpy  (matplotlib es opcional, solo para la gráfica)

Notación (igual que en las lecciones):
    x_k   estado: celda donde está el dron en el instante t_k
    u_k   control: orden de movimiento aplicada entre t_{k-1} y t_k
    z_k   medición: lo que ve la cámara en t_k ("puerta" o "pared")
"""
import numpy as np

# --- Mundo -----------------------------------------------------------------
N = 20                       # celdas del corredor (0..19); después de la 19 viene la 0
PUERTAS = [2, 7, 15]         # celdas con puerta

# --- Probabilidad de medición: p(z_k | x_k) ----------------------------------
P_ACIERTO = 0.6              # p(z = puerta | hay puerta)
P_FALSA = 0.2                # p(z = puerta | hay pared)

# --- Probabilidad de transición: p(x_k | u_k, x_{k-1}) -----------------------
# u = 0 ("quieto"): el dron se queda en su celda con probabilidad 1.
# u > 0: avanza u-1, u o u+1 celdas con estas probabilidades.
NUCLEO = {-1: 0.1, 0: 0.8, +1: 0.1}  # quedarse corto, exacto, pasarse


def prob_medicion(z):
    """p(z | x) para cada celda x. z = 'puerta' o 'pared'."""
    p_puerta = np.full(N, P_FALSA)
    p_puerta[PUERTAS] = P_ACIERTO
    return p_puerta if z == "puerta" else 1.0 - p_puerta


def predecir(bel, u):
    """Predicción: bel_barra(x_k) = sum_{x_{k-1}} p(x_k | u_k, x_{k-1}) bel(x_{k-1})."""
    if u == 0:
        return bel.copy()
    # np.roll desplaza de forma circular: lo que sale por la celda 19 entra por la 0
    return sum(p * np.roll(bel, u + d) for d, p in NUCLEO.items())


def corregir(bel_barra, z):
    """Corrección: bel(x_k) = eta * p(z_k | x_k) * bel_barra(x_k)."""
    sin_normalizar = prob_medicion(z) * bel_barra
    eta = 1.0 / sin_normalizar.sum()
    return eta * sin_normalizar


def filtro_bayes(bel, u, z):
    """Una iteración del filtro de Bayes recursivo."""
    bel_barra = predecir(bel, u)
    return bel_barra, corregir(bel_barra, z)


def mostrar(nombre, bel):
    mejor = int(np.argmax(bel))
    print(f"{nombre:<28} celda más probable = {mejor:2d}  valor = {bel[mejor]:.3f}  suma = {bel.sum():.3f}")


if __name__ == "__main__":
    bel = np.full(N, 1.0 / N)                       # k = 0: creencia inicial uniforme
    mostrar("k=0  bel(x0)", bel)

    bel_barra, bel = filtro_bayes(bel, 0, "puerta")  # k = 1: quieto, ve una puerta
    mostrar("k=1  predicción (quieto)", bel_barra)
    mostrar("k=1  creencia (puerta)", bel)

    bel_barra, bel = filtro_bayes(bel, 5, "puerta")  # k = 2: avanza 5, ve una puerta
    mostrar("k=2  predicción (u=+5)", bel_barra)
    mostrar("k=2  creencia (puerta)", bel)

    print("\nCreencia final por celda:")
    print(np.round(bel, 3))

    try:
        import matplotlib.pyplot as plt
        plt.bar(range(N), bel, color="#58c4dd")
        plt.scatter(PUERTAS, [0] * len(PUERTAS), marker="s", color="#ffd700", zorder=3, label="puertas")
        plt.xlabel("celda")
        plt.ylabel("bel(x_2)")
        plt.title("Creencia después de dos iteraciones del filtro")
        plt.legend()
        plt.show()
    except ImportError:
        print("(Instala matplotlib para ver la gráfica.)")
