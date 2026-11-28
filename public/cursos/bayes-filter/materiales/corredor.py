"""Filtro de Bayes discreto (filtro de histograma) para un dron en un corredor.

Curso: Filtro de Bayes, Mel Sensei.
Ejecutar:  python corredor.py
Requiere:  numpy  (matplotlib es opcional, solo para la gráfica)
"""
import numpy as np

# --- Mundo -----------------------------------------------------------------
N = 20                       # celdas del corredor
PUERTAS = [2, 7, 15]         # celdas con puerta

# --- Modelo del sensor: p(z | x) ---------------------------------------------
P_ACIERTO = 0.6              # p(ver puerta | hay puerta)
P_FALSA = 0.2                # p(ver puerta | no hay puerta)

# --- Modelo de movimiento: p(x_t | u_t, x_{t-1}) ------------------------------
NUCLEO = np.array([0.1, 0.8, 0.1])   # quedarse corto, exacto, pasarse


def normalizar(p):
    return p / p.sum()


def verosimilitud(z):
    """p(z | x) para cada celda. z = 'puerta' o 'pared'."""
    p_puerta = np.full(N, P_FALSA)
    p_puerta[PUERTAS] = P_ACIERTO
    return p_puerta if z == "puerta" else 1.0 - p_puerta


def actualizar(bel, z):
    """Paso de actualización: bel(x) = eta * p(z|x) * bel_barra(x)."""
    return normalizar(verosimilitud(z) * bel)


def predecir(bel, u):
    """Paso de predicción: desplazar u celdas y difuminar con el núcleo.

    Las hipótesis que saldrían del corredor se descartan
    (sabemos que el dron sigue dentro) y luego se renormaliza.
    """
    desplazada = np.zeros(N)
    desplazada[u:] = bel[:N - u]
    difuminada = np.convolve(desplazada, NUCLEO, mode="same")
    return normalizar(difuminada)


def mostrar(nombre, bel):
    mejor = int(np.argmax(bel))
    print(f"{nombre:<24} celda más probable = {mejor:2d}  bel = {bel[mejor]:.3f}")


if __name__ == "__main__":
    bel = np.full(N, 1.0 / N)                 # 1) creencia inicial uniforme
    mostrar("Inicio", bel)

    bel = actualizar(bel, "puerta")           # 2) el sensor ve una puerta
    mostrar("Actualizar (puerta)", bel)

    bel = predecir(bel, 5)                    # 3) el dron avanza 5 celdas
    mostrar("Predecir (+5)", bel)

    bel = actualizar(bel, "puerta")           # 4) vuelve a ver una puerta
    mostrar("Actualizar (puerta)", bel)

    print("\nCreencia final por celda:")
    print(np.round(bel, 3))

    try:
        import matplotlib.pyplot as plt
        plt.bar(range(N), bel, color="#58c4dd")
        plt.scatter(PUERTAS, [0] * len(PUERTAS), marker="s", color="#ffd700", zorder=3, label="puertas")
        plt.xlabel("celda")
        plt.ylabel("bel(x)")
        plt.title("Creencia tras dos actualizaciones y una predicción")
        plt.legend()
        plt.show()
    except ImportError:
        print("(Instala matplotlib para ver la gráfica.)")
