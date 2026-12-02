"""Los números y las figuras del curso «Procesamiento digital de imágenes: contar peces sin IA».

Curso: Mel Sensei. Cada lección añade su parte; todos los números del sitio salen de aquí.

Datos: FCDataZJU (Zhou, Jialong, 2022, figshare, https://doi.org/10.6084/m9.figshare.21601548.v2),
licencia CC BY 4.0. No se incluye: descarga FCDataZJU.zip, descomprímelo e indica la carpeta
FCDataZJU con --datos o con la variable de entorno FCDATAZJU.

Ejecutar:   python escena.py --datos ruta/a/FCDataZJU
Figuras:    python escena.py --datos ruta/a/FCDataZJU --figuras carpeta_de_salida
Requiere:   numpy, opencv-python (matplotlib solo para --figuras)
"""
import argparse
import os
from pathlib import Path

import cv2
import numpy as np

# --- El ejemplo común --------------------------------------------------------
VIDEO = "MicropterusSalmoides/200/videos/m4.mp4"   # lubina, 200 peces
CUADRO = 300                                       # cuadro con cuatro peces a la vista
# Parámetros del contador (perfiles canal_fcdatazju y pez_lubina)
ROI_X0, ROI_Y0, ROI_DER, ROI_INF = 66, 36, 0, 0
FONDO_CUADROS = 60
# Detección automática de la ROI (fishcounter/core/roi.py)
OSCURO, MIN_PX, HOLGURA = 0.25, 30, 8


def titulo(t):
    print(f"\n=== {t} ===")


def leer_cuadro(cap, k):
    cap.set(cv2.CAP_PROP_POS_FRAMES, k)
    ok, f = cap.read()
    if not ok:
        raise SystemExit(f"No se pudo leer el cuadro {k}")
    return f


def fondo_mediana(cap, total, n):
    """Mediana temporal de n cuadros repartidos en todo el video (como estimar_fondo del contador)."""
    idx = np.linspace(0, total - 1, n).astype(int)
    grises = [cv2.cvtColor(leer_cuadro(cap, int(k)), cv2.COLOR_BGR2GRAY) for k in idx]
    return np.median(np.stack(grises), axis=0)


def tramo_mas_largo(bueno):
    """[a, b) del tramo más largo de valores True."""
    b = np.concatenate([[0], bueno.astype(np.int8), [0]])
    d = np.diff(b)
    ini, fin = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    i = int(np.argmax(fin - ini))
    return int(ini[i]), int(fin[i])


def roi_automatica(fondo):
    """Versión didáctica de fishcounter/core/roi.py: márgenes sin estructuras oscuras."""
    H, W = fondo.shape
    ref = float(np.percentile(fondo, 90))           # gris de la zona bien iluminada
    oscuro = fondo < OSCURO * ref                    # 1) píxeles oscuros
    rieles = oscuro.mean(axis=1) > 0.5               # filas oscuras de lado a lado (no cuentan)
    x0, x1 = tramo_mas_largo(oscuro[~rieles].sum(axis=0) < MIN_PX)   # 2-3) columnas limpias
    y0, y1 = tramo_mas_largo(oscuro[:, x0:x1].sum(axis=1) < MIN_PX)  # 3) filas limpias
    x0, y0 = (x0 + HOLGURA if x0 > 0 else 0), (y0 + HOLGURA if y0 > 0 else 0)   # 4) holgura
    x1, y1 = (x1 - HOLGURA if x1 < W else W), (y1 - HOLGURA if y1 < H else H)
    return dict(ref=ref, umbral=OSCURO * ref, tramo=(x0 - HOLGURA if x0 else 0), x0=x0, y0=y0,
                der=W - x1, inf=H - y1)


def leccion1(cap, total, figuras):
    titulo("Lección 1: el video y el cuadro")
    bgr = leer_cuadro(cap, CUADRO)
    H, W, C = bgr.shape
    cc = int(cap.get(cv2.CAP_PROP_FOURCC))
    print(f"video {VIDEO}: {total} cuadros, {cap.get(cv2.CAP_PROP_FPS):.0f} cuadros/s según el archivo, "
          f"códec {bytes([(cc >> 8 * i) & 255 for i in range(4)]).decode(errors='replace')}")
    print(f"cuadro {CUADRO}: forma = {bgr.shape}  tipo = {bgr.dtype}  "
          f"valores = {H * W * C:,} ({H * W:,} píxeles × {C} canales)")

    titulo("Lección 1: luminancia")
    gris = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    # Un píxel de fondo (centro de la imagen) y uno de pez (en el centro del pez aislado)
    roi = gris[ROI_Y0:H - ROI_INF, ROI_X0:W - ROI_DER]
    n, lab, st, cen = cv2.connectedComponentsWithStats((roi < 146).astype(np.uint8), connectivity=4)
    h, w = roi.shape
    libres = [i for i in range(1, n) if 300 < st[i, 4] < 20000                 # tamaño de un pez
              and st[i, 0] > 0 and st[i, 1] > 0 and st[i, 0] + st[i, 2] < w and st[i, 1] + st[i, 3] < h]
    aislado = min(libres, key=lambda i: cen[i][1])           # el pez libre más alto de la imagen
    ys, xs = np.nonzero(lab == aislado)
    j = int(np.argmin(np.hypot(xs - cen[aislado][0], ys - cen[aislado][1])))   # el más cercano al centro
    pez = (int(xs[j]) + ROI_X0, int(ys[j]) + ROI_Y0)
    fondo_px = (640, 360)
    for nombre, (x, y) in (("fondo", fondo_px), ("pez", pez)):
        b, g, r = (int(v) for v in bgr[y, x])
        Y = 0.299 * r + 0.587 * g + 0.114 * b
        print(f"{nombre:5}: (x, y) = ({x}, {y})  BGR = ({b}, {g}, {r})  "
              f"0.299·{r} + 0.587·{g} + 0.114·{b} = {Y:.2f} → {round(Y)}  OpenCV = {gris[y, x]}")
    borde = pez
    while gris[borde[1], borde[0]] < 146:          # sube por la columna hasta salir del pez
        borde = (borde[0], borde[1] - 1)
    print(f"borde superior del pez en la columna {pez[0]}: y = {borde[1]} (gris {gris[borde[1], borde[0]]}), "
          f"y = {borde[1] + 1} (gris {gris[borde[1] + 1, borde[0]]})")
    media = (bgr.astype(float).mean(axis=2))[pez[1], pez[0]]
    print(f"promedio simple (B+G+R)/3 del píxel de pez = {media:.2f}")
    Y_np = np.rint(bgr[..., ::-1].astype(float) @ [0.299, 0.587, 0.114])
    dif = np.abs(Y_np - gris)
    print(f"fórmula en NumPy vs cv2.cvtColor en todo el cuadro: iguales en {np.mean(dif == 0):.2%}, "
          f"diferencia máxima {dif.max():.0f}")

    titulo("Lección 1: ejercicios y autoevaluación")
    for b_, g_, r_ in ((0, 255, 0), (0, 0, 255), (255, 0, 0)):
        print(f"BGR = ({b_}, {g_}, {r_}) → Y = {0.299 * r_ + 0.587 * g_ + 0.114 * b_:.3f} → "
              f"{cv2.cvtColor(np.uint8([[[b_, g_, r_]]]), cv2.COLOR_BGR2GRAY)[0, 0]}")
    for y in (borde[1], borde[1] + 1):
        b_, g_, r_ = (int(v) for v in bgr[y, borde[0]])
        print(f"ejercicio 1: (x, y) = ({borde[0]}, {y})  BGR = ({b_}, {g_}, {r_})  "
              f"Y = {0.299 * r_ + 0.587 * g_ + 0.114 * b_:.2f} → {gris[y, borde[0]]}")
    x4, y4 = borde[0] - 3, borde[1] - 1
    m4 = gris[y4:y4 + 4, x4:x4 + 4]
    print(f"ejercicio 3: gris[{y4}:{y4 + 4}, {x4}:{x4 + 4}] =\n{m4}")
    vals, cuentas = np.unique(m4, return_counts=True)
    print("  histograma (valor: cuenta):", dict(zip(vals.tolist(), cuentas.tolist())))
    print(f"  < 146: {int((m4 < 146).sum())} de {m4.size}   media = {m4.mean():.2f}   mediana = {np.median(m4):.1f}")

    titulo("Lección 1: histograma")
    h_total = np.bincount(gris.ravel(), minlength=256)
    h_roi = np.bincount(roi.ravel(), minlength=256)
    assert np.array_equal(h_total, cv2.calcHist([gris], [0], None, [256], [0, 256]).ravel())
    for nombre, h, img in (("cuadro completo", h_total, gris), ("ROI", h_roi, roi)):
        oscuros = int(h[:146].sum())
        print(f"{nombre:15}: {img.size:,} píxeles  moda = {int(np.argmax(h))}  "
              f"mediana = {np.median(img):.0f}  < 146: {oscuros:,} ({oscuros / img.size:.2%})  "
              f"< 100: {int(h[:100].sum()):,}")

    titulo("Lección 1: ROI del perfil")
    alto, ancho = roi.shape
    print(f"márgenes: izq {ROI_X0}, arriba {ROI_Y0}, der {ROI_DER}, abajo {ROI_INF}  →  "
          f"gris[{ROI_Y0}:{H - ROI_INF}, {ROI_X0}:{W - ROI_DER}]  ancho = {ancho}  alto = {alto}  "
          f"({roi.size / gris.size:.1%} del cuadro)")
    fx, fy = 1280 / ancho, 720 / alto
    print(f"fx = 1280 / {ancho} = {fx:.4f}   fy = 720 / {alto} = {fy:.4f}")
    xr, yr = pez[0] - ROI_X0, pez[1] - ROI_Y0
    print(f"píxel de pez: cuadro ({pez[0]}, {pez[1]}) → ROI ({xr}, {yr}) → normalizado "
          f"({xr * fx:.1f}, {yr * fy:.1f})")
    # Canal de la Raspberry Pi 5 (perfil canal_pi5): 720×1280 tras girar 90°
    w5, h5 = 720 - 15 - 31, 1280 - 81 - 127
    print(f"canal pi5 (720×1280, márgenes 15, 81, 31, 127): ROI {w5}×{h5}  "
          f"fx = 1280/{w5} = {1280 / w5:.3f}   fy = 720/{h5} = {720 / h5:.3f}")

    titulo("Lección 1: fondo y ROI automática")
    fondo = fondo_mediana(cap, total, FONDO_CUADROS)
    col = fondo[100:600].mean(axis=0)
    fil = fondo[:, 200:1100].mean(axis=1)
    print("media por columna (filas 100-599), x = 0, 10, …, 90:", np.round(col[:100:10]).astype(int).tolist())
    print("media por fila (columnas 200-1099), y = 0, 5, …, 45:", np.round(fil[:50:5]).astype(int).tolist())
    a = roi_automatica(fondo)
    print(f"percentil 90 del fondo = {a['ref']:.1f}  →  oscuro si < {OSCURO} × {a['ref']:.1f} = {a['umbral']:.1f}")
    print(f"columnas sin estructura desde x = {a['tramo']} (la última con estructura es x = {a['tramo'] - 1})")
    print(f"ROI automática: izq {a['x0']}, arriba {a['y0']}, der {a['der']}, abajo {a['inf']}")

    if figuras:
        figuras_leccion1(figuras, bgr, gris, roi, h_total, h_roi, pez, borde, fondo, col, fil, a)


# --- Figuras -----------------------------------------------------------------
TINTA, SUAVE, ACENTO, ORO, LINEA = "#1c1c2e", "#565a6e", "#1b7f9e", "#8a6a00", "#d8dbe6"
CREDITO = "Cuadro 300 del video m4 de FCDataZJU (Zhou, 2022), CC BY 4.0"


def estilo(plt):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": SUAVE,
        "axes.labelcolor": TINTA, "xtick.color": SUAVE, "ytick.color": SUAVE,
        "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 150,
        "figure.facecolor": "white", "axes.facecolor": "white",
    })


def figuras_leccion1(carpeta, bgr, gris, roi, h_total, h_roi, pez, borde, fondo, col, fil, a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    estilo(plt)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    H, W = gris.shape

    # 1) El cuadro con sus ejes y la ROI
    fig, ax = plt.subplots(figsize=(9.6, 5.9))
    ax.imshow(bgr[..., ::-1])
    ax.add_patch(Rectangle((ROI_X0 - .5, ROI_Y0 - .5), W - ROI_X0 - ROI_DER, H - ROI_Y0 - ROI_INF,
                           fill=False, ec=ORO, lw=2.2, ls="--"))
    ax.text(ROI_X0 + 14, ROI_Y0 + 40, "ROI", color=ORO, fontsize=13, weight="bold")
    ax.annotate("", xy=(260, 0), xytext=(0, 0), annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color=ACENTO, lw=2.5))
    ax.annotate("", xy=(0, 200), xytext=(0, 0), annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color=ACENTO, lw=2.5))
    caja = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9)
    ax.text(275, 8, "x (columna)", color=ACENTO, fontsize=12, weight="bold", va="center", bbox=caja)
    ax.text(10, 228, "y (fila)", color=ACENTO, fontsize=12, weight="bold", bbox=caja)
    ax.plot(*pez, "o", ms=11, mfc="none", mec="#b83a25", mew=2)
    ax.annotate(f"({pez[0]}, {pez[1]})", pez, xytext=(pez[0] - 250, pez[1] + 120), color="#b83a25",
                fontsize=12, weight="bold", arrowprops=dict(arrowstyle="-", color="#b83a25", lw=1.5))
    ax.set_xticks([0, 320, 640, 960, 1279])
    ax.set_yticks([0, 180, 360, 540, 719])
    ax.tick_params(labelsize=10)
    fig.tight_layout()
    fig.savefig(carpeta / "cuadro-ejes.png")
    plt.close(fig)

    # 2) Zoom con los valores de gris en un recorte de 10 × 10 sobre el borde superior del pez
    n = 10
    x0, y0 = borde[0] - 5, borde[1] - 4
    rec = gris[y0:y0 + n, x0:x0 + n]
    fig, ax = plt.subplots(figsize=(7.2, 7.2))
    ax.imshow(rec, cmap="gray", vmin=0, vmax=255)
    for yy in range(n):
        for xx in range(n):
            v = int(rec[yy, xx])
            ax.text(xx, yy, str(v), ha="center", va="center", fontsize=10.5,
                    color="white" if v < 128 else TINTA)
    ax.set_xticks(range(n), [str(x0 + i) for i in range(n)], rotation=90, fontsize=9)
    ax.set_yticks(range(n), [str(y0 + i) for i in range(n)], fontsize=9)
    ax.set_xlabel("x (columna)")
    ax.set_ylabel("y (fila)")
    ax.xaxis.set_label_position("top")
    ax.xaxis.tick_top()
    ax.spines[:].set_visible(False)
    ax.add_patch(Rectangle((borde[0] - x0 - .5, borde[1] - y0 - .5), 1, 1, fill=False, ec=ORO, lw=2.5))
    fig.tight_layout()
    fig.savefig(carpeta / "zoom-valores.png")
    plt.close(fig)

    # 3) Histograma: cuadro completo frente a la ROI, en grupos de 4 niveles (escala logarítmica).
    # El video viene en YUV: al pasarlo a BGR algunos niveles de gris nunca aparecen, y el
    # histograma de 256 barras sale «en peine». Agrupar de 4 en 4 lo suaviza.
    fig, ax = plt.subplots(figsize=(9, 4.4))
    v = np.arange(0, 256, 4) + 1.5
    t4, r4 = h_total.reshape(64, 4).sum(1), h_roi.reshape(64, 4).sum(1)
    ax.fill_between(v, t4, step="mid", color=LINEA, label="cuadro completo")
    ax.step(v, t4, where="mid", color=SUAVE, lw=1)
    ax.step(v, r4, where="mid", color=ACENTO, lw=2, label="solo la ROI")
    ax.axvline(146, color=ORO, ls="--", lw=1.6)
    ax.text(143, 4e5, "146", color=ORO, ha="right", fontsize=11, weight="bold")
    ax.set_yscale("log")
    ax.set_xlim(0, 255)
    ax.set_ylim(0.8, 1e6)
    ax.set_xlabel("nivel de gris")
    ax.set_ylabel("píxeles por grupo de 4 niveles")
    ax.grid(axis="y", color=LINEA, lw=.6)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(carpeta / "histograma.png")
    plt.close(fig)

    # 4) Perfiles del fondo: dónde termina la pared
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.9))
    for ax, perfil, lim, marca, auto, eje in ((axs[0], col, 160, ROI_X0, a["x0"], "x (columna)"),
                                              (axs[1], fil, 100, ROI_Y0, a["y0"], "y (fila)")):
        ax.plot(np.arange(lim), perfil[:lim], color=ACENTO, lw=2)
        ax.axhline(a["umbral"], color=SUAVE, ls=":", lw=1.4)
        ax.axvline(marca, color=ORO, ls="--", lw=1.8)
        ax.text(marca + 2, 20, f"perfil: {marca}", color=ORO, fontsize=10, weight="bold")
        if auto != marca:
            ax.axvline(auto, color="#b83a25", ls="-.", lw=1.6)
            ax.text(auto + 2, 236, f"automática: {auto}", color="#b83a25", fontsize=10, weight="bold")
        ax.set_ylim(0, 255)
        ax.set_xlabel(eje)
        ax.grid(color=LINEA, lw=.6)
    axs[0].text(158, a["umbral"] + 5, f"{a['umbral']:.0f} (oscuro)", color=SUAVE, fontsize=9, ha="right")
    axs[0].set_ylabel("gris medio del fondo")
    axs[0].set_title("media de cada columna", fontsize=11, color=TINTA)
    axs[1].set_title("media de cada fila", fontsize=11, color=TINTA)
    fig.tight_layout()
    fig.savefig(carpeta / "perfiles-fondo.png")
    plt.close(fig)
    # 5) Portada provisional del curso: el cuadro dentro de la ROI, de vuelta a 16:9
    portada = cv2.resize(bgr[ROI_Y0:H - ROI_INF, ROI_X0:W - ROI_DER], (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(carpeta / "portada.png"), portada)
    print(f"\nFiguras guardadas en {carpeta}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", default=os.environ.get("FCDATAZJU", "FCDataZJU"),
                    help="carpeta FCDataZJU descomprimida")
    ap.add_argument("--figuras", help="carpeta donde guardar las figuras (opcional)")
    args = ap.parse_args()
    ruta = Path(args.datos) / VIDEO
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Descarga FCDataZJU de "
                         "https://doi.org/10.6084/m9.figshare.21601548.v2 e indica la carpeta con --datos.")
    cap = cv2.VideoCapture(str(ruta))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"OpenCV {cv2.__version__}, NumPy {np.__version__}")
    leccion1(cap, total, args.figuras)


if __name__ == "__main__":
    main()
