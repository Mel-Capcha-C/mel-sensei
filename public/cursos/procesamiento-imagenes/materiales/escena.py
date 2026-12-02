"""Los números y las figuras del curso «Procesamiento digital de imágenes: contar peces sin IA».

Curso: Mel Sensei. Cada lección añade su parte; todos los números del sitio salen de aquí.

Datos: FCDataZJU (Zhou, Jialong, 2022, figshare, https://doi.org/10.6084/m9.figshare.21601548.v2),
licencia CC BY 4.0. No se incluye: descarga FCDataZJU.zip, descomprímelo e indica la carpeta
FCDataZJU con --datos o con la variable de entorno FCDATAZJU.

Ejecutar:   python escena.py --datos ruta/a/FCDataZJU
Figuras:    python escena.py --datos ruta/a/FCDataZJU --figuras carpeta_de_salida --web carpeta_web
Lección 13: añade --experimentos para los experimentos con contador_didactico.py (unos minutos más)
Requiere:   numpy, opencv-python, scipy (lección 10) y matplotlib (solo para --figuras)
"""
import argparse
import json
import math
import os
from collections import deque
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


def muestras_fondo(cap, total, n):
    """Los n cuadros en gris, repartidos en todo el video, con los que se estima el fondo."""
    idx = np.linspace(0, total - 1, n).astype(int)
    return idx, np.stack([cv2.cvtColor(leer_cuadro(cap, int(k)), cv2.COLOR_BGR2GRAY) for k in idx])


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
    idx, muestras = muestras_fondo(cap, total, FONDO_CUADROS)
    fondo = np.median(muestras, axis=0)        # mediana temporal (lección 2)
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
    return dict(bgr=bgr, gris=gris, roi=roi, pez=pez, idx=idx, muestras=muestras, fondo=fondo)


# --- Lección 2: campo plano ---------------------------------------------------
NIVEL = 200.0                     # gris al que se lleva el fondo (canal_fcdatazju)
UMBRAL = 146                      # umbral del pez (pez_lubina): se usa aquí solo como adelanto


def recorte(img):
    H, W = img.shape[:2]
    return img[ROI_Y0:H - ROI_INF, ROI_X0:W - ROI_DER]


def campo_plano(roi, fondo_roi, nivel=NIVEL):
    """Corrección de campo plano del contador: trunc(min(roi · nivel / max(fondo, 1), 255))."""
    ganancia = nivel / np.maximum(fondo_roi, 1.0)
    return np.minimum(roi * ganancia, 255).astype(np.uint8), ganancia   # astype trunca


def leccion2(d, figuras):
    roi, pez = d["roi"], d["pez"]
    muestras = np.stack([recorte(m) for m in d["muestras"]]).astype(np.float32)
    F = np.median(muestras, axis=0)                     # fondo de la ROI
    h, w = F.shape
    xp, yp = pez[0] - ROI_X0, pez[1] - ROI_Y0

    titulo("Lección 2: el fondo no es parejo")
    print(f"cuadros usados: {len(d['idx'])}, de {d['idx'][0]} a {d['idx'][-1]} "
          f"(cada {d['idx'][1] - d['idx'][0]}-{d['idx'][2] - d['idx'][1]} cuadros)")
    esquinas = {"sup. izq.": (0, 0), "sup. der.": (w - 1, 0), "inf. izq.": (0, h - 1), "inf. der.": (w - 1, h - 1)}
    print(f"fondo F en el centro de la ROI ({w // 2}, {h // 2}) = {F[h // 2, w // 2]:.0f}")
    for n, (x, y) in esquinas.items():
        print(f"  esquina {n} ({x}, {y}): F = {F[y, x]:.0f}")
    print(f"F mínimo = {F.min():.0f}  máximo = {F.max():.0f}  percentil 1 = {np.percentile(F, 1):.0f}")
    print(f"píxeles del fondo VACÍO más oscuros que {UMBRAL}: {(F < UMBRAL).sum():,} ({(F < UMBRAL).mean():.2%})")

    titulo("Lección 2: mediana frente a media")
    pez_en = muestras < F - 60                            # muestras claramente más oscuras que el fondo
    n_pez = pez_en.sum(axis=0)
    print("muestras con pez por píxel (0, 1, 2, …):", np.bincount(n_pez.ravel()).tolist())
    ys, xs = np.unravel_index(np.argmax(n_pez), n_pez.shape)
    serie = muestras[:, ys, xs]
    print(f"píxel con más muestras de pez: ROI ({xs}, {ys}) = cuadro ({xs + ROI_X0}, {ys + ROI_Y0})")
    print(f"  60 muestras: {serie.astype(int).tolist()}")
    print(f"  con pez: {sorted(serie[pez_en[:, ys, xs]].astype(int).tolist())}")
    print(f"  mediana = {np.median(serie):.1f}   media = {serie.mean():.2f}   "
          f"media sin las de pez = {serie[~pez_en[:, ys, xs]].mean():.2f}")
    media = muestras.mean(axis=0)
    print(f"en toda la ROI: media − mediana entre {np.min(media - F):.2f} y {np.max(media - F):.2f}")
    toy = np.array([226, 224, 90, 227, 225, 88, 226, 95, 225])
    toy2 = np.array([226, 92, 90, 227, 87, 88, 226, 95, 225])
    for t in (toy, toy2):
        print(f"ejercicio: {t.tolist()}  ordenados {sorted(t.tolist())}  mediana = {np.median(t):.0f}  "
              f"media = {t.mean():.2f}")

    titulo("Lección 2: ganancia y corrección")
    plano, G = campo_plano(roi, F)
    for nombre, (x, y) in [("centro", (w // 2, h // 2))] + list(esquinas.items()) + [("pez", (xp, yp))]:
        print(f"{nombre:9} ROI ({x:4}, {y:3}): f = {roi[y, x]:3}  F = {F[y, x]:5.1f}  "
              f"ganancia = 200/{F[y, x]:.1f} = {G[y, x]:.4f}  f·g = {roi[y, x] * G[y, x]:7.2f} → {plano[y, x]}")
    t = roi[yp, xp] / F[yp, xp]
    print(f"transmitancia del pez en ({xp}, {yp}): {roi[yp, xp]}/{F[yp, xp]:.0f} = {t:.3f}  → ×200 = {200 * t:.2f}")
    for Fx in (226, 100):
        print(f"  mismo pez (t = {t:.3f}) sobre fondo {Fx}: se ve {t * Fx:.1f}; restar da "
              f"{Fx - t * Fx:.1f} de diferencia; dividir y ×200 da {200 * t:.1f}")
    print(f"ganancia mínima = {G.min():.4f}  máxima = {G.max():.4f}")
    sat = roi * G > 255
    print(f"píxeles que pasarían de 255 (se recortan a 255): {sat.sum():,}; plano == 255: {(plano == 255).sum():,}")
    print(f"truncar o redondear: 87 · {G[yp, xp]:.4f} = {87 * G[yp, xp]:.2f} → trunc {int(87 * G[yp, xp])}, "
          f"redondeo {round(87 * G[yp, xp])}")

    print(f"ejercicio: f = 100 sobre F = 70: 100 · 200/70 = {100 * 200 / 70:.2f} → {min(int(100 * 200 / 70), 255)}")
    print(f"umbral relativo: {UMBRAL}/{NIVEL:.0f} = {UMBRAL / NIVEL:.2f}; t = 0.70 → {NIVEL * .7:.0f}, "
          f"t = 0.80 → {NIVEL * .8:.0f}")

    titulo("Lección 2: antes y después")
    for nombre, img in (("sin corregir", roi), ("campo plano", plano)):
        hh = np.bincount(img.ravel(), minlength=256)
        print(f"{nombre:13}: moda = {int(np.argmax(hh))}  mediana = {np.median(img):.0f}  "
              f"< {UMBRAL}: {(img < UMBRAL).sum():,} ({(img < UMBRAL).mean():.2%})")
    fondo_px = ~(roi < F - 40) & (F < UMBRAL)
    print(f"píxeles de fondo oscuro (F < {UMBRAL}) sin pez: {fondo_px.sum():,}; < {UMBRAL} antes: "
          f"{(roi[fondo_px] < UMBRAL).sum():,}  después: {(plano[fondo_px] < UMBRAL).sum():,}")
    print(f"desviación del fondo en la ROI (píxeles sin pez): antes {roi[~(roi < F - 40)].std():.1f}  "
          f"después {plano[~(roi < F - 40)].std():.1f}")

    if figuras:
        figuras_leccion2(figuras, roi, F, G, plano, serie, pez_en[:, ys, xs], d["idx"], (xs, ys))
    return dict(F=F, plano=plano)


# --- Lección 3: filtrado ------------------------------------------------------
GAUSS = 3                         # tamaño del núcleo gaussiano (canal_fcdatazju)
RECORTE3 = (slice(470, 570), slice(740, 900))    # cola de un pez en la ROI (filas, columnas)


def suavizar_numpy(img):
    """Núcleo [1 2 1; 2 4 2; 1 2 1]/16 con bordes reflejados como OpenCV (BORDER_REFLECT_101)."""
    K = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16
    P = np.pad(img.astype(float), 1, mode="reflect")          # reflect de NumPy = REFLECT_101
    h, w = img.shape
    acc = sum(K[i, j] * P[i:i + h, j:j + w] for i in range(3) for j in range(3))
    return np.floor(acc + 0.5).astype(np.uint8), acc         # OpenCV redondea las mitades hacia arriba


def manchas(binaria):
    n, _, st, _ = cv2.connectedComponentsWithStats(binaria.astype(np.uint8), connectivity=4)
    return st[1:, 4]


def leccion3(d2, roi, F, figuras):
    plano = d2["plano"]
    titulo("Lección 3: el núcleo gaussiano de OpenCV")
    k = cv2.getGaussianKernel(GAUSS, 0).ravel()
    print(f"cv2.getGaussianKernel({GAUSS}, 0) = {k.tolist()}  (núcleo fijo de OpenCV para tamaño ≤ 7 y σ = 0)")
    print(f"con σ = 0.8 muestreado sería {np.round(cv2.getGaussianKernel(GAUSS, 0.8).ravel(), 4).tolist()}")
    K2 = np.outer(k, k)
    print(f"núcleo 2D = k·kᵀ = \n{(K2 * 16).astype(int)} / 16   suma = {K2.sum():.0f}")
    var = float(np.sum(k * np.array([-1, 0, 1]) ** 2))
    print(f"varianza de [1/4, 1/2, 1/4] = {var}  → σ = {np.sqrt(var):.3f} px")

    titulo("Lección 3: un píxel a mano")
    s = cv2.GaussianBlur(plano, (GAUSS, GAUSS), 0)
    s_np, acc = suavizar_numpy(plano)
    print(f"NumPy frente a cv2.GaussianBlur: iguales en {np.mean(s_np == s):.2%} de los píxeles")
    print(f"con np.rint (redondeo a par) serían iguales en {np.mean(np.rint(acc) == s):.2%}")
    x, y = 874, 251                                  # borde superior del pez (cuadro (940, 287))
    v = plano[y - 1:y + 2, x - 1:x + 2].astype(int)
    print(f"vecindad 3×3 de plano en ROI ({x}, {y}):\n{v}")
    pesos = (K2 * 16).astype(int)
    print(f"suma ponderada = {int((v * pesos).sum())} / 16 = {(v * pesos).sum() / 16:.3f} → {s[y, x]}")
    filas = (v * np.array([1, 2, 1])).sum(axis=1) / 4
    print(f"separable: filas → {filas.tolist()}; columna → ({filas[0]} + 2·{filas[1]} + {filas[2]})/4 = "
          f"{(filas[0] + 2 * filas[1] + filas[2]) / 4:.3f}")
    print(f"multiplicaciones por píxel: 2D = 9, separable = 6; en la ROI: "
          f"{9 * plano.size:,} frente a {6 * plano.size:,}")

    titulo("Lección 3: el borde de la imagen")
    c = plano[:2, :2].astype(int)
    print(f"plano[0:2, 0:2] = {c.tolist()}")
    vec = c[np.ix_([1, 0, 1], [1, 0, 1])]
    print(f"vecindad reflejada de (0, 0):\n{vec}\n  suma = {(vec * pesos).sum()} / 16 = "
          f"{(vec * pesos).sum() / 16:.2f} → {s[0, 0]}")
    fila = [7, 5, 3, 1]
    print(f"REFLECT_101 de la fila {fila}: … {fila[2]}, {fila[1]} | {fila} | {fila[-2]}, {fila[-3]} …")

    titulo("Lección 3: efecto en la imagen")
    fondo = ~(roi < F - 40)
    print(f"desviación del fondo: plano {plano[fondo].std():.2f}  suavizado {s[fondo].std():.2f}")
    rng = np.random.default_rng(0)
    z = rng.normal(200, 2.9, (500, 500)).astype(np.float32)
    print(f"ruido independiente σ = {z.std():.2f} → suavizado {cv2.GaussianBlur(z, (3, 3), 0).std():.2f} "
          f"(teoría: × √(36/256) = × {np.sqrt(36 / 256):.3f})")
    for nombre, img in (("plano", plano), ("suavizado", s)):
        a = manchas(img < UMBRAL)
        print(f"{nombre:10}: < {UMBRAL}: {(img < UMBRAL).sum():,}  manchas: {len(a)}  "
              f"de menos de 10 px: {(a < 10).sum()}  peces (≥ 300 px): {sorted(a[a >= 300].tolist())}")
    r = RECORTE3
    for nombre, img in (("plano", plano), ("suavizado", s)):
        a = manchas(img[r] < UMBRAL)
        print(f"recorte de la cola ({nombre}): {len(a)} manchas, áreas {sorted(a.tolist())}")

    titulo("Lección 3: ejercicios")
    for m in ([[200, 200, 200], [200, 120, 200], [200, 200, 200]], [[200, 200, 200], [200, 200, 200], [80, 80, 80]]):
        m = np.array(m)
        f1 = (m * np.array([1, 2, 1])).sum(axis=1) / 4
        print(f"{m.tolist()}: una pasada {(m * pesos).sum()}/16 = {(m * pesos).sum() / 16:g}; "
              f"filas {f1.tolist()} → columna {(f1[0] + 2 * f1[1] + f1[2]) / 4:g}")
    fila = np.array([50, 60, 90, 120])
    ext = np.pad(fila, 2, mode="reflect")
    print(f"fila {fila.tolist()} → extendida {ext.tolist()}; primero {(ext[1] + 2 * ext[2] + ext[3]) / 4:g}, "
          f"último {(ext[-4] + 2 * ext[-3] + ext[-2]) / 4:g}")
    print("cv2 en 1D:", cv2.GaussianBlur(fila.reshape(1, -1).astype(np.uint8), (3, 1), 0).ravel().tolist())

    if figuras:
        figuras_leccion3(figuras, plano, s)
    return dict(suave=s)


# --- Lección 4: umbralización -------------------------------------------------
VACIO = 100                       # un cuadro sin peces (las etiquetas de m4 empiezan en el 208)


def preprocesar(gris_roi, F, factor=1.0):
    """Campo plano + suavizado, con la luz multiplicada por `factor` (simula otra exposición)."""
    plano, _ = campo_plano(gris_roi.astype(np.float32) * factor, F)
    return cv2.GaussianBlur(plano, (GAUSS, GAUSS), 0)


def otsu(hist):
    """Umbral de Otsu: el t que maximiza ω₀ω₁(μ₀ − μ₁)², con la clase 0 = niveles ≤ t (como OpenCV)."""
    p = hist / hist.sum()
    v = np.arange(len(hist))
    w0 = np.cumsum(p)
    m0 = np.cumsum(p * v)
    mt = m0[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mt * w0 - m0) ** 2 / (w0 * (1 - w0))        # = ω₀ω₁(μ₀ − μ₁)²
    sb = np.nan_to_num(sb)
    return int(np.argmax(sb)), sb


def leccion4(cap, d, d2, d3, figuras, web):
    s, F = d3["suave"], d2["F"]
    titulo("Lección 4: el umbral del contador")
    b_cv = cv2.threshold(s, UMBRAL - 1, 1, cv2.THRESH_BINARY_INV)[1]
    print(f"cv2.threshold(s, {UMBRAL - 1}, 1, THRESH_BINARY_INV) == (s < {UMBRAL}): {np.array_equal(b_cv, s < UMBRAL)}")
    h = np.bincount(s.ravel(), minlength=256)
    fondo = ~(recorte(d["gris"]) < F - 40)
    print(f"fondo tras campo plano y suavizado: media {s[fondo].mean():.1f}  desviación {s[fondo].std():.2f}  "
          f"mínimo {s[fondo].min()}  → 146 está {(s[fondo].mean() - UMBRAL) / s[fondo].std():.0f} desviaciones por debajo")
    print(f"moda {int(np.argmax(h))}; píxeles con 140 ≤ g < 190: {int(h[140:190].sum()):,}")
    print(f"el píxel más oscuro de la ROI vale {s.min()}")

    titulo("Lección 4: barrido del umbral")
    filas = []
    for t in list(range(90, 200, 10)) + [UMBRAL]:
        a = manchas(s < t)
        filas.append((t, int((s < t).sum()), len(a), int((a < 10).sum()), sorted(a[a >= 300].tolist())))
    for t, n, m, c, peces in sorted(filas):
        print(f"T = {t:3}: bajo T {n:6,}  manchas {m:3}  (< 10 px: {c:2})  peces ≥ 300 px: {peces}")

    titulo("Lección 4: Otsu")
    t_cv, _ = cv2.threshold(s, 0, 1, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    t_np, sb = otsu(h)
    print(f"Otsu (OpenCV) en el cuadro 300 = {t_cv:.0f}; propio = {t_np}  → pez si g ≤ {t_np}, es decir g < {t_np + 1}")
    w0 = h[:t_np + 1].sum() / h.sum()
    print(f"  clase oscura: {h[:t_np + 1].sum():,} px (ω₀ = {w0:.4f}), μ₀ = {(np.arange(t_np + 1) * h[:t_np + 1]).sum() / h[:t_np + 1].sum():.1f}; "
          f"clara: μ₁ = {(np.arange(t_np + 1, 256) * h[t_np + 1:]).sum() / h[t_np + 1:].sum():.1f}")
    vac = preprocesar(recorte(cv2.cvtColor(leer_cuadro(cap, VACIO), cv2.COLOR_BGR2GRAY)), F)
    t_v, _ = cv2.threshold(vac, 0, 1, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    print(f"cuadro {VACIO} (vacío): mínimo {vac.min()}  bajo {UMBRAL}: {(vac < UMBRAL).sum()}  "
          f"Otsu = {t_v:.0f} → «pez» {(vac <= t_v).sum():,} px ({(vac <= t_v).mean():.1%}), "
          f"{len(manchas(vac <= t_v)):,} manchas")

    titulo("Lección 4: si cambia la exposición")
    roi = recorte(d["gris"])
    for f in (1.0, 0.9, 0.8, 0.75, 0.7):
        e = preprocesar(roi, F, f)
        a = manchas(e < UMBRAL)
        print(f"luz × {f:.2f}: fondo (moda) {int(np.argmax(np.bincount(e.ravel()))):3}  bajo {UMBRAL}: "
              f"{(e < UMBRAL).sum():7,} ({(e < UMBRAL).mean():6.2%})  manchas {len(a):3}")

    titulo("Lección 4: ejercicios")
    toy = np.zeros(256)
    toy[[60, 150, 200]] = [4, 4, 8]
    for t in (60, 150):
        c0 = toy[:t + 1].sum() / 16
        m0 = (np.arange(t + 1) * toy[:t + 1]).sum() / toy[:t + 1].sum()
        m1 = (np.arange(t + 1, 256) * toy[t + 1:]).sum() / toy[t + 1:].sum()
        print(f"t = {t}: ω₀ = {c0:.3f} ω₁ = {1 - c0:.3f} μ₀ = {m0:.2f} μ₁ = {m1:.2f}  "
              f"σ_B² = {c0 * (1 - c0) * (m0 - m1) ** 2:.2f}")
    print(f"Otsu del histograma de juguete: {otsu(toy)[0]}")
    vals = np.array([[150, 146, 145], [120, 200, 30]], np.uint8)
    print(f"ejercicio: {vals.tolist()} → cv2.threshold(…, 145, 1, INV) = "
          f"{cv2.threshold(vals, 145, 1, cv2.THRESH_BINARY_INV)[1].tolist()}")
    for f in (1.0, 0.8):
        fondo = NIVEL * f
        print(f"luz × {f}: fondo {fondo:.0f}; se detecta si t < {UMBRAL}/{fondo:.0f} = {UMBRAL / fondo:.4f}; "
              f"pez con t = 0.80 → {0.8 * fondo:.0f}")

    if figuras:
        figuras_leccion4(figuras, sorted(filas), vac, t_v)
    if web:
        Path(web).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(Path(web) / "suave-cuadro300.png"), s)
        print(f"imagen para la aplicación del umbral: {Path(web) / 'suave-cuadro300.png'}")


# --- Lección 5: morfología ----------------------------------------------------
APERTURA = 3                      # tamaño del elemento estructurante (pez_lubina)
JUGUETE5 = np.array([[c == "#" for c in fila] for fila in """
...........
.#.........
.....###...
....#####..
.########..
....##.##..
....#####..
.....###...
...........
...........""".split()], np.uint8)   # 11 × 10: pez con un hueco, cola fina de 1 px y un punto suelto


def ver(m):
    return "\n".join("  " + " ".join("■" if v else "·" for v in fila) for fila in m)


def leccion5(d3, figuras):
    s = d3["suave"]
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (APERTURA, APERTURA))
    cuadrado = np.ones((3, 3), np.uint8)
    titulo("Lección 5: el elemento estructurante")
    print(f"cv2.getStructuringElement(MORPH_ELLIPSE, ({APERTURA}, {APERTURA})) =\n{cruz}")

    titulo("Lección 5: la matriz de juguete 11 × 10 (cruz)")
    m = JUGUETE5
    ops = {
        "original": m,
        "erosión": cv2.erode(m, cruz),
        "dilatación": cv2.dilate(m, cruz),
        "apertura": cv2.morphologyEx(m, cv2.MORPH_OPEN, cruz),
        "cierre": cv2.morphologyEx(m, cv2.MORPH_CLOSE, cruz),
    }
    for nombre, r in ops.items():
        print(f"{nombre}: {int(r.sum())} píxeles\n{ver(r)}")
    print("apertura = dilatar(erosionar):", np.array_equal(ops["apertura"], cv2.dilate(ops["erosión"], cruz)))
    quita = np.argwhere((m == 1) & (ops["apertura"] == 0))
    print("la apertura quita (x, y):", [(int(x), int(y)) for y, x in quita])
    pone = np.argwhere((m == 0) & (ops["cierre"] == 1))
    print("el cierre añade (x, y):", [(int(x), int(y)) for y, x in pone])
    for x, y in ((5, 4), (6, 4)):
        vec = [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        print(f"erosión en ({x}, {y}): vecinos de la cruz {[(a, b, int(m[b, a])) for a, b in vec]} → mínimo "
              f"{min(int(m[b, a]) for a, b in vec)}")
    x, y = 2, 1
    vec = [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    print(f"dilatación en ({x}, {y}): {[(a, b, int(m[b, a])) for a, b in vec]} → máximo "
          f"{max(int(m[b, a]) for a, b in vec)}")
    sq = cv2.morphologyEx(m, cv2.MORPH_OPEN, cuadrado)
    print(f"apertura con cuadrado 3×3: {int(sq.sum())} píxeles\n{ver(sq)}")
    borde = np.zeros((4, 4), np.uint8)
    borde[:, :2] = 1
    print(f"borde: {borde.tolist()} → erosión {cv2.erode(borde, cruz).tolist()} "
          f"(fuera de la imagen cuenta como 1 al erosionar)")

    titulo("Lección 5: ejercicios")
    cuad = np.zeros((5, 5), np.uint8)
    cuad[1:4, 1:4] = 1
    print(f"cuadrado 3×3: erosión\n{ver(cv2.erode(cuad, cruz))}\n apertura\n{ver(cv2.morphologyEx(cuad, cv2.MORPH_OPEN, cruz))}")
    for grosor in (2, 3):
        lin = np.zeros((7, 11), np.uint8)
        lin[2:2 + grosor, 2:9] = 1
        o = cv2.morphologyEx(lin, cv2.MORPH_OPEN, cruz)
        print(f"línea de grosor {grosor} ({int(lin.sum())} px): apertura {int(o.sum())} px\n{ver(o)}")

    dos = np.zeros((7, 11), np.uint8)
    dos[2:5, 2:5] = 1
    dos[2:5, 6:9] = 1
    c = cv2.morphologyEx(dos, cv2.MORPH_CLOSE, cruz)
    print(f"dos peces separados por una columna: {len(manchas(dos))} manchas → cierre: {len(manchas(c))}\n{ver(c)}")

    titulo("Lección 5: en el cuadro 300")
    b = (s < UMBRAL).astype(np.uint8)
    for nombre, r in (("binaria", b), ("erosión", cv2.erode(b, cruz)),
                      ("apertura (cruz)", cv2.morphologyEx(b, cv2.MORPH_OPEN, cruz)),
                      ("apertura (cuadrado)", cv2.morphologyEx(b, cv2.MORPH_OPEN, cuadrado)),
                      ("cierre (cruz)", cv2.morphologyEx(b, cv2.MORPH_CLOSE, cruz))):
        a = manchas(r)
        print(f"{nombre:20}: {int(r.sum()):6,} px  manchas {len(a):2}  (< 10 px: {(a < 10).sum()})  "
              f"peces: {sorted(a[a >= 300].tolist())}")
    o = cv2.morphologyEx(b, cv2.MORPH_OPEN, cruz)
    print(f"apertura dos veces = una vez: {np.array_equal(cv2.morphologyEx(o, cv2.MORPH_OPEN, cruz), o)}")
    print(f"píxeles que quita la apertura: {int(b.sum() - o.sum())}")

    if figuras:
        figuras_leccion5(figuras, b, cruz)
    return dict(abierta=o)


# --- Lección 6: componentes conexos y objetos estáticos ------------------------
AREA_MIN = 350                    # área mínima de una mancha (pez_lubina y pez_carassius)
QUIETOS_VENTANA, QUIETOS_MIN, QUIETOS_FRACCION = 10, 6, 0.6
VIDEO_ESTATICO = "CarassiusAuratus/500/Videos/c3.mp4"     # carpines; una mancha se queda quieta
CUADRO_ESTATICO = 478
JUGUETE6 = np.array([[c == "#" for c in fila] for fila in """
.##..##.
.##..##.
.######.
........
#.......
.#...##.
.....##.
........""".split()], np.uint8)


def etiquetar(b, vecinos=4):
    """Etiquetado en dos pasadas con unión-búsqueda (versión didáctica de cv2.connectedComponents)."""
    padre = [0]

    def raiz(a):
        while padre[a] != a:
            a = padre[a]
        return a

    h, w = b.shape
    lab = np.zeros((h, w), int)
    equivalencias = []
    for y in range(h):                                   # 1.ª pasada: etiquetas provisionales
        for x in range(w):
            if not b[y, x]:
                continue
            previos = [(y - 1, x), (y, x - 1)] + ([(y - 1, x - 1), (y - 1, x + 1)] if vecinos == 8 else [])
            vistos = sorted({lab[j, i] for j, i in previos if 0 <= j and 0 <= i < w and lab[j, i]})
            if not vistos:
                padre.append(len(padre))
                lab[y, x] = len(padre) - 1
            else:
                lab[y, x] = vistos[0]
                for otro in vistos[1:]:
                    a, c = raiz(vistos[0]), raiz(otro)
                    if a != c:
                        padre[max(a, c)] = min(a, c)
                        equivalencias.append((min(vistos[0], otro), max(vistos[0], otro), (x, y)))
    provisional = lab.copy()
    finales = {}
    for y in range(h):                                   # 2.ª pasada: cada etiqueta, a su raíz
        for x in range(w):
            if lab[y, x]:
                r = raiz(lab[y, x])
                finales.setdefault(r, len(finales) + 1)
                lab[y, x] = finales[r]
    return provisional, lab, equivalencias


def fondo_de_video(ruta, n=FONDO_CUADROS):
    cap = cv2.VideoCapture(str(ruta))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    idx = set(np.linspace(0, total - 1, n).astype(int).tolist())
    L, k = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if k in idx:
            L.append(recorte(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)))
        k += 1
    return np.median(np.stack(L), axis=0).astype(np.float32), k


class Estaticos:
    """Supresión de objetos estáticos (versión didáctica de Estaticos en segmentacion.py)."""

    def __init__(self):
        self.hist = deque()                 # celdas de 4 × 4 oscuras (1) de los últimos cuadros

    def persistentes(self, forma):
        """1 donde la celda de 4 × 4 estuvo oscura en QUIETOS_MIN o más de los cuadros guardados."""
        H, W = forma
        if not self.hist:
            return np.zeros(forma, np.uint8)
        suma = sum(self.hist)
        return cv2.resize((suma >= QUIETOS_MIN).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)

    def guardar(self, binaria):
        H, W = binaria.shape                # se guarda ya reducida: una celda es oscura si lo es la mitad o más
        self.hist.append((cv2.resize(binaria * 255, (W // 4, H // 4), interpolation=cv2.INTER_AREA) >= 128).astype(int))
        if len(self.hist) > QUIETOS_VENTANA:
            self.hist.popleft()


def recorrer(ruta, F, cada):
    """Aplica campo plano, suavizado, umbral y apertura a cada cuadro y llama a cada(k, b, abierta, bgr, g)."""
    cap = cv2.VideoCapture(str(ruta))
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (APERTURA, APERTURA))
    k = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = preprocesar(recorte(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)), F)
        b = (g < UMBRAL).astype(np.uint8)
        cada(k, b, cv2.morphologyEx(b, cv2.MORPH_OPEN, cruz), f, g)
        k += 1


def leccion6(datos, d2, d5, figuras):
    titulo("Lección 6: conectividad 4 y 8 en la matriz de juguete")
    m = JUGUETE6
    for v in (4, 8):
        prov, lab, eq = etiquetar(m, v)
        n_cv = cv2.connectedComponents(m, connectivity=v)[0] - 1
        print(f"conectividad {v}: {lab.max()} componentes (OpenCV: {n_cv})")
        if v == 4:
            print(f"  provisionales (1.ª pasada):\n{prov}\n  equivalencias (a ≡ b, en el píxel): {eq}")
            print(f"  finales (2.ª pasada):\n{lab}")
            print("  áreas:", {i: int((lab == i).sum()) for i in range(1, lab.max() + 1)})

    peine = np.array([[1, 0, 1, 0, 1], [1, 0, 1, 0, 1], [1, 1, 1, 1, 1]], np.uint8)
    prov, lab, eq = etiquetar(peine, 4)
    print(f"ejercicio (peine): provisionales\n{prov}\n  equivalencias {eq} → {lab.max()} componente(s)")
    print(f"ejercicio: celda oscura en 5 de 10 cuadros → persistente: {5 >= QUIETOS_MIN}; "
          f"mancha de 1000 px con 550 en celdas persistentes → fracción {550 / 1000} ≥ {QUIETOS_FRACCION}: "
          f"{550 / 1000 >= QUIETOS_FRACCION}")

    titulo("Lección 6: las manchas del cuadro 300")
    o = d5["abierta"]
    n, lab, st, cen = cv2.connectedComponentsWithStats(o, connectivity=4)
    H, W = o.shape
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in st[i])
        toca = [t for t, c in (("izq.", x == 0), ("der.", x + w == W), ("arriba", y == 0), ("abajo", y + h == H)) if c]
        print(f"mancha {i}: x = {x} y = {y} ancho = {w} alto = {h} área = {a}  centro = "
              f"({cen[i][0]:.1f}, {cen[i][1]:.1f})  toca: {toca or 'nada'}")
    print(f"con conectividad 8: {cv2.connectedComponents(o, connectivity=8)[0] - 1} manchas")

    titulo("Lección 6: área mínima en todo el video m4")
    areas = []
    recorrer(Path(datos) / VIDEO, d2["F"],
             lambda k, b, ab, f, g: areas.extend(cv2.connectedComponentsWithStats(ab, connectivity=4)[2][1:, 4].tolist()))
    areas = np.array(areas)
    chicas = areas[areas < AREA_MIN]
    print(f"manchas tras la apertura en los 499 cuadros: {len(areas)}; menores que {AREA_MIN} px: {len(chicas)} "
          f"({len(chicas) / len(areas):.0%})")
    print(f"  áreas de las descartadas: mediana {np.median(chicas):.0f}, percentil 90 {np.percentile(chicas, 90):.0f}, "
          f"máxima {chicas.max()}")
    print(f"  áreas de las que quedan: mínima {areas[areas >= AREA_MIN].min()}, mediana "
          f"{np.median(areas[areas >= AREA_MIN]):.0f}")

    titulo("Lección 6: objetos estáticos en el video c3")
    ruta = Path(datos) / VIDEO_ESTATICO
    F3, total3 = fondo_de_video(ruta)
    est = Estaticos()
    reg = []                                             # (cuadro, área, fracción persistente) cerca de la mancha
    marcadas = []
    guardado = {}
    VY, VX = slice(100, 280), slice(1040, 1214)          # ventana alrededor de la mancha
    ventanas = []

    def cada(k, b, ab, f, g):
        per = est.persistentes(b.shape)
        n, lab, st, cen = cv2.connectedComponentsWithStats(ab, connectivity=4)
        quietas = []
        for i in range(1, n):
            if st[i, 4] < AREA_MIN:
                continue
            frac = float(per[lab == i].mean())
            if frac >= QUIETOS_FRACCION:
                quietas.append(i)
            if 1050 < cen[i][0] < 1250 and 100 < cen[i][1] < 260:
                reg.append((k, int(st[i, 4]), frac))
        marcadas.append(len(quietas))
        ventanas.append(b[VY, VX].copy())
        if quietas and "mascara" not in guardado:
            guardado["mascara"] = (lab[VY, VX] == quietas[0])
        if k == CUADRO_ESTATICO:
            guardado.update(g=recorte(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)), per=per, st=st, quietas=quietas,
                            n=n, lab=lab)
        est.guardar(b)

    recorrer(ruta, F3, cada)
    ks = [k for k, v in enumerate(marcadas) if v]
    print(f"c3: {total3} cuadros; manchas estáticas en {len(ks)} cuadros, del {ks[0]} al {ks[-1]} "
          f"({ks[-1] - ks[0] + 1} cuadros en ese tramo)")
    for k, a, fr in reg:
        if ks[0] - 3 <= k <= ks[0] + 3:
            print(f"  cuadro {k}: área {a}  fracción persistente {fr:.3f}")
    sin = [k for k in range(ks[0], ks[-1] + 1) if not marcadas[k]]
    grandes = {k: max(a for kk, a, _ in reg if kk == k) for k in sin if any(kk == k for kk, _, _ in reg)}
    print(f"  cuadros del tramo sin marcar: {len(sin)}; en {sum(a > 2000 for a in grandes.values())} de ellos la "
          f"mancha mide más de 2000 px (un pez pasa por encima)")
    mk = guardado["mascara"]
    oscura = np.array([v[mk].mean() for v in ventanas])        # fracción oscura de su silueta en cada cuadro
    seguidos = np.convolve(oscura > 0.5, np.ones(5), "valid") == 5
    k0 = int(np.argmax(seguidos))                               # 1.er cuadro de 5 seguidos con la mancha
    print(f"  la mancha aparece en el cuadro {k0} (fracción oscura de su silueta, cuadros {k0 - 2}–{ks[0]}: "
          f"{np.round(oscura[k0 - 2:ks[0] + 1], 2).tolist()})")
    idx = np.linspace(0, total3 - 1, FONDO_CUADROS).astype(int)
    print(f"  de los {FONDO_CUADROS} cuadros del fondo, {(idx >= k0).sum()} son del {k0} en adelante "
          f"({(idx >= k0).mean():.0%}): menos de la mitad, la mediana no la toma por fondo")
    print(f"  F en la silueta de la mancha: {F3[VY, VX][mk].mean():.0f} (fondo vecino: "
          f"{np.median(F3[VY, VX][~mk]):.0f})")
    gd = guardado
    for i in range(1, gd["n"]):
        if gd["st"][i, 4] >= AREA_MIN:
            print(f"  cuadro {CUADRO_ESTATICO}, mancha {i}: área {gd['st'][i, 4]}  fracción "
                  f"{gd['per'][gd['lab'] == i].mean():.3f}  {'ESTÁTICA' if i in gd['quietas'] else 'se mueve'}")

    if figuras:
        figuras_leccion6(figuras, m, areas, gd, reg, ks)


# --- Lección 7: forma, solidez y relleno de huecos ----------------------------
SOLIDEZ_LIBRE = 0.94              # más sólida que esto: un solo pez, no se separa (pez_lubina)
HUECO_MAX = 60                    # área máxima de un hueco que se rellena
UMBRALES = (UMBRAL, 125, 105)     # umbral, umbral2 y umbral3 (pez_lubina)
GRIS_CUERPO = 90                  # gris con el que se pintan los huecos
EJEMPLO_HUECOS = (285, 1)         # (cuadro de m4, mancha) para el relleno de huecos


def mancha(g, lab, st, i):
    """Silueta y grises de la mancha i en su caja (fuera de la mancha, 255), como Mancha del contador."""
    x, y, w, h, a = (int(v) for v in st[i])
    r = (lab[y:y + h, x:x + w] == i).astype(np.uint8)
    return r, np.where(r > 0, g[y:y + h, x:x + w], 255).astype(np.uint8), a


def contorno_y_envolvente(r):
    c = max(cv2.findContours(r, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    return c, cv2.convexHull(c)


def solidez(r, area):
    c, e = contorno_y_envolvente(r)
    return area / max(1.0, cv2.contourArea(e))


def rellenar_huecos(gris):
    """Pinta de GRIS_CUERPO los brillos pequeños y cerrados de la mancha, umbral por umbral."""
    o = gris.copy()
    h, w = gris.shape
    for T in UMBRALES:
        n, lab, st, _ = cv2.connectedComponentsWithStats((o >= T).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            x, y, a, b, c = (int(v) for v in st[i])
            if c <= HUECO_MAX and x > 0 and y > 0 and x + a < w and y + b < h:   # pequeño y sin tocar la caja
                o[lab == i] = GRIS_CUERPO
    return o


def leccion7(datos, d2, d3, d5, figuras):
    titulo("Lección 7: contorno, envolvente y solidez en el cuadro 300")
    o, g = d5["abierta"], d3["suave"]
    n, lab, st, _ = cv2.connectedComponentsWithStats(o, connectivity=4)
    recortes = []
    for i in range(1, n):
        r, gr, a = mancha(g, lab, st, i)
        c, e = contorno_y_envolvente(r)
        sol = solidez(r, a)
        recortes.append((r, c, e, sol, a))
        print(f"mancha {i}: área (píxeles) {a}  puntos del contorno {len(c)}  área del contorno "
              f"{cv2.contourArea(c):.1f}  perímetro {cv2.arcLength(c, True):.1f}  envolvente {cv2.contourArea(e):.1f} "
              f"(vértices {len(e)})  solidez {a}/{cv2.contourArea(e):.1f} = {sol:.4f}  → "
              f"{'un pez (libre)' if sol > SOLIDEZ_LIBRE else 'sospechosa'}")

    titulo("Lección 7: solidez en todo m4 y huecos")
    sols, huecos = [], []
    ejemplo = {}

    def cada(k, b, ab, f, g):
        n, lab, st, _ = cv2.connectedComponentsWithStats(ab, connectivity=4)
        j = -1
        for i in range(1, n):
            if st[i, 4] < AREA_MIN:
                continue
            j += 1
            r, gr, a = mancha(g, lab, st, i)
            sol = solidez(r, a)
            sols.append(sol)
            if sol <= SOLIDEZ_LIBRE:
                rel = rellenar_huecos(gr)
                cambiados = int((rel != gr).sum())
                if cambiados:
                    huecos.append(cambiados)
                if (k, j) == EJEMPLO_HUECOS:
                    ejemplo.update(r=r, gr=gr, rel=rel, sol=sol, a=a)

    recorrer(Path(datos) / VIDEO, d2["F"], cada)
    sols = np.array(sols)
    print(f"manchas de {AREA_MIN} px o más: {len(sols)}; libres (> {SOLIDEZ_LIBRE}): {(sols > SOLIDEZ_LIBRE).sum()} "
          f"({(sols > SOLIDEZ_LIBRE).mean():.0%}); sospechosas: {(sols <= SOLIDEZ_LIBRE).sum()}")
    print(f"solidez: percentiles 5, 50, 95 = {np.round(np.percentile(sols, [5, 50, 95]), 3).tolist()}; "
          f"máxima {sols.max():.3f}")
    print(f"sospechosas con algún hueco rellenado: {len(huecos)}; píxeles rellenados: mediana {np.median(huecos):.0f}, "
          f"máximo {max(huecos)}")
    e = ejemplo
    print(f"ejemplo: cuadro {EJEMPLO_HUECOS[0]}, mancha {EJEMPLO_HUECOS[1]}: área {e['a']}, solidez {e['sol']:.3f}")
    for T in UMBRALES:
        antes = (e["gr"] < T).astype(np.uint8)
        despues = (e["rel"] < T).astype(np.uint8)
        hu = cv2.connectedComponentsWithStats(1 - antes, connectivity=4)
        cerrados = [int(hu[2][i, 4]) for i in range(1, hu[0])
                    if hu[2][i, 0] > 0 and hu[2][i, 1] > 0 and hu[2][i, 0] + hu[2][i, 2] < antes.shape[1]
                    and hu[2][i, 1] + hu[2][i, 3] < antes.shape[0]]
        print(f"  T = {T}: pez {int(antes.sum())} → {int(despues.sum())} px; huecos cerrados antes: "
              f"{sorted(cerrados)}")

    titulo("Lección 7: ejercicios")
    for nombre, m in (("bloque 3×3", np.ones((3, 3), np.uint8)), ("bloque 40×20", np.ones((20, 40), np.uint8))):
        r = np.pad(m, 1)
        c, env = contorno_y_envolvente(r)
        print(f"{nombre}: {int(m.sum())} píxeles; envolvente por los centros {cv2.contourArea(env):.0f}; "
              f"solidez {solidez(r, int(m.sum())):.3f}")
    L = np.array([[0, 0], [2, 0], [2, 1], [1, 1], [1, 2], [0, 2]], np.float32)
    print(f"L de 3 cuadrados: área {cv2.contourArea(L):.1f}, envolvente {cv2.contourArea(cv2.convexHull(L)):.1f}, "
          f"solidez {cv2.contourArea(L) / cv2.contourArea(cv2.convexHull(L)):.3f}")
    toy = np.array([[255, 255, 255, 255, 255, 255, 255],
                    [255, 80, 80, 90, 85, 80, 255],
                    [255, 80, 150, 160, 100, 85, 255],
                    [255, 85, 140, 110, 95, 80, 255],
                    [255, 80, 85, 80, 80, 200, 255],
                    [255, 255, 255, 255, 255, 255, 255]], np.uint8)
    print(f"huecos de juguete:\n{toy}\n → relleno:\n{rellenar_huecos(toy)}")

    if figuras:
        figuras_leccion7(figuras, recortes, sols, ejemplo)


# --- Lección 8: transformada de distancia -------------------------------------
CUADRO_SEP = 302                  # los dos peces pegados a la pared en el cuadro 300, ya en V
BORDE_ROI = 12                    # píxeles que se añaden al lado cortado por la ROI


def mancha_completa(g, lab, st, i):
    """Como mancha(), y además qué bordes de la ROI toca (con la tolerancia de 1 px del contador)."""
    r, gr, a = mancha(g, lab, st, i)
    x, y, w, h, _ = (int(v) for v in st[i])
    H, W = g.shape
    return r, gr, a, (x <= 1, x + w >= W - 1, y <= 1, y + h >= H - 1)


def campo_distancia(gris, toca, borde=True):
    """Distancia media al fondo con los tres umbrales; un corte en el borde de la ROI no cuenta como fondo."""
    h, w = gris.shape
    izq, der, arr, aba = toca if borde else (False,) * 4
    b = [BORDE_ROI if t else 1 for t in (arr, aba, izq, der)]
    tipo = cv2.BORDER_REPLICATE if (izq or der or arr or aba) else cv2.BORDER_CONSTANT
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    o, capas = np.zeros((h, w), np.float32), []
    for T in UMBRALES:
        k = (gris < T).astype(np.uint8)
        if T < UMBRAL:
            k = cv2.morphologyEx(k, cv2.MORPH_OPEN, cruz)      # el núcleo, sin hilos sueltos
        q = cv2.copyMakeBorder(k, *b, tipo, value=0)
        for lado, t in zip((np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1]), (arr, aba, izq, der)):
            if not t:
                q[lado] = 0                                      # lado no cortado: ahí empieza el fondo
        d = cv2.distanceTransform(q, cv2.DIST_L2, 5)[b[0]:b[0] + h, b[2]:b[2] + w]
        capas.append(d)
        o += d
    return o / len(UMBRALES), capas


def preparar(gr):
    """Relleno de huecos y silueta ampliada, como analizar() del contador."""
    rel = rellenar_huecos(gr)
    return rel


def leccion8(datos, d2, figuras):
    titulo("Lección 8: la distancia en una pesa de juguete")
    pesa = np.zeros((9, 15), np.uint8)
    pesa[1:8, 1:8] = 1                                      # cuadrado de 7 × 7
    pesa[4:6, 8:14] = 1                                     # barra de 2 de alto
    pesa[3:8, 10:15] = 1
    pesa[:, 14] = 0
    exacta = cv2.distanceTransform(pesa, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    m5 = cv2.distanceTransform(pesa, cv2.DIST_L2, 5)
    m3 = cv2.distanceTransform(pesa, cv2.DIST_L2, 3)
    l1 = cv2.distanceTransform(pesa, cv2.DIST_L1, 3)
    print(f"pesa:\n{pesa}")
    print(f"euclidiana exacta:\n{np.round(exacta, 2)}")
    print(f"máscara 5×5 de OpenCV:\n{np.round(m5, 2)}")
    print(f"distancia en (4, 4) [centro del cuadrado]: exacta {exacta[4, 4]:.3f}  5×5 {m5[4, 4]:.3f}  "
          f"3×3 {m3[4, 4]:.3f}  manhattan {l1[4, 4]:.0f}")
    print(f"en la barra (9, 4): exacta {exacta[4, 9]:.3f}; en el cuadrado chico (12, 5): {exacta[5, 12]:.3f}")
    for x, y in ((5, 4), (6, 4), (7, 4)):
        print(f"({x}, {y}): exacta {exacta[y, x]:.4f}  5×5 {m5[y, x]:.4f}  3×3 {m3[y, x]:.4f}")
    print("pesos de la máscara 5×5 de OpenCV para DIST_L2: a = 1, b = 1.4, c = 2.1969; 3×3: a = 0.955, b = 1.3693")

    rect = np.zeros((5, 7), np.uint8)
    rect[1:4, 1:6] = 1
    print(f"ejercicio: rectángulo 3×5\n{rect}\n → distancia exacta\n{cv2.distanceTransform(rect, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)}")
    for dx, dy, pasos in ((2, 2, "2b"), (3, 1, "c + a"), (4, 2, "2c")):
        aprox = {"2b": 2 * 1.4, "c + a": 2.1969 + 1, "2c": 2 * 2.1969}[pasos]
        print(f"desplazamiento ({dx}, {dy}): exacta {np.hypot(dx, dy):.4f}; máscara 5×5 = {pasos} = {aprox:.4f}")

    titulo(f"Lección 8: dos peces que se tocan (cuadro {CUADRO_SEP})")
    cap = cv2.VideoCapture(str(Path(datos) / VIDEO))
    F = d2["F"]
    g = preprocesar(recorte(cv2.cvtColor(leer_cuadro(cap, CUADRO_SEP), cv2.COLOR_BGR2GRAY)), F)
    ab = cv2.morphologyEx((g < UMBRAL).astype(np.uint8), cv2.MORPH_OPEN,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (APERTURA, APERTURA)))
    n, lab, st, cen = cv2.connectedComponentsWithStats(ab, connectivity=4)
    grandes = [i for i in range(1, n) if st[i, 4] >= AREA_MIN]
    for j, i in enumerate(grandes):
        print(f"mancha {j}: caja ({st[i, 0]}, {st[i, 1]}) {st[i, 2]}×{st[i, 3]}  área {st[i, 4]}  "
              f"centro ({cen[i][0]:.0f}, {cen[i][1]:.0f})")
    i = max(grandes, key=lambda i: st[i, 4] if st[i, 0] > 600 else 0)    # la grande de la derecha
    r, gr, a, toca = mancha_completa(g, lab, st, i)
    print(f"la mancha de los dos peces: área {a}; solidez {solidez(r, a):.3f}")
    rel = preparar(gr)
    f, capas = campo_distancia(rel, toca)
    for T, c in zip(UMBRALES, capas):
        print(f"  T = {T}: {int((c > 0).sum())} píxeles de pez, distancia máxima {c.max():.2f}")
    print(f"  promedio: máximo {f.max():.2f} en (x, y) = {tuple(int(v) for v in np.unravel_index(f.argmax(), f.shape)[::-1])}")
    # Las dos cimas (máximos locales en 8-vecindad) y el perfil entre ellas
    loc = (f == cv2.dilate(f, np.ones((3, 3), np.uint8))) & (f > 3)
    ys, xs = np.nonzero(loc)
    orden = np.argsort(-f[ys, xs])
    cimas = []
    for k in orden:
        if all(np.hypot(xs[k] - x, ys[k] - y) > 15 for x, y in cimas):
            cimas.append((int(xs[k]), int(ys[k])))
        if len(cimas) == 2:
            break
    (x1, y1), (x2, y2) = cimas
    print(f"  máximos locales: ({x1}, {y1}) altura {f[y1, x1]:.2f} y ({x2}, {y2}) altura {f[y2, x2]:.2f}")
    exa = cv2.distanceTransform(np.pad((rel < UMBRAL).astype(np.uint8), 1), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    apr = cv2.distanceTransform(np.pad((rel < UMBRAL).astype(np.uint8), 1), cv2.DIST_L2, 5)
    print(f"  5×5 frente a exacta (umbral {UMBRAL}): error máximo {np.abs(apr - exa).max():.2f}, "
          f"medio {np.abs(apr - exa)[exa > 0].mean():.3f}")

    titulo("Lección 8: el pez cortado por el borde (cuadro 300, mancha 3)")
    g3 = preprocesar(recorte(cv2.cvtColor(leer_cuadro(cap, CUADRO), cv2.COLOR_BGR2GRAY)), F)
    ab3 = cv2.morphologyEx((g3 < UMBRAL).astype(np.uint8), cv2.MORPH_OPEN,
                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (APERTURA, APERTURA)))
    n3, lab3, st3, _ = cv2.connectedComponentsWithStats(ab3, connectivity=4)
    i3 = [i for i in range(1, n3) if st3[i, 4] >= AREA_MIN and st3[i, 0] == 0][0]
    r3, gr3, a3, toca3 = mancha_completa(g3, lab3, st3, i3)
    rel3 = preparar(gr3)
    con, _ = campo_distancia(rel3, toca3)
    sin, _ = campo_distancia(rel3, toca3, borde=False)
    for nombre, c in (("con el borde tratado", con), ("sin tratar el borde", sin)):
        y, x = np.unravel_index(c.argmax(), c.shape)
        print(f"  {nombre}: máximo {c.max():.2f} en (x, y) = ({x}, {y}); en la columna 0, máximo {c[:, 0].max():.2f}")
    print(f"  toca: izq {toca3[0]}, der {toca3[1]}, arriba {toca3[2]}, abajo {toca3[3]}")

    if figuras:
        tira = [recorte(leer_cuadro(cap, k))[..., ::-1] for k in (CUADRO, CUADRO + 1, CUADRO_SEP)]
        figuras_leccion8(figuras, pesa, exacta, gr, rel, capas, f, cimas, gr3, con, sin, tira)
    return dict(sep=(rel, toca, f), borde=(rel3, toca3, con))


# --- Lección 9: persistencia de cimas y reparto --------------------------------
RAZON, CIMA_MIN, AREA_CIMA = 0.88, 7.5, 60          # pez_lubina
PASO_NIVEL, PASO_REPARTO = 0.4, 0.8
PERFIL_1D = [0, 4, 9, 14, 10, 5, 9, 13, 9, 4, 0]     # dos colinas con un paso bajo (5)
PERFIL_1D_ALTO = [0, 4, 9, 14, 13.5, 12.5, 13, 9, 4, 0]   # dos colinas con un paso alto (12.5)
# (Los valores evitan los niveles del barrido, 13.6, 13.2, …, que caen en los números pares.)


def barrido(f, razon=RAZON, cima_min=CIMA_MIN, area_cima=AREA_CIMA, paso=PASO_NIVEL):
    """El agua baja de paso en paso; las cimas nacen y se funden (versión de cimas_completo del contador).

    Devuelve (cimas aceptadas [(fila, col, razón)], eventos). La primera cima es la más alta.
    """
    f = cv2.copyMakeBorder(f, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    mx = float(f.max())
    if mx <= 0:
        return [], []
    islas, aceptadas, eventos = [], [], []           # isla: (altura de su cima, (fila, col), área)
    for t in np.arange(mx - paso, 0.2, -paso):
        n, lab, st, _ = cv2.connectedComponentsWithStats((f > t).astype(np.uint8), connectivity=8)
        nuevas = []
        for i in range(1, n):
            dentro = [c for c in islas if lab[c[1]] == i]
            if not dentro:                           # nace una cima
                x, y, w, h = st[i, :4]
                sub = np.where(lab[y:y + h, x:x + w] == i, f[y:y + h, x:x + w], 0)
                r, c = np.unravel_index(sub.argmax(), sub.shape)
                nuevas.append((float(sub[r, c]), (int(r + y), int(c + x)), int(st[i, 4])))
                eventos.append(dict(t=float(t), tipo="nace", cima=float(sub[r, c]), en=(int(c + x) - 1, int(r + y) - 1)))
                continue
            dentro.sort(key=lambda c: -c[0])
            for c in dentro[1:]:                     # se funden: ¿la menor era un pez aparte?
                ok = t < razon * c[0] and c[0] >= cima_min and c[2] >= area_cima
                if ok:
                    aceptadas.append((*c[1], float(t / c[0])))
                eventos.append(dict(t=float(t), tipo="funde", cima=c[0], con=dentro[0][0], razon=float(t / c[0]),
                                    area=c[2], acepta=bool(ok), en=(c[1][1] - 1, c[1][0] - 1)))
            nuevas.append((dentro[0][0], dentro[0][1], int(st[i, 4])))
        islas = nuevas
    islas.sort(key=lambda c: -c[0])
    for c in islas[1:]:                              # nunca se fundieron: unidas por 1-2 píxeles
        if c[0] >= cima_min and c[2] >= area_cima:
            aceptadas.append((*c[1], 0.01))
    if not islas:
        return [], eventos
    lista = [(*islas[0][1], min([q[2] for q in aceptadas], default=0.0))] + aceptadas
    return [(r - 1, c - 1, q) for r, c, q in lista], eventos


def repartir(f, cimas, silueta, paso=PASO_REPARTO):
    """Cada píxel de la mancha toma la etiqueta de su cima, creciendo por niveles descendentes."""
    lab = np.zeros(f.shape, np.uint8)
    for i, (r, c, _) in enumerate(cimas):
        cv2.circle(lab, (c, r), 2, i + 1, -1)            # semilla: un disco de radio 2
    lab[silueta == 0] = 0
    k8 = np.ones((3, 3), np.uint8)
    for t in [*np.arange(float(f.max()) - paso, 0, -paso), -1.0]:
        libres = (silueta > 0) & (lab == 0) & (f > t)    # píxeles que el agua ya dejó al descubierto
        while True:
            vecina = cv2.dilate(lab, k8)                 # la mayor etiqueta de sus 8 vecinos
            nuevos = libres & (vecina > 0)
            if not nuevos.any():
                break
            lab[nuevos] = vecina[nuevos]
            libres &= ~nuevos
    return lab


def separar(gr, toca):
    """Pasos 2 a 5 de la separación para una mancha sospechosa: (rellena, campo, cimas, eventos, etiquetas)."""
    rel = rellenar_huecos(gr)
    silueta = ((gr < 255) | (rel < UMBRAL)).astype(np.uint8)
    f, _ = campo_distancia(rel, toca)
    cimas, eventos = barrido(f)
    lab = repartir(f, cimas, silueta) if len(cimas) >= 2 else None
    return rel, f, cimas, eventos, lab


def leccion9(datos, d2, figuras, web):
    titulo("Lección 9: dos colinas a mano")
    f1 = np.array([PERFIL_1D], np.float32)
    cimas, ev = barrido(f1, area_cima=1)
    for e in ev:
        print(f"  t = {e['t']:.1f}: {e['tipo']} " + (f"cima {e['cima']:g}" if e["tipo"] == "nace" else
              f"la cima {e['cima']:g} con la {e['con']:g}: razón {e['t']:.1f}/{e['cima']:g} = {e['razon']:.3f} → "
              f"{'pez aparte' if e['acepta'] else 'no'}"))
    print(f"  cimas aceptadas (columna, razón): {[(c, round(q, 3)) for _, c, q in cimas]}")
    cimas2, ev2 = barrido(np.array([PERFIL_1D_ALTO], np.float32), area_cima=1)
    print(f"  perfil {PERFIL_1D_ALTO}:")
    for e in ev2:
        print(f"  t = {e['t']:.1f}: {e['tipo']} " + (f"cima {e['cima']:g}" if e["tipo"] == "nace" else
              f"la cima {e['cima']:g} con la {e['con']:g}: razón {e['t']:.1f}/{e['cima']:g} = {e['razon']:.3f} → "
              f"{'pez aparte' if e['acepta'] else 'no'}"))
    print(f"  cimas aceptadas: {len(cimas2)}")

    cap = cv2.VideoCapture(str(Path(datos) / VIDEO))
    F = d2["F"]
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (APERTURA, APERTURA))
    casos = {}
    for k in (CUADRO, CUADRO_SEP):
        g = preprocesar(recorte(cv2.cvtColor(leer_cuadro(cap, k), cv2.COLOR_BGR2GRAY)), F)
        ab = cv2.morphologyEx((g < UMBRAL).astype(np.uint8), cv2.MORPH_OPEN, cruz)
        n, lab, st, _ = cv2.connectedComponentsWithStats(ab, connectivity=4)
        for i in range(1, n):
            if st[i, 4] < AREA_MIN:
                continue
            r, gr, a, toca = mancha_completa(g, lab, st, i)
            if solidez(r, a) > SOLIDEZ_LIBRE:
                continue
            rel, f, cimas, ev, et = separar(gr, toca)
            titulo(f"Lección 9: cuadro {k}, mancha de {a} px en ({st[i, 0]}, {st[i, 1]})")
            for e in ev:
                if e["tipo"] == "nace":
                    print(f"  t = {e['t']:5.2f}: nace una cima de {e['cima']:.2f} en {e['en']}")
                else:
                    print(f"  t = {e['t']:5.2f}: la cima {e['cima']:.2f} se funde con la {e['con']:.2f}: razón "
                          f"{e['razon']:.3f}, área {e['area']} → {'PEZ APARTE' if e['acepta'] else 'no'}")
            print(f"  cimas: {[(c, r_, round(q, 3)) for r_, c, q in cimas]} → {len(cimas)} pez/peces")
            if et is not None:
                print(f"  reparto: {[int((et == j + 1).sum()) for j in range(len(cimas))]} píxeles "
                      f"(total {int((et > 0).sum())})")
            casos[(k, a)] = dict(gr=gr, f=f, cimas=cimas, ev=ev, et=et)

    titulo("Lección 9: en todo m4")
    resumen = []

    def cada(k, b, ab, fr, g):
        n, lab, st, _ = cv2.connectedComponentsWithStats(ab, connectivity=4)
        for i in range(1, n):
            if st[i, 4] < AREA_MIN:
                continue
            r, gr, a, toca = mancha_completa(g, lab, st, i)
            if solidez(r, a) <= SOLIDEZ_LIBRE:
                _, _, cimas, _, _ = separar(gr, toca)
                resumen.append((k, a, len(cimas), [round(q, 3) for *_, q in cimas]))

    recorrer(Path(datos) / VIDEO, F, cada)
    partes = np.bincount([c for _, _, c, _ in resumen])
    print(f"sospechosas: {len(resumen)}; cimas por mancha (0, 1, 2, 3…): {partes.tolist()}")
    print(f"separadas: {sum(c >= 2 for _, _, c, _ in resumen)}; peces de más: "
          f"{sum(c - 1 for _, _, c, _ in resumen if c >= 2)}")
    razones = sorted(q[1] for _, _, c, q in resumen if c >= 2)
    print(f"razón de las separaciones: mínima {min(razones)}, mediana {np.median(razones):.3f}, máxima {max(razones)}")

    v = casos[(CUADRO_SEP, 6858)]
    w_ = casos[(CUADRO, 7235)]
    if web:
        def empaquetar(c, nombre):
            f = c["f"]
            return dict(nombre=nombre, ancho=int(f.shape[1]), alto=int(f.shape[0]),
                        f=[round(float(x), 3) for x in f.ravel()],
                        cimas=[dict(x=int(cc), y=int(rr), razon=round(q, 3)) for rr, cc, q in c["cimas"]],
                        reparto=None if c["et"] is None else c["et"].ravel().astype(int).tolist(),
                        eventos=[{**e, "t": round(e["t"], 2), "cima": round(e["cima"], 2),
                                  **({"con": round(e["con"], 2), "razon": round(e["razon"], 3)} if e["tipo"] == "funde" else {})}
                                 for e in c["ev"]])
        datos_web = dict(razon=RAZON, cima_min=CIMA_MIN, area_cima=AREA_CIMA, paso=PASO_NIVEL,
                         casos=[empaquetar(v, f"Cuadro {CUADRO_SEP}: la pareja en V"),
                                empaquetar(w_, f"Cuadro {CUADRO}: la pareja contra la pared")])
        Path(web).mkdir(parents=True, exist_ok=True)
        with open(Path(web) / "persistencia.json", "w") as fh:
            json.dump(datos_web, fh, separators=(",", ":"))
        print(f"datos para la aplicación de persistencia: {Path(web) / 'persistencia.json'}")
    if figuras:
        figuras_leccion9(figuras, v)


# --- Lección 10: el modelo de movimiento ----------------------------------------
W_T, H_T = 1280, 720               # el seguimiento trabaja con la ROI llevada a 1280 × 720
FX, FY = W_T / (1280 - ROI_X0 - ROI_DER), H_T / (720 - ROI_Y0 - ROI_INF)
BORDE = 4.0                        # una caja a menos de esto del borde está cortada (canal_fcdatazju)
LUBINAS = "MicropterusSalmoides"   # los 26 videos de lubina
CUADRO_MOV = 403                   # un pez aislado y lento de m4, visible entero en los cuadros 403, 404 y 405
SALTOS_JUGUETE = [(-0.2, 440.0), (0.0, 500.0), (0.2, 520.0)]   # (u, salto) para el ajuste a mano
X_CENSURA, X_TOPE = 560, 700       # pares que se usan / x a partir de la cual el salto ya no cambia
MIN_PARES, MIN_TERNAS = 150, 40
CELDA = 8                          # px por casilla de la votación
VUELTAS = 3                        # vueltas de la calibración automática
# Valores que guarda el perfil pez_lubina (calibrado con una versión anterior de la detección)
GUARDADO = dict(c0=499.30775610688494, c1=203.193267626779, c2=-264.2565671983073, c3=35.375961377154425,
                c4=-274.4120955880478, sx=54.26900338485275, sx2=26.727726103499542, rho=0.8321242287064106,
                my=14.736842105263122, sy=20.288210526315776, sy2=10.761165358327887, rhoy=0.6559375657048443)


def detectar_video(ruta):
    """{cuadro: detecciones (n, 6)}: caja (x0, y0, x1, y1) en coordenadas del seguimiento, área y razón de la
    separación (0 si la mancha no se partió). Es la detección completa de las lecciones 1 a 9."""
    F, _ = fondo_de_video(ruta)
    est = Estaticos()
    cajas = {}

    def cada(k, b, ab, fr, g):
        n, lab, st, _ = cv2.connectedComponentsWithStats(ab, connectivity=4)
        per = est.persistentes(b.shape) if est.hist and sum(est.hist).max() >= QUIETOS_MIN else None
        L = []
        for i in range(1, n):
            if st[i, 4] < AREA_MIN:
                continue
            r, gr, a, toca = mancha_completa(g, lab, st, i)
            x0, y0, w, h = (int(v) for v in st[i, :4])
            if per is not None and per[y0:y0 + h, x0:x0 + w][r > 0].mean() >= QUIETOS_FRACCION:
                continue                                          # estática
            piezas = [(0, 0, w, h, a, 0.0)]
            if solidez(r, a) <= SOLIDEZ_LIBRE:
                _, _, cimas, _, et = separar(gr, toca)
                if et is not None:
                    pz = []
                    for j, (_, _, q) in enumerate(cimas):
                        ys, xs = np.nonzero(et == j + 1)
                        if len(xs):
                            pz.append((int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1,
                                       len(xs), q))
                    piezas = pz or piezas
            for x, y, ww, hh, ar, q in piezas:
                x, y = x0 + x, y0 + y
                L.append([x * FX, y * FY, (x + ww) * FX, (y + hh) * FY, ar, q])
        cajas[k] = np.array(L, float).reshape(-1, 6)
        est.guardar(b)

    recorrer(ruta, F, cada)
    return cajas


def centro(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def desplazamiento(a, b, borde=BORDE):
    """Salto en x; si una caja está cortada por el borde, se mide con el lado que sí se ve en las dos."""
    izq, der = a[0] < borde, b[2] > W_T - borde
    if izq and der:
        return (b[0] + b[2] - a[0] - a[2]) / 2
    if izq:
        return b[2] - a[2]
    if der:
        return b[0] - a[0]
    return (b[0] + b[2] - a[0] - a[2]) / 2


def variables(x, y):
    """(u, w): posición centrada y escalada; x se topa en X_TOPE."""
    return np.clip(x, 0, X_TOPE) / 1000 - 0.3, np.asarray(y) / 720 - 0.5


def salto(c, x, y):
    u, w = variables(x, y)
    return c["c0"] + c["c1"] * u + c["c2"] * u * u + c["c3"] * w + c["c4"] * w * w


def mad(v):
    """Desviación robusta: 1.4826 · mediana de |v − mediana(v)| (vale σ si v es normal)."""
    return float(1.4826 * np.median(np.abs(v - np.median(v))))


def _siguiente(c, k, i, ventana=110, aislado=160):
    A = c[k]
    p = A[i]
    y = centro(p)[1]
    if any(j != i and abs(centro(A[j])[1] - y) < aislado for j in range(len(A))):
        return None                                  # otro pez a menos de 160 px en vertical
    q = [j for j, b in enumerate(c.get(k + 1, [])) if abs(centro(b)[1] - y) < ventana and b[0] > p[0] + 50]
    return q[0] if len(q) == 1 else None             # un solo candidato delante, a la misma altura


def aislados(secuencias):
    """Pares y ternas de un pez solo en su franja del canal (como calibracion.py del contador)."""
    pares, ternas = [], []
    for c in secuencias:
        for k in sorted(c):
            for i in range(len(c[k])):
                j = _siguiente(c, k, i)
                if j is None or c[k + 1][j][2] > W_T - BORDE or c[k][i][0] < BORDE:
                    continue
                pares.append((c[k][i], c[k + 1][j]))
                n = _siguiente(c, k + 1, j)
                if n is not None and c[k + 2][n][2] <= W_T - BORDE:
                    ternas.append((c[k][i], c[k + 1][j], c[k + 2][n]))
    return pares, ternas


def ajustar(pares, ternas, info=None):
    """Mínimos cuadrados robustos del salto y AR(1) del residuo (ajustar() de calibracion.py)."""
    if len(pares) < MIN_PARES or len(ternas) < MIN_TERNAS:
        raise ValueError(f"{len(pares)} pares y {len(ternas)} ternas: hacen falta {MIN_PARES} y {MIN_TERNAS}")
    P = [(a, b) for a, b in pares if centro(a)[0] < X_CENSURA]
    dx = np.array([desplazamiento(a, b) for a, b in P])
    cxy = np.array([centro(a) for a, _ in P])
    u, w = variables(cxy[:, 0], cxy[:, 1])
    A = np.stack([np.ones_like(u), u, u * u, w, w * w], 1)
    ok = np.ones(len(dx), bool)
    vueltas = []
    for _ in range(4):
        coef = np.linalg.lstsq(A[ok], dx[ok], rcond=None)[0]
        r = dx - A @ coef
        sx = float(1.4826 * np.median(np.abs(r[ok])))
        vueltas.append((int(ok.sum()), coef.copy(), sx))
        ok = np.abs(r) < 3.5 * sx
    c = dict(zip(("c0", "c1", "c2", "c3", "c4"), map(float, coef)))
    dy = np.array([centro(b)[1] - centro(a)[1] for a, b in P])
    my, sy = float(np.median(dy)), mad(dy)

    def ex(a, b):
        return desplazamiento(a, b) - salto(c, *centro(a))

    def ey(a, b):
        return centro(b)[1] - centro(a)[1] - my

    r1 = np.array([ex(a, b) for a, b, _ in ternas])
    r2 = np.array([ex(b, d) for _, b, d in ternas])
    g1 = np.array([ey(a, b) for a, b, _ in ternas])
    g2 = np.array([ey(b, d) for _, b, d in ternas])
    k = (np.abs(r1) < 4 * sx) & (np.abs(r2) < 4 * sx)
    rho = float(np.clip((r1[k] @ r2[k]) / (r1[k] @ r1[k]), 0, 1))
    rhoy = float(np.clip((g1[k] @ g2[k]) / (g1[k] @ g1[k]), 0, 1))
    v = dict(c, sx=sx, sx2=float(1.4826 * np.median(np.abs(r2[k] - rho * r1[k]))), rho=rho,
             my=my, sy=sy, sy2=float(1.4826 * np.median(np.abs(g2[k] - rhoy * g1[k]))), rhoy=rhoy)
    if info is not None:
        info.update(P=P, dx=dx, cxy=cxy, ok=ok, vueltas=vueltas, dy=dy, r1=r1, r2=r2, g1=g1, g2=g2, k=k)
    return v


def prediccion(v, x, y, pasos, rx=None, ry=None):
    """(dx, dy, σx, σy) tras `pasos` cuadros, como _prediccion del contador (tracking.py)."""
    dx = dy = 0.0
    con = rx is not None
    for i in range(1, pasos + 1):                    # el residuo se olvida un factor ρ en cada paso
        dx += salto(v, x + dx, y + dy) + (v["rho"] ** i * rx if con else 0.0)
        dy += v["my"] + (v["rhoy"] ** i * ry if con else 0.0)
    s = pasos ** 0.75
    return float(dx), float(dy), (v["sx2"] if con else v["sx"]) * s, (v["sy2"] if con else v["sy"]) * s


def _centros(c):
    return np.stack(((c[:, 0] + c[:, 2]) / 2, (c[:, 1] + c[:, 3]) / 2), 1)


def votar(secuencias):
    """Cada pareja de detecciones de cuadros seguidos vota por su desplazamiento (autocalibracion.py)."""
    nx, ny = 2 * W_T // CELDA + 1, 2 * H_T // CELDA + 1
    hist = np.zeros((ny, nx), np.float32)
    todos = []
    for c in secuencias:
        for k, A in c.items():
            B = c.get(k + 1)
            if B is None or not len(A) or not len(B):
                continue
            d = (_centros(B)[None] - _centros(A)[:, None]).reshape(-1, 2)
            todos.append(d)
            ix = np.clip(((d[:, 0] + W_T) / CELDA).astype(int), 0, nx - 1)
            iy = np.clip(((d[:, 1] + H_T) / CELDA).astype(int), 0, ny - 1)
            np.add.at(hist, (iy, ix), 1)
    crudo = hist.copy()
    hist = cv2.GaussianBlur(hist, (0, 0), 1.5)
    iy, ix = np.unravel_index(int(np.argmax(hist)), hist.shape)
    pico = (ix * CELDA - W_T + CELDA / 2, iy * CELDA - H_T + CELDA / 2)
    d = np.concatenate(todos)
    radio = max(40.0, .3 * float(np.hypot(*pico)))
    cerca = d[np.hypot(d[:, 0] - pico[0], d[:, 1] - pico[1]) < radio]
    dx, dy = float(np.median(cerca[:, 0])), float(np.median(cerca[:, 1]))
    sx = 1.4826 * float(np.median(np.abs(cerca[:, 0] - dx)))
    sy = 1.4826 * float(np.median(np.abs(cerca[:, 1] - dy)))
    return dict(dx=dx, dy=dy, sx=sx, sy=sy, votos=len(d), cerca=len(cerca), pico=pico, radio=radio, hist=crudo)


def emparejar(secuencias, pred, sx, sy, puerta=4.0, margen=4.0):
    """Cada detección con la del cuadro siguiente más cercana a la predicción (asignación húngara),
    sin los casos dudosos. Devuelve (pares, ternas, largos de los recorridos)."""
    from scipy.optimize import linear_sum_assignment      # la lección 11 explica este algoritmo
    pares, ternas, largos = [], [], []
    for c in secuencias:
        sig = {}
        for k, A in c.items():
            B = c.get(k + 1)
            if B is None or not len(A) or not len(B):
                continue
            pdx, pdy = pred(A)
            ca, cb = _centros(A), _centros(B)
            ex = (cb[None, :, 0] - ca[:, None, 0] - pdx[:, None]) / sx
            ey = (cb[None, :, 1] - ca[:, None, 1] - pdy[:, None]) / sy
            D = ex ** 2 + ey ** 2
            for i, j in zip(*linear_sum_assignment(np.minimum(D, 1e6))):
                if D[i, j] >= puerta ** 2:
                    continue
                otros = np.concatenate((np.delete(D[i], j), np.delete(D[:, j], i)))
                if len(otros) and otros.min() < D[i, j] + margen:
                    continue                                       # dudoso
                sig[(k, int(i))] = int(j)
                pares.append((A[i], B[j]))
        llegan = {(k + 1, j) for (k, _), j in sig.items()}
        for (k, i), j in sig.items():
            j2 = sig.get((k + 1, j))
            if j2 is not None:
                ternas.append((c[k][i], c[k + 1][j], c[k + 2][j2]))
            if (k, i) not in llegan:
                n, kk, ii = 1, k, i
                while (kk, ii) in sig:
                    ii, kk, n = sig[(kk, ii)], kk + 1, n + 1
                largos.append(n)
    return pares, ternas, largos


def autocalibrar(secuencias, voto):
    """Votación + emparejamiento guiado + ajuste, tres vueltas (autocalibrar() del contador)."""
    if voto["dx"] <= 0 or abs(voto["dy"]) > abs(voto["dx"]):
        raise ValueError("los peces no avanzan de izquierda a derecha")

    def constante(A):
        return np.full(len(A), voto["dx"]), np.full(len(A), voto["dy"])
    pred, sx, sy = constante, max(1.5 * voto["sx"], 15.0), max(1.5 * voto["sy"], 10.0)
    historia = []
    for _ in range(VUELTAS):
        pares, ternas, largos = emparejar(secuencias, pred, sx, sy)
        v = ajustar(pares, ternas)
        rejilla = [salto(v, x, y) for x in range(0, 701, 50) for y in range(0, H_T + 1, 40)]
        if not (min(rejilla) > .4 * v["c0"] and max(rejilla) < 2.5 * v["c0"]):
            raise ValueError("el salto ajustado no es razonable en todo el canal")
        historia.append((len(pares), len(ternas), v))

        def pred(A, v=v):
            c = _centros(A)
            return np.array([salto(v, x, y) for x, y in c]), np.full(len(A), v["my"])
        sx, sy = max(v["sx"], 8.0), max(v["sy"], 6.0)
    largos = [n for n in largos if n >= 2]
    return v, historia, float(np.mean(largos)), len(largos)


def leccion10(datos, figuras):
    titulo("Lección 10: coordenadas del seguimiento")
    print(f"ROI {1280 - ROI_X0 - ROI_DER} × {720 - ROI_Y0 - ROI_INF} → 1280 × 720: fx = {FX:.4f}, fy = {FY:.4f}")
    rutas = sorted((Path(datos) / LUBINAS).glob("*/videos/*.mp4"), key=lambda r: int(r.stem[1:]))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as ex:                     # unos 2 minutos con 4 núcleos
        dets = dict(zip((r.stem for r in rutas), ex.map(detectar_video, rutas)))
    m4 = dets["m4"]
    print(f"{len(rutas)} videos de lubina; m4: {sum(len(c) for c in m4.values())} detecciones para 200 peces")

    titulo("Lección 10: un pez aislado de m4")
    pz, tz = aislados([m4])
    tri = next(t for t in tz if any(np.allclose(t[0], x) for x in m4[CUADRO_MOV]))
    a, b, d = tri
    for k, q in zip(range(CUADRO_MOV, CUADRO_MOV + 3), tri):
        print(f"  cuadro {k}: caja ({q[0]:.1f}, {q[1]:.1f}) – ({q[2]:.1f}, {q[3]:.1f}); centro ({centro(q)[0]:.1f}, {centro(q)[1]:.1f})")
    d1, d2 = desplazamiento(a, b), desplazamiento(b, d)
    e1, e2 = centro(b)[1] - centro(a)[1], centro(d)[1] - centro(b)[1]
    print(f"  saltos en x: {d1:.1f} y {d2:.1f}; en y: {e1:.1f} y {e2:.1f}")
    print(f"  m4: {len(pz)} pares y {len(tz)} ternas de peces aislados")

    titulo("Lección 10: mínimos cuadrados a mano (recta con tres puntos)")
    uu = np.array([p[0] for p in SALTOS_JUGUETE]); yy = np.array([p[1] for p in SALTOS_JUGUETE])
    Aj = np.stack([np.ones_like(uu), uu], 1)
    print(f"  AᵀA = {(Aj.T @ Aj).round(4).tolist()}, Aᵀd = {(Aj.T @ yy).round(4).tolist()}")
    cj = np.linalg.solve(Aj.T @ Aj, Aj.T @ yy)
    print(f"  c0 = {cj[0]:.4f}, c1 = {cj[1]:.4f}; residuos {(yy - Aj @ cj).round(4).tolist()}; "
          f"suma de cuadrados {float(((yy - Aj @ cj) ** 2).sum()):.4f}")

    titulo("Lección 10: el salto en los 26 videos (peces aislados)")
    pares, ternas = aislados(list(dets.values()))
    info = {}
    v = ajustar(pares, ternas, info)
    print(f"{len(pares)} pares y {len(ternas)} ternas; con x < {X_CENSURA}: {len(info['P'])} pares")
    for n, coef, sx in info["vueltas"]:
        print(f"  vuelta: {n} pares, c = {np.round(coef, 2).tolist()}, σ (MAD) = {sx:.2f}")
    print(f"  fuera al final: {int((~info['ok']).sum())} pares con |r| ≥ 3.5 σ")
    print("  " + ", ".join(f"{k} = {v[k]:.4f}" for k in ("c0", "c1", "c2", "c3", "c4", "sx")))
    for x, y in ((0, 360), (300, 360), (560, 360), (300, 60), (300, 660), (900, 360)):
        print(f"  salto({x}, {y}) = {salto(v, x, y):.1f}")
    wmax = -v["c3"] / (2 * v["c4"])
    print(f"  máximo en y: w = {wmax:.4f} → y = {(wmax + .5) * 720:.1f}")
    r_eje = salto(v, *centro(a))
    for nombre, q in ((CUADRO_MOV, a), (CUADRO_MOV + 1, b)):
        (xq, yq), = [centro(q)]
        u, w = variables(xq, yq)
        print(f"  salto en el centro del cuadro {nombre}: u = {float(u):.4f}, w = {float(w):.4f}; términos "
              f"{v['c0']:.2f}, {v['c1'] * u:.2f}, {v['c2'] * u * u:.2f}, {v['c3'] * w:.2f}, {v['c4'] * w * w:.2f} "
              f"→ {salto(v, xq, yq):.2f}")
    print(f"  pez de m4: salto esperado en ({centro(a)[0]:.1f}, {centro(a)[1]:.1f}) = {r_eje:.1f}; medido {d1:.1f}; "
          f"residuo {d1 - r_eje:.1f}")
    print(f"  desvío vertical: mediana my = {v['my']:.2f}, σ = {v['sy']:.2f}")

    titulo("Lección 10: la memoria del residuo, AR(1)")
    k = info["k"]
    print(f"  ternas útiles (|r| < 4σ en los dos saltos): {int(k.sum())} de {len(k)}")
    print(f"  Σ r1·r2 = {float(info['r1'][k] @ info['r2'][k]):.1f}, Σ r1² = {float(info['r1'][k] @ info['r1'][k]):.1f}"
          f" → ρ = {v['rho']:.4f}")
    print(f"  σ del segundo salto: sin memoria {v['sx']:.2f}, con memoria {v['sx2']:.2f}")
    print(f"  vertical: ρy = {v['rhoy']:.4f}, σy = {v['sy']:.2f} → {v['sy2']:.2f}")
    print(f"  correlación de r1 y r2: {np.corrcoef(info['r1'][k], info['r2'][k])[0, 1]:.3f}")

    titulo("Lección 10: predecir al pez de m4")
    (x1, y1), (x2, y2), (x3, y3) = centro(a), centro(b), centro(d)
    p1 = prediccion(v, x1, y1, 1)
    print(f"  {CUADRO_MOV} → {CUADRO_MOV + 1} sin velocidad conocida: dx = {p1[0]:.1f} ± {p1[2]:.1f}, dy = {p1[1]:.1f} ± {p1[3]:.1f}; "
          f"medido {d1:.1f}, {e1:.1f}")
    rx = float(np.clip(d1 - salto(v, x1, y1), -3 * v["sx"], 3 * v["sx"]))
    ry = float(np.clip(e1 - v["my"], -3 * v["sy"], 3 * v["sy"]))
    print(f"  residuos medidos: rx = {rx:.1f}, ry = {ry:.1f}")
    p2 = prediccion(v, x2, y2, 1, rx, ry)
    print(f"  {CUADRO_MOV + 1} → {CUADRO_MOV + 2} con memoria: salto({x2:.1f}, {y2:.1f}) = {salto(v, x2, y2):.1f} + ρ·rx = {v['rho'] * rx:.1f} "
          f"→ dx = {p2[0]:.1f} ± {p2[2]:.1f}; dy = {v['my']:.1f} + {v['rhoy'] * ry:.1f} = {p2[1]:.1f} ± {p2[3]:.1f}; "
          f"medido {d2:.1f}, {e2:.1f}")
    p0 = prediccion(v, x2, y2, 1)
    print(f"  {CUADRO_MOV + 1} → {CUADRO_MOV + 2} sin memoria: dx = {p0[0]:.1f} ± {p0[2]:.1f} (error {d2 - p0[0]:.1f} contra {d2 - p2[0]:.1f})")
    p3 = prediccion(v, x1, y1, 2)
    print(f"  {CUADRO_MOV} → {CUADRO_MOV + 2} en dos pasos, sin memoria: dx = {p3[0]:.1f} ± {p3[2]:.1f} (2^0.75 = {2 ** .75:.3f}); "
          f"medido {x3 - x1:.1f}")
    # En todo el conjunto: error del segundo salto con y sin memoria
    e_sin = info["r2"][k]
    e_con = info["r2"][k] - v["rho"] * info["r1"][k]
    print(f"  ternas: error medio absoluto del 2.º salto: sin memoria {np.mean(np.abs(e_sin)):.1f}, "
          f"con memoria {np.mean(np.abs(e_con)):.1f}")

    print(f"  ry = {ry:.2f}; ρy · ry = {v['rhoy'] * ry:.2f}; a {abs(x3 - x1 - p3[0]) / p3[2]:.2f} σ en dos pasos; "
          f"salto({x1:.1f}, {y1:.1f}) lleva a x = {x1 + salto(v, x1, y1):.1f}")

    titulo("Lección 10: ejercicios")
    print(f"  salto(600, 360) = {salto(v, 600, 360):.1f} (censura)")
    uu = np.array([-0.1, 0.0, 0.1]); yy = np.array([470.0, 480.0, 520.0])
    Aj = np.stack([np.ones_like(uu), uu], 1)
    cj = np.linalg.solve(Aj.T @ Aj, Aj.T @ yy)
    print(f"  ejercicio 2: AᵀA = {(Aj.T @ Aj).round(4).tolist()}, Aᵀd = {(Aj.T @ yy).round(4).tolist()} → "
          f"c0 = {cj[0]:.2f}, c1 = {cj[1]:.2f}; modelo {(Aj @ cj).round(2).tolist()}; "
          f"suma de cuadrados {float(((yy - Aj @ cj) ** 2).sum()):.2f}")
    print(f"  ejercicio 3: {v['c0']:.2f} + ρ·40 = {v['c0']:.2f} + {v['rho'] * 40:.2f} = {v['c0'] + v['rho'] * 40:.2f}")
    print(f"  pregunta: 0.85 · (−60) = {0.85 * -60:.1f}")

    titulo("Lección 10: calibración automática (votación)")
    voto = votar(list(dets.values()))
    print(f"  {voto['votos']} votos; pico de la votación en ({voto['pico'][0]:.0f}, {voto['pico'][1]:.0f}); "
          f"{voto['cerca']} votos a menos de {voto['radio']:.1f} px → mediana ({voto['dx']:.1f}, {voto['dy']:.1f}), "
          f"dispersión ({voto['sx']:.1f}, {voto['sy']:.1f})")
    print(f"  en la imagen: {voto['dx'] / FX:.0f} px por cuadro")
    va, hist_a, vistas, cadenas = autocalibrar(list(dets.values()), voto)
    for i, (n, t, vv) in enumerate(hist_a, 1):
        print(f"  vuelta {i}: {n} pares, {t} ternas; c0 = {vv['c0']:.1f}, σ = {vv['sx']:.1f}, ρ = {vv['rho']:.3f}")
    print(f"  vistas por pez: {vistas:.2f} en {cadenas} recorridos")
    print(f"  {'':5} {'guardado':>9} {'aislados':>9} {'automática':>10}")
    for q in ("c0", "c1", "c2", "c3", "c4", "sx", "sx2", "rho", "my", "sy", "sy2", "rhoy"):
        print(f"  {q:5} {GUARDADO[q]:9.4f} {v[q]:9.4f} {va[q]:10.4f}")
    if figuras:
        cap = cv2.VideoCapture(str(Path(datos) / VIDEO))
        cuadros = [recorte(leer_cuadro(cap, CUADRO_MOV + i)) for i in range(3)]
        figuras_leccion10(figuras, cuadros, tri, v, info, voto, (p1, p2, p0, rx, ry))
    return dict(v=v, va=va, dets=dets)


# --- Lección 11: asociación ---------------------------------------------------------
# Perfil completo que usa el seguimiento (pez_lubina + canal_fcdatazju)
PERFIL = dict(GUARDADO, slw=0.15779232161656512, slh=0.22138722729843924, pob_w=4.737556514639931,
              pob_sw=0.3764639718862855, pob_h=4.2412749080244625, pob_sh=0.44898594732604236,
              p_perdido=0.02, p_medio=0.004, max_perdidos=1, vistas_por_pez=2.8,
              margen_entrada=30.0, margen_salida=40.0)
VACIO = -1e6                       # «imposible»: fuera de la puerta
CUADRO_ASOC = 355                  # m4: tres peces se amontonan a la salida
PISTAS_ASOC = (149, 150, 152)      # pistas y detecciones del ejemplo 3 × 3
DETS_ASOC = (2, 3, 4)
CUADRO_VORAZ = 223                 # m4: dos peces entran juntos arriba a la izquierda
HUNGARO_EJERCICIO = [[4, 1, 3], [2, 0, 5], [3, 2, 2]]     # costes del ejercicio a mano


def Phi(z):
    """Función de distribución de la normal estándar."""
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def log_colas(d, s):
    """Log-densidad con colas pesadas: 95 % normal de desviación s, 5 % normal de desviación 3s."""
    g = lambda q: np.exp(-.5 * (d / q) ** 2) / (q * 2.5066)
    return float(np.log(.95 * g(s) + .05 * g(3 * s) + 1e-12))


def salto_medido(a, b, borde=BORDE):
    """(salto en x, factor de incertidumbre): 1 sin cortes, 1.1 si una caja está cortada, 2 si las dos."""
    izq, der = a[0] < borde, b[2] > W_T - borde
    return desplazamiento(a, b, borde), (2.0 if izq and der else 1.1 if izq or der else 1.0)


class Pista:
    def __init__(self, i, k, b):
        self.id, self.k, self.b = i, k, b
        self.rx = self.ry = None           # residuos del último salto (memoria AR(1))
        self.perdida, self.n = 0, 1        # cuadros seguidos sin detección; vistas


class Rastreador:
    """Seguimiento por asignación óptima (versión didáctica de tracking.py del contador)."""

    def __init__(self, v=PERFIL):
        self.v, self.act, self.nid, self.confirmadas, self.tasa = v, [], 0, 0, 1.0

    def pred(self, t, pasos):
        return prediccion(self.v, *centro(t.b), pasos, t.rx, t.ry)

    def p_visible(self, t, dx, sx):
        """Probabilidad de que el pez siga dentro del canal tras saltar dx ± sx."""
        return min(max(Phi((W_T + self.v["margen_salida"] - centro(t.b)[0] - dx) / sx), .01), .995)

    def entrada(self, b):
        """Log-densidad de que en la caja b aparezca un pez nuevo."""
        v = self.v
        x, y = centro(b)
        v0 = salto(v, 0, y)
        s = 1 - Phi((x + v["margen_entrada"] - v0) / v["sx"])
        return float(np.log(max(self.tasa, .2) * max(s, v["p_medio"]) / (v0 * H_T)))

    def puntaje(self, t, pasos, b, ent, pr, partes=None):
        """Log de la razón «mismo pez» / «uno salió y otro entró»."""
        v = self.v
        dx, dy, sx, sy = pr
        pv = self.p_visible(t, dx, sx)
        d, inc = salto_medido(t.b, b)
        ddx, ddy = d - dx, centro(b)[1] - centro(t.b)[1] - dy
        if abs(ddx) > 5 * sx * inc or abs(ddy) > 6 * sy:
            return VACIO                                       # fuera de la puerta
        if pasos == 1:
            s0 = np.log(pv * (1 - v["p_perdido"])) - np.log(1 - pv + v["p_perdido"] * pv)
        else:
            s0 = np.log(v["p_perdido"] * pv) - np.log(.5)
        px, py = log_colas(ddx, sx * inc), log_colas(ddy, sy * inc)
        talla = 0.0
        if inc == 1.0 and t.b[0] > BORDE:                      # la talla solo si ninguna caja está cortada
            for lo, hi, sd, mu, sp in ((0, 2, v["slw"], v["pob_w"], v["pob_sw"]),
                                       (1, 3, v["slh"], v["pob_h"], v["pob_sh"])):
                lb, la = np.log(max(b[hi] - b[lo], 1.0)), np.log(max(t.b[hi] - t.b[lo], 1.0))
                talla += log_colas(lb - la, sd) - log_colas(lb - mu, sp)
        if partes is not None:
            partes.update(pv=pv, s0=float(s0), ddx=ddx, ddy=ddy, sx=sx * inc, sy=sy * inc, px=px, py=py,
                          ent=ent, talla=talla, d=d, dx=dx, dy=dy)
        return float(s0 + px + py - ent + talla)

    def paso(self, k, cajas):
        from scipy.optimize import linear_sum_assignment
        v = self.v
        cand = [(t, 1 + t.perdida) for t in self.act]
        n, q = len(cand), len(cajas)
        ids = [-1] * q
        ent = [self.entrada(b) for b in cajas]
        G = np.full((n, q), VACIO)
        for i, (t, pasos) in enumerate(cand):
            pr = self.pred(t, pasos)
            for j, b in enumerate(cajas):
                G[i, j] = self.puntaje(t, pasos, b, ent[j], pr)
        usado = set()
        if n and q:
            for i, j in zip(*linear_sum_assignment(-np.maximum(G, 0))):
                if G[i, j] <= 0:
                    continue                                   # no es el mismo pez
                t, pasos = cand[i]
                d, _ = salto_medido(t.b, cajas[j])
                if pasos == 1:                                 # guarda el residuo para la memoria
                    x, y = centro(t.b)
                    t.rx = float(np.clip(d - salto(v, x, y), -3 * v["sx"], 3 * v["sx"]))
                    t.ry = float(np.clip(centro(cajas[j])[1] - y - v["my"], -3 * v["sy"], 3 * v["sy"]))
                t.k, t.b, t.perdida, t.n = k, cajas[j], 0, t.n + 1
                self.confirmadas += t.n == 2
                ids[j] = t.id
                usado.add(i)
        sig = []
        for i, (t, pasos) in enumerate(cand):
            if i in usado:
                sig.append(t)
                continue
            dx, _, sx, _ = self.pred(t, pasos)
            if t.perdida < v["max_perdidos"] and self.p_visible(t, dx, sx) > .3:
                t.perdida += 1                                 # perdida un cuadro: se la espera
                sig.append(t)
        nuevos = 0
        for j, b in enumerate(cajas):
            if ids[j] < 0:
                sig.append(Pista(self.nid, k, b))
                ids[j] = self.nid
                self.nid += 1
                nuevos += 1
        self.act = sig
        self.tasa = .7 * self.tasa + .3 * max(nuevos, q / v["vistas_por_pez"])
        return ids, G, cand


def voraz(G):
    """Asignación voraz: la mejor pareja primero, luego la mejor de las que quedan…"""
    G, out = G.copy(), {}
    while G.size:
        i, j = np.unravel_index(np.argmax(G), G.shape)
        if G[i, j] <= 0:
            break
        out[int(i)] = int(j)
        G[i, :] = G[:, j] = -np.inf
    return out


def optima(G):
    from scipy.optimize import linear_sum_assignment
    return {int(i): int(j) for i, j in zip(*linear_sum_assignment(-np.maximum(G, 0))) if G[i, j] > 0}


def lineas_minimas(C, tol=1e-9):
    """Menor conjunto de filas y columnas que tapa todos los ceros (búsqueda exhaustiva: n pequeño)."""
    n = len(C)
    ceros = [(i, j) for i in range(n) for j in range(n) if abs(C[i, j]) < tol]
    mejor = None
    for m in range(1 << (2 * n)):
        filas = {i for i in range(n) if m >> i & 1}
        cols = {j for j in range(n) if m >> (n + j) & 1}
        if all(i in filas or j in cols for i, j in ceros):
            if mejor is None or len(filas) + len(cols) < len(mejor[0]) + len(mejor[1]):
                mejor = (filas, cols)
    return mejor


def hungaro_a_mano(C):
    """Algoritmo húngaro (minimiza el coste) con sus pasos, para matrices pequeñas."""
    from itertools import permutations
    C = np.array(C, float) + 0.0                  # + 0.0: sin «−0»
    n = len(C)
    pasos = [("inicial", C.copy(), None)]
    C = C - C.min(1, keepdims=True)
    pasos.append(("restar el mínimo de cada fila", C.copy(), None))
    C = C - C.min(0, keepdims=True)
    pasos.append(("restar el mínimo de cada columna", C.copy(), None))
    while True:
        filas, cols = lineas_minimas(C)
        pasos.append((f"tapar los ceros: {len(filas) + len(cols)} líneas", C.copy(), (filas, cols)))
        if len(filas) + len(cols) == n:
            break
        libres = [C[i, j] for i in range(n) for j in range(n) if i not in filas and j not in cols]
        m = min(libres)
        for i in range(n):
            for j in range(n):
                if i not in filas and j not in cols:
                    C[i, j] -= m
                elif i in filas and j in cols:
                    C[i, j] += m
        pasos.append((f"ajustar con el menor valor libre, {m:.2f}", C.copy(), None))
    asig = next(p for p in permutations(range(n)) if all(abs(C[i, p[i]]) < 1e-9 for i in range(n)))
    return asig, pasos


def leccion11(datos, d10, figuras):
    dets = d10["dets"]
    m4 = dets["m4"]
    titulo("Lección 11: seguir m4 cuadro a cuadro")
    r = Rastreador()
    guardado = {}
    for k in sorted(m4):
        antes = [(t.id, t.b.copy(), t.rx, t.ry, t.perdida) for t in r.act]
        tasa = r.tasa
        ids, G, cand = r.paso(k, m4[k])
        if k == CUADRO_ASOC:
            guardado = dict(antes=antes, ids=ids, G=G, tasa=tasa, cajas=m4[k])
        if k == CUADRO_ASOC - 1:
            guardado_prev = dict(cajas=m4[k], ids=ids)
    print(f"m4: {r.nid} pistas, {r.confirmadas} vistas en 2 cuadros o más (los peces son 200)")
    guardado["prev"] = guardado_prev

    titulo(f"Lección 11: el cuadro {CUADRO_ASOC} de m4")
    G = guardado["G"]
    print(f"tasa de peces nuevos antes del cuadro: {guardado['tasa']:.3f}")
    for (i, b, rx, ry, per) in guardado["antes"]:
        print(f"  pista {i}: centro ({centro(b)[0]:.1f}, {centro(b)[1]:.1f}), perdida {per}, "
              f"rx {'—' if rx is None else f'{rx:.1f}'}")
    for j, b in enumerate(guardado["cajas"]):
        print(f"  detección {j}: centro ({centro(b)[0]:.1f}, {centro(b)[1]:.1f}) → pista {guardado['ids'][j]}")
    print("  puntajes (filas: pistas; columnas: detecciones; — = fuera de la puerta):")
    for (i, *_), fila in zip(guardado["antes"], G):
        print(f"   {i}: " + "  ".join("     —" if g <= VACIO / 2 else f"{g:6.2f}" for g in fila))

    # Desglose de un puntaje: reconstruir el rastreador hasta el cuadro anterior
    r2 = Rastreador()
    for k in sorted(m4):
        if k == CUADRO_ASOC:
            break
        r2.paso(k, m4[k])
    pistas = {t.id: t for t in r2.act}
    tasa_ok = abs(r2.tasa - guardado["tasa"]) < 1e-12
    print(f"  (estado reconstruido: {tasa_ok})")
    cajas = m4[CUADRO_ASOC]
    ents = [r2.entrada(b) for b in cajas]
    for pid in PISTAS_ASOC:
        t = pistas[pid]
        pr = r2.pred(t, 1 + t.perdida)
        x, y = centro(t.b)
        print(f"  pista {pid}: en ({x:.1f}, {y:.1f}) → predicción ({x + pr[0]:.1f}, {y + pr[1]:.1f}) ± ({pr[2]:.1f}, {pr[3]:.1f})")
    for j in DETS_ASOC:
        print(f"  detección {j}: caja {np.round(cajas[j][:4], 1).tolist()}")
    for pid, j in ((149, 2), (149, 3), (152, 4)):
        t = pistas[pid]
        pasos = 1 + t.perdida
        pr = r2.pred(t, pasos)
        partes = {}
        g = r2.puntaje(t, pasos, cajas[j], ents[j], pr, partes)
        print(f"  pista {pid} → detección {j}: predicción Δx = {pr[0]:.1f} ± {pr[2]:.1f}, Δy = {pr[1]:.1f} ± {pr[3]:.1f}; "
              f"medido Δx = {partes['d']:.1f}; desvíos {partes['ddx']:.1f}, {partes['ddy']:.1f}")
        print(f"     p_visible = {partes['pv']:.4f}; término de visibilidad {partes['s0']:.3f}; posición x "
              f"{partes['px']:.3f}, y {partes['py']:.3f}; talla {partes['talla']:.3f}; entrada {partes['ent']:.3f} "
              f"→ puntaje {g:.3f}")
    j = 2
    x, y = centro(cajas[j])
    v0 = salto(PERFIL, 0, y)
    sE = 1 - Phi((x + PERFIL["margen_entrada"] - v0) / PERFIL["sx"])
    print(f"  entrada en la detección 2: v0 = salto(0, {y:.1f}) = {v0:.1f}; P(un pez nuevo llega a x ≥ {x:.1f}) = "
          f"{sE:.2e} → se usa p_medio = {PERFIL['p_medio']}; log({max(r2.tasa, .2):.3f} · {max(sE, PERFIL['p_medio'])} / "
          f"({v0:.1f} · 720)) = {ents[j]:.3f}")
    xe, ye = 60.0, 360.0
    v0e = salto(PERFIL, 0, ye)
    sEe = 1 - Phi((xe + PERFIL["margen_entrada"] - v0e) / PERFIL["sx"])
    print(f"  comparación: un pez en ({xe:.0f}, {ye:.0f}), junto a la entrada: P = {sEe:.4f}")

    titulo("Lección 11: colas pesadas")
    for z in (0, 1, 2, 3, 4, 6):
        nor = -0.5 * z * z - math.log(2.5066)
        print(f"  desvío {z} σ (σ = 1): normal {nor:.2f}, con colas {log_colas(z, 1.0):.2f}")

    titulo("Lección 11: voraz contra óptima")
    sub = np.array([[G[[a[0] for a in guardado['antes']].index(p), j] for j in DETS_ASOC] for p in PISTAS_ASOC])
    print("  submatriz 3 × 3 (pistas 149, 150, 152; detecciones 2, 3, 4):")
    print(np.where(sub <= VACIO / 2, np.nan, sub).round(2))
    vz, op = voraz(G), optima(G)
    ids_p = [a[0] for a in guardado["antes"]]
    print(f"  voraz:  {[(ids_p[i], j, round(G[i, j], 2)) for i, j in vz.items()]} → suma {sum(G[i, j] for i, j in vz.items()):.2f}")
    print(f"  óptima: {[(ids_p[i], j, round(G[i, j], 2)) for i, j in op.items()]} → suma {sum(G[i, j] for i, j in op.items()):.2f}")

    titulo("Lección 11: el algoritmo húngaro a mano")
    C = -np.maximum(np.round(np.where(sub <= VACIO / 2, 0, sub), 2), 0) + 0.0
    asig, pasos = hungaro_a_mano(C)
    for nombre, M, lineas in pasos:
        extra = "" if lineas is None else f"  (filas {sorted(lineas[0])}, columnas {sorted(lineas[1])})"
        print(f"  {nombre}{extra}")
        for fila in M:
            print("     " + "  ".join(f"{x:7.2f}" for x in fila))
    print(f"  asignación: {[(PISTAS_ASOC[i], DETS_ASOC[j]) for i, j in enumerate(asig)]}; "
          f"suma de puntajes {sum(-C[i, j] for i, j in enumerate(asig)):.2f}")

    print(f"  e^12.93 = {math.exp(12.93):.0f}: tantas veces más probable «mismo pez» que «otro pez»")

    titulo(f"Lección 11: el cuadro {CUADRO_VORAZ} (ejercicio)")
    r3 = Rastreador()
    for k in sorted(m4):
        antes = [t.id for t in r3.act]
        _, Gk, _ = r3.paso(k, m4[k])
        if k == CUADRO_VORAZ:
            print(f"  pistas {antes}; puntajes:")
            for i, fila in zip(antes, Gk):
                print(f"   {i}: " + "  ".join("     —" if g <= VACIO / 2 else f"{g:6.2f}" for g in fila))
            a, b = voraz(Gk), optima(Gk)
            print(f"  voraz {a}: suma {sum(Gk[i, j] for i, j in a.items()):.2f}; óptima {b}: suma "
                  f"{sum(Gk[i, j] for i, j in b.items()):.2f}")
            break

    titulo("Lección 11: ejercicio del algoritmo húngaro")
    asig_e, pasos_e = hungaro_a_mano(HUNGARO_EJERCICIO)
    for nombre, M, lineas in pasos_e:
        extra = "" if lineas is None else f"  (filas {sorted(lineas[0])}, columnas {sorted(lineas[1])})"
        print(f"  {nombre}{extra}")
        for fila in M:
            print("     " + "  ".join(f"{x:5.0f}" for x in fila))
    from itertools import permutations
    costes = {q: sum(HUNGARO_EJERCICIO[i][q[i]] for i in range(3)) for q in permutations(range(3))}
    print(f"  asignación {asig_e}, coste {costes[asig_e]}; todas: {costes}")
    print(f"  ejercicio de visibilidad: log(0.995 · 0.98) − log(1 − 0.995 + 0.02 · 0.995) = "
          f"{math.log(.995 * .98):.4f} − ({math.log(1 - .995 + .02 * .995):.4f}) = "
          f"{math.log(.995 * .98) - math.log(1 - .995 + .02 * .995):.3f}")

    titulo("Lección 11: ¿cuántas veces importa? (26 videos)")
    total, difieren, perdidos = 0, 0, 0
    for nombre, c in dets.items():
        rr = Rastreador()
        for k in sorted(c):
            _, Gk, _ = rr.paso(k, c[k])
            if Gk.size and (Gk > 0).any():
                total += 1
                a, b = voraz(Gk), optima(Gk)
                if a != b:
                    difieren += 1
                    perdidos += len(b) - len(a)
    print(f"  cuadros con alguna pareja posible: {total}; la voraz elige distinto en {difieren}; "
          f"enlaces de menos con la voraz: {perdidos}")
    if figuras:
        cap = cv2.VideoCapture(str(Path(datos) / VIDEO))
        cuadros = [recorte(leer_cuadro(cap, CUADRO_ASOC + i)) for i in (-1, 0)]
        figuras_leccion11(figuras, cuadros, guardado, pistas, cajas, sub, pasos, vz, op, ids_p)


# --- Lección 12: contar ----------------------------------------------------------------
CARPINES = "CarassiusAuratus"
# pez_carassius: el mismo perfil que la lubina salvo el movimiento y la talla, calibrados con carpines
PERFIL_CARPIN = dict(PERFIL, c0=468.1246416984113, c1=230.61734527496534, c2=-275.90837076871543,
                     c3=-42.36285285957065, c4=-266.47034406912314, sx=62.204480772336304, sx2=34.329342943351556,
                     rho=0.8876084485665046, my=3.1578947368420813, sy=24.97010526315793, sy2=13.314251754987698,
                     rhoy=0.6437354421639877, slw=0.26600094596567686, slh=0.30338991921512415,
                     pob_w=4.57755178686882, pob_sw=0.40584310574662236, pob_h=4.230619621427117,
                     pob_sh=0.4260812655927669)
RAZON_CLARA, EXCESO, MARGEN_OCLUSION, RETRO_SALTO = 0.4, 1.25, 10.0, 450.0     # pez_lubina y pez_carassius
VIDEO_OCLUSION, PISTA_OCLUSION = "m8", 396      # m8 (500 lubinas): dos peces cruzados en el cuadro 243


def cortada(d):
    return d[0] < BORDE or d[2] > W_T - BORDE


def buscar_oclusion(i, obs, dets, ids, v):
    """Si la pista i (una sola vista) estuvo oculta en una detección vecina demasiado grande, devuelve
    (cuadro, detección, pista que la ocupa, área / mediana de sus otras vistas); si no, None."""
    k, j = obs[i][0]
    d = dets[k][j]
    if d[5] > RAZON_CLARA:
        return None                                    # 1) la vista debe ser clara
    x, y = centro(d)
    for sg in (1, -1):                                 # 2) adelante y atrás un cuadro
        dx = salto(v, x, y) if sg > 0 else salto(v, max(x - RETRO_SALTO, 0), y)
        xp, yp = x + sg * dx, y + sg * v["my"]
        if not -20 < xp < W_T + 20 or k + sg not in dets or not len(dets[k + sg]):
            continue
        q = dets[k + sg]
        en = ((q[:, 0] - v["sx"] < xp) & (xp < q[:, 2] + v["sx"]) &
              (q[:, 1] - MARGEN_OCLUSION < yp) & (yp < q[:, 3] + MARGEN_OCLUSION))
        for t in np.flatnonzero(en):
            if cortada(q[t]):
                continue
            otra = ids[k + sg][t]
            A = [dets[a][b][4] for a, b in obs[otra] if a != k + sg and not cortada(dets[a][b])]
            if A and q[t][4] >= EXCESO * np.median(A):       # 3) la detección es anormalmente grande
                return (k + sg, int(t), otra, float(q[t][4] / np.median(A)))
    return None


def contar(dets, v=PERFIL):
    """Seguimiento de todo el video y conteo final: pistas de 2 vistas o más + pistas recuperadas."""
    r = Rastreador(v)
    ids, obs = {}, {}
    for k in sorted(dets):
        ids[k], _, _ = r.paso(k, dets[k][:, :4])
        for j, i in enumerate(ids[k]):
            obs.setdefault(i, []).append((k, j))
    rec = {}
    for i, o in obs.items():
        if len(o) == 1:
            m = buscar_oclusion(i, obs, dets, ids, v)
            if m:
                rec[i] = m
    return dict(confirmadas=r.confirmadas, recuperadas=rec, obs=obs, ids=ids, total=r.confirmadas + len(rec))


def leccion12(datos, d10, figuras):
    from concurrent.futures import ProcessPoolExecutor
    lub = d10["dets"]
    rutas = sorted((Path(datos) / CARPINES).glob("*/*/*.mp4"), key=lambda r: int(r.stem[1:]))
    with ProcessPoolExecutor() as ex:
        carp = dict(zip((r.stem for r in rutas), ex.map(detectar_video, rutas)))
    reales = {r.stem: int(r.parent.parent.name) for r in rutas}
    reales.update({r.stem: int(r.parent.parent.name)
                   for r in (Path(datos) / LUBINAS).glob("*/videos/*.mp4")})

    titulo("Lección 12: las pistas de m4")
    c4 = contar(lub["m4"])
    vistas = np.bincount([len(o) for o in c4["obs"].values()])
    print(f"m4: {len(c4['obs'])} pistas; vistas por pista (0, 1, 2, …): {vistas.tolist()}")
    print(f"  confirmadas (2 vistas o más): {c4['confirmadas']}; recuperadas: {len(c4['recuperadas'])}; "
          f"conteo {c4['total']} de 200")
    print(f"  vistas por pez confirmado: {np.mean([len(o) for o in c4['obs'].values() if len(o) > 1]):.2f}")
    for i, o in c4["obs"].items():
        if len(o) == 1:
            k, j = o[0]
            d = lub["m4"][k][j]
            print(f"  pista {i} de una vista: cuadro {k}, centro ({centro(d)[0]:.1f}, {centro(d)[1]:.1f}), "
                  f"área {d[4]:.0f}, razón {d[5]:.3f}, cortada {bool(cortada(d))}")

    titulo("Lección 12: conteo de los 52 videos")
    res = {}
    for nombre, c in list(lub.items()) + list(carp.items()):
        cc = contar(c, PERFIL if nombre[0] == "m" else PERFIL_CARPIN)
        res[nombre] = cc
        print(f"  {nombre:4} real {reales[nombre]:5}  confirmadas {cc['confirmadas']:5}  recuperadas "
              f"{len(cc['recuperadas']):3}  conteo {cc['total']:5}  error {cc['total'] - reales[nombre]:+4d} "
              f"({100 * (cc['total'] - reales[nombre]) / reales[nombre]:+.2f} %)")
    print("  grupo          videos  real   conteo  error total  error medio  |error| medio  sin recuperar")
    grupos = {}
    for n in res:
        grupos.setdefault((n[0], reales[n]), []).append(n)
    for (esp, real), ns in sorted(grupos.items()):
        e = [100 * (res[n]["total"] - real) / real for n in ns]
        e0 = [100 * (res[n]["confirmadas"] - real) / real for n in ns]
        tot = sum(res[n]["total"] for n in ns)
        print(f"  {'lubina' if esp == 'm' else 'carpín'} {real:5}   {len(ns):5}  {real * len(ns):6}  {tot:6}  "
              f"{100 * (tot - real * len(ns)) / (real * len(ns)):+8.2f} %  {np.mean(e):+8.2f} %  {np.mean(np.abs(e)):8.2f} %"
              f"  {np.mean(np.abs(e0)):8.2f} %")
    for esp in "mc":
        ns = [n for n in res if n[0] == esp]
        e = [100 * (res[n]["total"] - reales[n]) / reales[n] for n in ns]
        tot, real = sum(res[n]["total"] for n in ns), sum(reales[n] for n in ns)
        rec = sum(len(res[n]["recuperadas"]) for n in ns)
        print(f"  {'lubina' if esp == 'm' else 'carpín'}: {tot} de {real} ({100 * (tot - real) / real:+.2f} %); "
              f"|error| medio por video {np.mean(np.abs(e)):.2f} %; de más en {sum(x > 0 for x in e)}, de menos en "
              f"{sum(x < 0 for x in e)}, exactos {sum(x == 0 for x in e)}; recuperadas {rec}")
        ae = [abs(res[n]["total"] - reales[n]) for n in ns]
        print(f"     suma de |errores| {sum(ae)} peces frente a un error total de {abs(tot - real)}")
        sin = sum(res[n]["confirmadas"] for n in ns)
        e0 = [100 * (res[n]["confirmadas"] - reales[n]) / reales[n] for n in ns]
        print(f"     sin recuperar: {sin} ({100 * (sin - real) / real:+.2f} %), |error| medio por video {np.mean(np.abs(e0)):.2f} %")

    titulo(f"Lección 12: un pez recuperado ({VIDEO_OCLUSION}, pista {PISTA_OCLUSION})")
    c8 = res[VIDEO_OCLUSION]
    dets8 = lub[VIDEO_OCLUSION]
    k, j = c8["obs"][PISTA_OCLUSION][0]
    d = dets8[k][j]
    x, y = centro(d)
    kk, t, otra, ra = c8["recuperadas"][PISTA_OCLUSION]
    sg = kk - k
    dx = salto(PERFIL, x, y) if sg > 0 else salto(PERFIL, max(x - RETRO_SALTO, 0), y)
    xp, yp = x + sg * dx, y + sg * PERFIL["my"]
    q = dets8[kk][t]
    A = [dets8[a][b][4] for a, b in c8["obs"][otra] if a != kk and not cortada(dets8[a][b])]
    print(f"  vista única: cuadro {k}, centro ({x:.1f}, {y:.1f}), área {d[4]:.0f}, razón {d[5]:.3f} ≤ {RAZON_CLARA}")
    print(f"  hacia {'adelante' if sg > 0 else 'atrás'}: salto({max(x - RETRO_SALTO, 0) if sg < 0 else x:.1f}, {y:.1f}) = "
          f"{dx:.1f} → posición prevista en el cuadro {kk}: ({xp:.1f}, {yp:.1f})")
    print(f"  detección {t} del cuadro {kk}: caja {np.round(q[:4], 1).tolist()}, área {q[4]:.0f}; la ocupa la pista {otra}")
    print(f"  áreas de las otras vistas de la pista {otra}: {[int(a) for a in A]}; mediana {np.median(A):.0f}; "
          f"{q[4]:.0f} / {np.median(A):.0f} = {ra:.2f} ≥ {EXCESO}")
    print(f"  ventana: x de {q[0] - PERFIL['sx']:.1f} a {q[2] + PERFIL['sx']:.1f}, y de {q[1] - MARGEN_OCLUSION:.1f} a "
          f"{q[3] + MARGEN_OCLUSION:.1f}")
    if figuras:
        cap = cv2.VideoCapture(str(next((Path(datos) / LUBINAS).glob(f"*/videos/{VIDEO_OCLUSION}.mp4"))))
        cuadros = {kk: recorte(leer_cuadro(cap, kk)), k: recorte(leer_cuadro(cap, k))}
        figuras_leccion12(figuras, res, reales, cuadros, dict(k=k, d=d, kk=kk, q=q, xp=xp, yp=yp, otra=otra, ra=ra))
    return dict(res=res, reales=reales, lub=lub, carp=carp)


# --- Lección 13: práctica con contador_didactico.py --------------------------------------------
GRUPO_EXPERIMENTOS = "800"         # las 6 lubinas de 800: el grupo con más error
VARIANTES = [("tal como está", {}), ("umbral 130", dict(umbral=130)), ("umbral 160", dict(umbral=160)),
             ("área mínima 200", dict(area_min=200)), ("área mínima 600", dict(area_min=600)),
             ("razón 0.80", dict(razon=0.80)), ("razón 0.95", dict(razon=0.95)),
             ("sin separar", dict(solidez_libre=1.0)), ("sin memoria", "memoria"),
             ("sin recuperar ocultos", "recuperar")]


def _un_solo_hilo():
    cv2.setNumThreads(1)           # varios procesos a la vez: mejor sin hilos internos de OpenCV


def _variante(tarea):
    import contador_didactico as cd
    nombre, ruta = tarea
    v = dict(VARIANTES)[nombre]
    p = dict(cd.LUBINA)
    if v == "memoria":
        p.update(rho=0.0, rhoy=0.0, sx2=p["sx"], sy2=p["sy"])
    elif isinstance(v, dict):
        p.update(v)
    return nombre, ruta.stem, cd.contar_video(ruta, p, recuperar=v != "recuperar")["conteo"]


def leccion13(datos, figuras, experimentos):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import contador_didactico as cd
    titulo("Lección 13: contador_didactico.py con m4")
    r = cd.contar_video(Path(datos) / VIDEO, cd.LUBINA)
    print(f"  {r['cuadros']} cuadros, {r['detecciones']} detecciones, {r['pistas']} pistas; confirmadas "
          f"{r['confirmadas']} + recuperadas {r['recuperadas']} = {r['conteo']} (real 200)")
    cuenta = r["cuenta"]
    for k in (100, 200, 300, 400, len(cuenta) - 1):
        print(f"  cuenta tras el cuadro {k}: {cuenta[k]}")
    primero = next(k for k, c in enumerate(cuenta) if c > 0)
    print(f"  primer pez confirmado en el cuadro {primero}; contador_didactico.py tiene "
          f"{sum(1 for _ in open(Path(__file__).resolve().parent / 'contador_didactico.py'))} líneas")
    exp = None
    if experimentos:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        titulo(f"Lección 13: experimentos con las lubinas de {GRUPO_EXPERIMENTOS}")
        rutas = sorted((Path(datos) / LUBINAS / GRUPO_EXPERIMENTOS / "videos").glob("*.mp4"), key=lambda q: int(q.stem[1:]))
        # «spawn»: procesos nuevos; tras usar OpenCV en este proceso, copiarlo con «fork» puede bloquearse
        with ProcessPoolExecutor(mp_context=multiprocessing.get_context("spawn"), initializer=_un_solo_hilo) as ex:
            res = list(ex.map(_variante, [(n, q) for n, _ in VARIANTES for q in rutas]))
        real = int(GRUPO_EXPERIMENTOS) * len(rutas)
        exp = []
        for n, _ in VARIANTES:
            c = [x for nn, _, x in res if nn == n]
            exp.append((n, sum(c)))
            print(f"  {n:22} {sum(c):5}  ({100 * (sum(c) - real) / real:+.2f} %)  {c}")
        base = exp[0][1]
        print(f"  real {real}; diferencias con la base: " + ", ".join(f"{n} {t - base:+d}" for n, t in exp[1:]))
    else:
        print("  (los experimentos de la lección 13 se calculan con --experimentos; tardan unos minutos)")
    if figuras:
        figuras_leccion13(figuras, cuenta, exp)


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


def figuras_leccion2(carpeta, roi, F, G, plano, serie, es_pez, idx, xy):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)

    # 1) Serie temporal de un píxel: mediana y media
    fig, ax = plt.subplots(figsize=(9, 3.9))
    ax.plot(idx, serie, color=SUAVE, lw=1, zorder=1)
    ax.scatter(idx[~es_pez], serie[~es_pez], s=22, color=ACENTO, zorder=2, label="fondo")
    ax.scatter(idx[es_pez], serie[es_pez], s=48, color="#b83a25", marker="D", zorder=3, label="pasa un pez")
    med, med_ = np.median(serie), serie.mean()
    ax.axhline(med, color=ORO, lw=2, ls="--")
    ax.axhline(med_, color=TINTA, lw=1.5, ls=":")
    ax.text(idx[-1] + 6, med + 2, f"mediana {med:.0f}", color=ORO, fontsize=10, weight="bold", va="bottom")
    ax.text(idx[-1] + 6, med_ - 2, f"media {med_:.1f}", color=TINTA, fontsize=10, va="top")
    ax.set_xlim(-5, idx[-1] + 95)
    ax.set_ylim(0, 255)
    ax.set_xlabel("número de cuadro")
    ax.set_ylabel("gris del píxel")
    ax.grid(color=LINEA, lw=.6)
    ax.legend(frameon=False, loc="lower left", ncol=2)
    fig.tight_layout()
    fig.savefig(carpeta / "serie-pixel.png")
    plt.close(fig)

    # 2) Fondo estimado y ganancia
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    im = axs[0].imshow(F, cmap="gray", vmin=0, vmax=255)
    fig.colorbar(im, ax=axs[0], fraction=.03, pad=.02)
    axs[0].set_title("fondo F (mediana de 60 cuadros)", fontsize=11, color=TINTA)
    im = axs[1].imshow(G, cmap="Blues", vmin=.8, vmax=2)
    fig.colorbar(im, ax=axs[1], fraction=.03, pad=.02, extend="max")
    axs[1].set_title(f"ganancia 200 / F (hasta {G.max():.2f} en las esquinas)", fontsize=11, color=TINTA)
    for ax in axs:
        ax.set_xticks([0, 600, 1200])
        ax.set_yticks([0, 340, 680])
        ax.tick_params(labelsize=9)
    fig.tight_layout()
    fig.savefig(carpeta / "fondo-ganancia.png")
    plt.close(fig)

    # 3) Antes y después, y lo que quedaría por debajo de 146
    fig, axs = plt.subplots(2, 2, figsize=(10, 6))
    for ax, img, t in ((axs[0, 0], roi, "sin corregir"), (axs[0, 1], plano, "campo plano")):
        ax.imshow(img, cmap="gray", vmin=0, vmax=255)
        ax.set_title(t, fontsize=11, color=TINTA)
    for ax, img in ((axs[1, 0], roi), (axs[1, 1], plano)):
        ax.imshow(img < UMBRAL, cmap="gray_r", vmin=0, vmax=1)
        ax.set_title(f"menor que {UMBRAL}: {(img < UMBRAL).sum():,} píxeles".replace(",", " "),
                     fontsize=11, color=TINTA)
    for ax in axs.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "antes-despues.png")
    plt.close(fig)

    # 4) Histograma antes y después (grupos de 4 niveles)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    v = np.arange(0, 256, 4) + 1.5
    a4 = np.bincount(roi.ravel(), minlength=256).reshape(64, 4).sum(1)
    d4 = np.bincount(plano.ravel(), minlength=256).reshape(64, 4).sum(1)
    ax.fill_between(v, a4, step="mid", color=LINEA, label="sin corregir")
    ax.step(v, a4, where="mid", color=SUAVE, lw=1)
    ax.step(v, d4, where="mid", color=ACENTO, lw=2, label="campo plano")
    ax.axvline(UMBRAL, color=ORO, ls="--", lw=1.6)
    ax.text(UMBRAL - 3, 4e5, str(UMBRAL), color=ORO, ha="right", fontsize=11, weight="bold")
    ax.set_yscale("log")
    ax.set_xlim(0, 255)
    ax.set_ylim(0.8, 1e6)
    ax.set_xlabel("nivel de gris")
    ax.set_ylabel("píxeles por grupo de 4 niveles")
    ax.grid(axis="y", color=LINEA, lw=.6)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(carpeta / "histograma-plano.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 2 guardadas en {carpeta}")


def figuras_leccion3(carpeta, plano, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)
    r = RECORTE3
    fig, axs = plt.subplots(2, 2, figsize=(10, 6.6))
    for col, img, t in ((0, plano, "campo plano"), (1, s, "suavizado 3 × 3")):
        axs[0, col].imshow(img[r], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        axs[0, col].set_title(t, fontsize=11, color=TINTA)
        b = img[r] < UMBRAL
        axs[1, col].imshow(b, cmap="gray_r", vmin=0, vmax=1, interpolation="nearest")
        axs[1, col].set_title(f"menor que {UMBRAL}: {len(manchas(b))} manchas", fontsize=11, color=TINTA)
    for ax in axs.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "suavizado-cola.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 3 guardadas en {carpeta}")


def figuras_leccion4(carpeta, filas, vac, t_v):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)
    filas = [f for f in filas if f[0] % 10 == 0]
    t = [f[0] for f in filas]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    axs[0].plot(t, [f[1] for f in filas], "o-", color=ACENTO, lw=2, ms=6)
    axs[0].set_ylabel("píxeles bajo el umbral")
    axs[1].plot(t, [f[2] for f in filas], "o-", color=ACENTO, lw=2, ms=6)
    axs[1].set_ylabel("manchas")
    for ax in axs:
        ax.axvline(UMBRAL, color=ORO, ls="--", lw=1.6)
        ax.text(UMBRAL + 1.5, ax.get_ylim()[1] * 0.93, str(UMBRAL), color=ORO, weight="bold")
        ax.set_xlabel("umbral T")
        ax.grid(color=LINEA, lw=.6)
    axs[0].ticklabel_format(axis="y", style="plain")
    axs[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", " ")))
    fig.tight_layout()
    fig.savefig(carpeta / "umbral-barrido.png")
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    axs[0].imshow(vac, cmap="gray", vmin=0, vmax=255)
    axs[0].set_title(f"cuadro {VACIO}: sin peces", fontsize=11, color=TINTA)
    axs[1].imshow(vac <= t_v, cmap="gray_r", vmin=0, vmax=1)
    axs[1].set_title(f"Otsu = {t_v:.0f}: «peces» en negro", fontsize=11, color=TINTA)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "otsu-vacio.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 4 guardadas en {carpeta}")


def figuras_leccion5(carpeta, b, cruz):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)
    r = RECORTE3
    paneles = (("binaria", b), ("erosión", cv2.erode(b, cruz)),
               ("apertura = erosión + dilatación", cv2.morphologyEx(b, cv2.MORPH_OPEN, cruz)))
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 2.9))
    for ax, (t, img) in zip(axs, paneles):
        ax.imshow(img[r], cmap="gray_r", vmin=0, vmax=1, interpolation="nearest")
        ax.set_title(f"{t}: {len(manchas(img[r]))} " + ("mancha" if len(manchas(img[r])) == 1 else "manchas"),
                     fontsize=10.5, color=TINTA)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "apertura-cola.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 5 guardadas en {carpeta}")


def figuras_leccion6(carpeta, m, areas, gd, reg, ks):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    estilo(plt)
    carpeta = Path(carpeta)

    # 1) Etiquetado en dos pasadas
    prov, lab, _ = etiquetar(m, 4)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.4))
    for ax, L, t in ((axs[0], prov, "1.ª pasada: etiquetas provisionales"), (axs[1], lab, "2.ª pasada: etiquetas finales")):
        ax.imshow(m, cmap="Blues", vmin=-0.6, vmax=1.6)
        for y in range(m.shape[0]):
            for x in range(m.shape[1]):
                if L[y, x]:
                    ax.text(x, y, str(L[y, x]), ha="center", va="center", fontsize=13, weight="bold", color=TINTA)
        ax.set_xticks(range(m.shape[1]))
        ax.set_yticks(range(m.shape[0]))
        ax.tick_params(labelsize=9)
        ax.set_title(t, fontsize=11, color=TINTA)
        ax.set_xticks(np.arange(-.5, m.shape[1]), minor=True)
        ax.set_yticks(np.arange(-.5, m.shape[0]), minor=True)
        ax.grid(which="minor", color="white", lw=1.5)
        ax.tick_params(which="minor", length=0)
    fig.tight_layout()
    fig.savefig(carpeta / "etiquetado.png")
    plt.close(fig)

    # 2) Áreas de las manchas de m4 y el área mínima
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bins = np.logspace(0, np.log10(areas.max() * 1.1), 40)
    ax.hist(areas[areas < AREA_MIN], bins=bins, color=LINEA, edgecolor=SUAVE, lw=.6, label="se descartan")
    ax.hist(areas[areas >= AREA_MIN], bins=bins, color=ACENTO, edgecolor="white", lw=.6, label="se quedan")
    ax.axvline(AREA_MIN, color=ORO, ls="--", lw=1.8)
    ax.text(AREA_MIN * 1.08, ax.get_ylim()[1] * 0.9, f"area_min = {AREA_MIN}", color=ORO, weight="bold")
    ax.set_xscale("log")
    ax.set_xlabel("área de la mancha (píxeles, escala log)")
    ax.set_ylabel("manchas")
    ax.grid(axis="y", color=LINEA, lw=.6)
    ax.legend(frameon=False, loc="upper center")
    fig.tight_layout()
    fig.savefig(carpeta / "areas-m4.png")
    plt.close(fig)

    # 3) La mancha estática de c3
    fig = plt.figure(figsize=(10, 6.4))
    ax = fig.add_axes([0.04, 0.36, 0.92, 0.6])
    ax.imshow(gd["g"], cmap="gray", vmin=0, vmax=255)
    over = np.zeros((*gd["per"].shape, 4))
    over[gd["per"] > 0] = (0.72, 0.23, 0.15, 0.45)
    ax.imshow(over)
    for i in range(1, gd["n"]):
        x, y, w, h, a = gd["st"][i]
        if a < AREA_MIN:
            continue
        quieta = i in gd["quietas"]
        ax.add_patch(Rectangle((x - .5, y - .5), w, h, fill=False, lw=2, ec="#b83a25" if quieta else ACENTO))
        if quieta:
            ax.text(x + w / 2, y - 10, "estática", color="#b83a25", fontsize=11, weight="bold", ha="center")
    ax.set_xticks([])
    ax.set_yticks([])
    ax2 = fig.add_axes([0.08, 0.08, 0.88, 0.22])
    kk = [k for k, _, _ in reg]
    ff = [f for _, _, f in reg]
    ax2.plot(kk, ff, ".", ms=3, color=ACENTO)
    ax2.axhline(QUIETOS_FRACCION, color=ORO, ls="--", lw=1.5)
    ax2.text(5, QUIETOS_FRACCION + 0.05, f"{QUIETOS_FRACCION}", color=ORO, weight="bold")
    ax2.axvline(ks[0], color="#b83a25", lw=1)
    ax2.set_xlim(0, max(kk) + 5)
    ax2.set_ylim(-0.05, 1.05)
    ax2.set_xlabel("cuadro")
    ax2.set_ylabel("fracción\npersistente")
    ax2.grid(color=LINEA, lw=.6)
    fig.savefig(carpeta / "estatico-c3.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 6 guardadas en {carpeta}")


def figuras_leccion7(carpeta, recortes, sols, e):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)

    fig, axs = plt.subplots(1, 4, figsize=(11, 3.3), gridspec_kw=dict(width_ratios=[r.shape[1] / r.shape[0] for r, *_ in recortes]))
    for k, (ax, (r, c, env, sol, a)) in enumerate(zip(axs, recortes), start=1):
        ax.imshow(r, cmap="gray_r", vmin=0, vmax=2.5, interpolation="nearest")
        cc = np.vstack([c[:, 0], c[:1, 0]])
        ee = np.vstack([env[:, 0], env[:1, 0]])
        ax.plot(cc[:, 0], cc[:, 1], color=ACENTO, lw=1.6)
        ax.plot(ee[:, 0], ee[:, 1], color=ORO, lw=2, ls="--")
        ax.set_title(f"mancha {k}: solidez {sol:.3f}", fontsize=10.5,
                     color="#b83a25" if sol <= SOLIDEZ_LIBRE else TINTA)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.tight_layout()
    fig.savefig(carpeta / "solidez-cuadro300.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.6))
    bins = np.linspace(0.3, 1.1, 41)
    ax.hist(sols[sols > SOLIDEZ_LIBRE], bins=bins, color=ACENTO, edgecolor="white", lw=.6, label="libres: un pez")
    ax.hist(sols[sols <= SOLIDEZ_LIBRE], bins=bins, color=LINEA, edgecolor=SUAVE, lw=.6, label="sospechosas: se analizan")
    ax.axvline(SOLIDEZ_LIBRE, color=ORO, ls="--", lw=1.8)
    ax.text(SOLIDEZ_LIBRE - 0.01, ax.get_ylim()[1] * 0.92, f"{SOLIDEZ_LIBRE}", color=ORO, weight="bold", ha="right")
    ax.set_xlabel("solidez")
    ax.set_ylabel("manchas")
    ax.grid(axis="y", color=LINEA, lw=.6)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(carpeta / "solidez-m4.png")
    plt.close(fig)

    T = UMBRALES[-1]
    antes, despues = e["gr"] < T, e["rel"] < T
    fig, axs = plt.subplots(1, 3, figsize=(11, 2.9))
    axs[0].imshow(e["gr"], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    axs[0].set_title("la mancha en gris", fontsize=10.5, color=TINTA)
    rgb = np.ones((*antes.shape, 3))
    rgb[antes] = (0.11, 0.11, 0.18)
    axs[1].imshow(rgb, interpolation="nearest")
    axs[1].set_title(f"menor que {T}: con huecos", fontsize=10.5, color=TINTA)
    rgb2 = np.ones((*antes.shape, 3))
    rgb2[despues] = (0.11, 0.11, 0.18)
    rgb2[despues & ~antes] = (0.72, 0.23, 0.15)
    axs[2].imshow(rgb2, interpolation="nearest")
    axs[2].set_title(f"tras rellenar (en rojo, lo rellenado)", fontsize=10.5, color=TINTA)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "huecos-ejemplo.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 7 guardadas en {carpeta}")


def figuras_leccion8(carpeta, pesa, exacta, gr, rel, capas, f, cimas, gr3, con, sin, tira):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilo(plt)
    carpeta = Path(carpeta)

    # 1) La pesa con sus distancias exactas
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.imshow(np.where(pesa > 0, exacta, np.nan), cmap="magma", vmin=0, vmax=exacta.max() * 1.15)
    for y in range(pesa.shape[0]):
        for x in range(pesa.shape[1]):
            if pesa[y, x]:
                v = exacta[y, x]
                ax.text(x, y, f"{v:.2f}".rstrip("0").rstrip("."), ha="center", va="center", fontsize=9.5,
                        color="white" if v < exacta.max() * 0.6 else TINTA)
    ax.set_xticks(range(pesa.shape[1]))
    ax.set_yticks(range(pesa.shape[0]))
    ax.tick_params(labelsize=9)
    ax.set_facecolor("#eef0f5")
    fig.tight_layout()
    fig.savefig(carpeta / "distancia-pesa.png")
    plt.close(fig)

    # 2) Las tres capas y su promedio, en la mancha de los dos peces
    fig, axs = plt.subplots(1, 5, figsize=(12.5, 2.9))
    axs[0].imshow(gr, cmap="gray", vmin=0, vmax=255)
    axs[0].set_title(f"cuadro {CUADRO_SEP}: la mancha", fontsize=10, color=TINTA)
    vmax = max(c.max() for c in capas)
    for ax, c, T in zip(axs[1:4], capas, UMBRALES):
        ax.imshow(c, cmap="magma", vmin=0, vmax=vmax)
        ax.set_title(f"distancia, g < {T}", fontsize=10, color=TINTA)
    axs[4].imshow(f, cmap="magma", vmin=0, vmax=vmax)
    for x, y in cimas:
        axs[4].plot(x, y, "+", color="#58C4DD", ms=13, mew=2.5)
    axs[4].set_title("promedio de las tres", fontsize=10, color=TINTA)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "distancia-capas.png")
    plt.close(fig)

    # 3) Los cuadros 300 a 302: la pareja de la pared cruza el canal
    fig, axs = plt.subplots(1, 3, figsize=(12, 2.6))
    for ax, img, k in zip(axs, tira, (CUADRO, CUADRO + 1, CUADRO_SEP)):
        ax.imshow(img)
        ax.set_title(f"cuadro {k}", fontsize=10.5, color=TINTA)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(carpeta / "cuadros-300-302.png")
    plt.close(fig)

    # 4) El pez cortado por el borde de la ROI
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
    axs[0].imshow(gr3, cmap="gray", vmin=0, vmax=255)
    axs[0].set_title("cuadro 300, mancha 3", fontsize=10, color=TINTA)
    vm = max(con.max(), sin.max())
    for ax, c, t in ((axs[1], sin, "el corte como fondo"), (axs[2], con, "el corte NO es fondo (contador)")):
        ax.imshow(c, cmap="magma", vmin=0, vmax=vm)
        y, x = np.unravel_index(c.argmax(), c.shape)
        ax.plot(x, y, "+", color="#58C4DD", ms=13, mew=2.5)
        ax.set_title(f"{t}: máx. {c.max():.1f}", fontsize=10, color=TINTA)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "distancia-borde.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 8 guardadas en {carpeta}")


def figuras_leccion9(carpeta, v):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    estilo(plt)
    carpeta = Path(carpeta)
    f = v["f"]
    colores = ["#1b7f9e", "#d4a017", "#b83a25", "#1f7a4d"]

    # 1) El agua baja: islas a cuatro niveles
    niveles = (16.0, 12.0, 4.0, 1.0)
    fig, axs = plt.subplots(1, 4, figsize=(12.5, 3.1))
    for ax, t in zip(axs, niveles):
        n, lab = cv2.connectedComponents((f > t).astype(np.uint8), connectivity=8)
        img = np.ones((*f.shape, 3)) * 0.93
        img[f > 0] = 0.75
        for i in range(1, n):
            ys, xs = np.nonzero(lab == i)
            alt = f[ys, xs].max()
            col = colores[0] if abs(alt - f.max()) < 1e-3 else colores[1]
            img[ys, xs] = matplotlib.colors.to_rgb(col)
        ax.imshow(img, interpolation="nearest")
        ax.set_title(f"nivel t = {t:g}: {n - 1} " + ("isla" if n - 1 == 1 else "islas"), fontsize=10.5, color=TINTA)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "barrido-302.png")
    plt.close(fig)

    # 2) El reparto en dos peces
    et = v["et"]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    axs[0].imshow(v["gr"], cmap="gray", vmin=0, vmax=255)
    axs[0].set_title(f"cuadro {CUADRO_SEP}: una mancha", fontsize=10.5, color=TINTA)
    img = np.ones((*et.shape, 3)) * 0.93
    for j in range(1, et.max() + 1):
        img[et == j] = matplotlib.colors.to_rgb(colores[(j - 1) % len(colores)])
    axs[1].imshow(img, interpolation="nearest")
    for rr, cc, _ in v["cimas"]:
        axs[1].plot(cc, rr, "o", ms=7, mfc="white", mec=TINTA, mew=1.5)
    areas = [int((et == j + 1).sum()) for j in range(len(v["cimas"]))]
    axs[1].set_title(f"dos peces: {areas[0]} y {areas[1]} píxeles", fontsize=10.5, color=TINTA)
    for ax in axs:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(LINEA)
    fig.tight_layout()
    fig.savefig(carpeta / "reparto-302.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 9 guardadas en {carpeta}")


def figuras_leccion10(carpeta, cuadros, tri, v, info, voto, preds):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse, Rectangle
    estilo(plt)
    carpeta = Path(carpeta)
    ROJO, VERDE = "#b83a25", "#1f7a4d"
    colores = [ACENTO, ORO, ROJO]
    comp = np.minimum.reduce([cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) for c in cuadros])
    a_img = lambda x, y: (x / FX, y / FY)                      # seguimiento → píxeles de la ROI

    # 1) Tres vistas del mismo pez (mínimo de los tres cuadros: el pez aparece tres veces)
    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    ax.imshow(comp, cmap="gray", vmin=0, vmax=255)
    cs = [centro(q) for q in tri]
    for i, (q, col) in enumerate(zip(tri, colores)):
        x0, y0 = a_img(q[0], q[1])
        x1, y1 = a_img(q[2], q[3])
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=col, lw=2.2))
        ax.text(x0, y0 - 8, f"cuadro {CUADRO_MOV + i}", color=col, fontsize=10.5, fontweight="bold")
        ax.plot(*a_img(*cs[i]), "o", ms=6, color=col, mec="white", mew=1.2)
    for i in range(2):
        p, q = a_img(*cs[i]), a_img(*cs[i + 1])
        ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=TINTA, lw=1.6))
        d = desplazamiento(tri[i], tri[i + 1])
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 30, f"{d:.1f} px", ha="center", fontsize=11, color=TINTA,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=LINEA))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"m4: el mínimo de los cuadros {CUADRO_MOV}, {CUADRO_MOV + 1} y {CUADRO_MOV + 2} "
                 "(saltos en coordenadas 1280 × 720)", fontsize=10.5, color=TINTA)
    fig.tight_layout()
    fig.savefig(carpeta / "tres-vistas-m4.png")
    plt.close(fig)

    # 2) El salto según x y según y
    dx, cxy, ok = info["dx"], info["cxy"], info["ok"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    ax.scatter(cxy[ok, 0], dx[ok], s=5, color="#9aa0b4", alpha=0.6, lw=0, label="pares aislados")
    ax.scatter(cxy[~ok, 0], dx[~ok], s=18, marker="x", color=ROJO, lw=1.2, label="descartados (|r| ≥ 3.5 σ)")
    xs = np.linspace(0, X_CENSURA, 200)
    for y, col, nombre in ((60, ORO, "arriba"), (400, ACENTO, "centro"), (660, VERDE, "abajo")):
        ax.plot(xs, salto(v, xs, y), color=col, lw=2.2, label=f"modelo, y = {y} ({nombre})")
    ax.set_xlabel("x del pez en el primer cuadro (px)")
    ax.set_ylabel("salto en x (px por cuadro)")
    ax.set_ylim(200, 800)
    ax.legend(fontsize=8.5, loc="upper left", ncol=2, framealpha=0.95, edgecolor=LINEA)
    ax = axs[1]
    u, w = variables(cxy[:, 0], cxy[:, 1])
    parcial = dx - v["c1"] * u - v["c2"] * u * u          # el efecto de x ya descontado
    ax.scatter(cxy[ok, 1], parcial[ok], s=5, color="#9aa0b4", alpha=0.6, lw=0)
    ys = np.linspace(0, 720, 200)
    _, ww = variables(0, ys)
    ax.plot(ys, v["c0"] + v["c3"] * ww + v["c4"] * ww * ww, color=ACENTO, lw=2.2)
    ym = (-v["c3"] / (2 * v["c4"]) + .5) * 720
    ax.axvline(ym, color=SUAVE, ls=":", lw=1.2)
    ax.text(ym + 8, 770, f"máximo: y = {ym:.0f}", fontsize=9, color=SUAVE, va="top")
    ax.set_xlabel("y del pez (px): 0 arriba, 720 abajo")
    ax.set_ylabel("salto sin el efecto de x (px)")
    ax.set_ylim(200, 800)
    fig.tight_layout()
    fig.savefig(carpeta / "salto-xy.png")
    plt.close(fig)

    # 3) La memoria: residuo del segundo salto contra el del primero
    k = info["k"]
    r1, r2 = info["r1"][k], info["r2"][k]
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    ax.scatter(r1, r2, s=9, color="#9aa0b4", alpha=0.75, lw=0)
    t = np.array([-200, 200])
    ax.plot(t, v["rho"] * t, color=ACENTO, lw=2.2, label=f"r₂ = ρ · r₁, ρ = {v['rho']:.3f}")
    ax.plot(t, t, color=SUAVE, lw=1, ls="--", label="r₂ = r₁")
    p1, p2, p0, rx, ry = preds
    ax.plot(rx, desplazamiento(tri[1], tri[2]) - salto(v, *centro(tri[1])), "o", ms=9, color=ROJO, mec="white",
            label=f"el pez del cuadro {CUADRO_MOV}")
    ax.axhline(0, color=LINEA, lw=0.8)
    ax.axvline(0, color=LINEA, lw=0.8)
    ax.set_xlim(-200, 200)
    ax.set_ylim(-200, 200)
    ax.set_aspect("equal")
    ax.set_xlabel("residuo del primer salto r₁ (px)")
    ax.set_ylabel("residuo del segundo salto r₂ (px)")
    ax.legend(fontsize=9, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(carpeta / "memoria-ar1.png")
    plt.close(fig)

    # 4) La predicción del tercer cuadro, sin memoria y con memoria (elipses de 2 σ)
    x2, y2 = centro(tri[1])
    x3, y3 = centro(tri[2])
    fig, ax = plt.subplots(figsize=(8.4, 5.0))
    ax.imshow(comp, cmap="gray", vmin=0, vmax=255)
    for p, col, nombre in ((p0, ORO, "sin memoria"), (p2, ACENTO, "con memoria")):
        cx, cy = a_img(x2 + p[0], y2 + p[1])
        ax.add_patch(Ellipse((cx, cy), 4 * p[2] / FX, 4 * p[3] / FY, fill=False, ec=col, lw=2.2))
        ax.plot(cx, cy, "+", ms=12, mew=2.2, color=col, label=f"predicción {nombre}: ± {p[2]:.1f} px")
    ax.plot(*a_img(x2, y2), "o", ms=7, color=ORO, mec="white", mew=1.2)
    ax.plot(*a_img(x3, y3), "o", ms=8, color=ROJO, mec="white", mew=1.2, label=f"dónde estaba en el cuadro {CUADRO_MOV + 2}")
    xa, ya = a_img(x2, y2)
    ax.set_xlim(xa - 90, comp.shape[1] + 80)              # la elipse puede salir de la imagen
    ax.set_ylim(ya + 230, ya - 190)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(fontsize=9.5, loc="lower left", framealpha=0.95)
    ax.set_title(f"desde el cuadro {CUADRO_MOV + 1}: elipses de 2 σ", fontsize=10.5, color=TINTA)
    fig.tight_layout()
    fig.savefig(carpeta / "prediccion-m4.png")
    plt.close(fig)

    # 5) La votación de desplazamientos
    h = voto["hist"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
    ext = (-W_T, W_T + CELDA, H_T + CELDA, -H_T)
    for ax, (x0, x1, y0, y1) in zip(axs, ((-W_T, W_T, -H_T, H_T), (200, 800, -150, 150))):
        ax.imshow(np.log1p(h), cmap="Blues", extent=ext, aspect="equal", interpolation="nearest")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.plot(voto["dx"], voto["dy"], "+", ms=14, mew=2.2, color=ROJO)
        ax.set_xlabel("desplazamiento en x (px)")
        ax.set_ylabel("desplazamiento en y (px)")
    axs[0].add_patch(Rectangle((200, -150), 600, 300, fill=False, ec=ROJO, lw=1.2, ls="--"))
    axs[0].set_title(f"{voto['votos']} votos (escala logarítmica)", fontsize=10.5, color=TINTA)
    axs[1].set_title(f"pico: ({voto['dx']:.1f}, {voto['dy']:.1f})", fontsize=10.5, color=TINTA)
    fig.tight_layout()
    fig.savefig(carpeta / "votos.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 10 guardadas en {carpeta}")


def figuras_leccion11(carpeta, cuadros, guardado, pistas, cajas, sub, pasos, vz, op, ids_p):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse, Rectangle
    estilo(plt)
    carpeta = Path(carpeta)
    ROJO, VERDE = "#b83a25", "#1f7a4d"
    col_p = {149: ACENTO, 150: ORO, 152: VERDE}
    comp = np.minimum.reduce([cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) for c in cuadros])
    a_img = lambda x, y: (x / FX, y / FY)

    # 1) Voraz contra óptima en el cuadro 355
    fig, axs = plt.subplots(2, 1, figsize=(9.5, 7.6))
    for ax, asig, titulo_ in ((axs[0], vz, "voraz"), (axs[1], op, "óptima (algoritmo húngaro)")):
        ax.imshow(comp, cmap="gray", vmin=0, vmax=255)
        for j in DETS_ASOC:
            b = cajas[j]
            x0, y0 = a_img(b[0], b[1])
            x1, y1 = a_img(b[2], b[3])
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=TINTA, lw=1.4, ls="--"))
            lugar = {2: (x0 + 2, y0 - 8, "left"), 3: (x0 + 2, y1 + 24, "left"), 4: (x1 + 6, (y0 + y1) / 2 + 30, "left")}[j]
            ax.text(lugar[0], lugar[1], f"det. {j}", fontsize=9.5, color=TINTA, ha=lugar[2],
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        for pid in PISTAS_ASOC:
            t = pistas[pid]
            x, y = centro(t.b)
            pr = prediccion(PERFIL, x, y, 1 + t.perdida, t.rx, t.ry)
            c = col_p[pid]
            ax.plot(*a_img(x, y), "o", ms=8, color=c, mec="white", mew=1.3)
            ax.text(*a_img(x - 10, y - 30), f"pista {pid}", color=c, fontsize=10, fontweight="bold", ha="center",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
            ax.add_patch(Ellipse(a_img(x + pr[0], y + pr[1]), 4 * pr[2] / FX, 4 * pr[3] / FY, fill=False, ec=c, lw=1.6))
        suma = 0.0
        for i, j in asig.items():
            pid = ids_p[i]
            if pid not in PISTAS_ASOC:
                continue
            g = guardado["G"][i, j]
            suma += g
            p0 = a_img(*centro(pistas[pid].b))
            p1 = a_img(*centro(cajas[j]))
            ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=col_p[pid], lw=2.2))
            ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 8, f"{g:.2f}", color=col_p[pid], fontsize=10,
                    ha="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=col_p[pid], lw=0.8))
        sin = [pid for pid in PISTAS_ASOC if pid not in {ids_p[i] for i in asig}]
        ax.set_title(f"{titulo_}: suma {suma:.2f}" + (f"; la pista {sin[0]} se queda sin pareja" if sin else ""),
                     fontsize=10.5, color=TINTA)
        ax.set_xlim(560, comp.shape[1] + 90)                 # la predicción de la pista 152 cae fuera
        ax.set_ylim(comp.shape[0] - 40, 455)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(carpeta / "asociacion-355.png", bbox_inches="tight")
    plt.close(fig)

    # 2) Colas pesadas
    z = np.linspace(0, 7, 300)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(z, -0.5 * z * z - np.log(2.5066), color=SUAVE, lw=2, ls="--", label="normal")
    ax.plot(z, [log_colas(q, 1.0) for q in z], color=ACENTO, lw=2.4, label="con colas: 95 % σ + 5 % 3σ")
    ax.set_xlabel("desvío respecto a la predicción (en σ)")
    ax.set_ylabel("log-densidad")
    ax.set_ylim(-26, 0.5)
    ax.axvline(5, color=ROJO, lw=1, ls=":")
    ax.text(5.08, -24.5, "puerta: 5 σ", color=ROJO, fontsize=9.5)
    ax.legend(frameon=False, fontsize=9.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(carpeta / "colas-pesadas.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 11 guardadas en {carpeta}")


def figuras_leccion12(carpeta, res, reales, cuadros, ej):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    estilo(plt)
    carpeta = Path(carpeta)
    ROJO = "#b83a25"
    a_img = lambda x, y: (x / FX, y / FY)

    # 1) El pez recuperado: oculto en una mancha doble y suelto en el cuadro siguiente
    fig, axs = plt.subplots(2, 1, figsize=(8, 5.6))
    for ax, k, caja, col, texto in ((axs[0], ej["kk"], ej["q"], ROJO, f"una mancha de {ej['q'][4]:.0f} px: "
                                     f"{ej['ra']:.2f} veces el área habitual de su pista"),
                                    (axs[1], ej["k"], ej["d"], ACENTO, f"suelto: {ej['d'][4]:.0f} px, una sola vista")):
        ax.imshow(cv2.cvtColor(cuadros[k], cv2.COLOR_BGR2GRAY), cmap="gray", vmin=0, vmax=255)
        x0, y0 = a_img(caja[0], caja[1])
        x1, y1 = a_img(caja[2], caja[3])
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=col, lw=2.2))
        ax.set_title(f"cuadro {k}: {texto}", fontsize=10, color=TINTA)
        ax.set_xlim(60, 1060)
        ax.set_ylim(300, 0)
        ax.set_xticks([])
        ax.set_yticks([])
    axs[0].plot(*a_img(ej["xp"], ej["yp"]), "+", ms=16, mew=2.4, color=ACENTO)
    axs[0].text(*a_img(ej["xp"] + 30, ej["yp"] + 40), "posición\nretropredicha", color=ACENTO, fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    fig.tight_layout()
    fig.savefig(carpeta / "oclusion-m8.png", bbox_inches="tight")
    plt.close(fig)

    # 2) Error de cada video
    nombres = sorted(res, key=lambda n: (n[0] != "m", reales[n], int(n[1:])))
    e = np.array([100 * (res[n]["total"] - reales[n]) / reales[n] for n in nombres])
    col = [ACENTO if n[0] == "m" else ORO for n in nombres]
    fig, ax = plt.subplots(figsize=(11.5, 3.8))
    ax.bar(range(len(e)), e, color=col, width=0.75)
    ax.axhline(0, color=SUAVE, lw=0.8)
    grupos = []
    for i, n in enumerate(nombres):
        g = ("lubinas" if n[0] == "m" else "carpines", reales[n])
        if not grupos or grupos[-1][0] != g:
            grupos.append([g, i, i])
        grupos[-1][2] = i
    for (esp, real), i0, i1 in grupos:
        ax.text((i0 + i1) / 2, 2.15, f"{real}", ha="center", fontsize=9, color=SUAVE)
        if i0:
            ax.axvline(i0 - 0.5, color=LINEA, lw=0.8)
    ax.set_ylim(-4, 2.5)
    ax.set_xticks([])
    ax.set_xlim(-0.8, len(e) - 0.2)
    ax.set_ylabel("error del conteo (%)")
    ax.bar([0], [0], color=ACENTO, label="lubinas (26 videos)")
    ax.bar([0], [0], color=ORO, label="carpines (26 videos)")
    ax.legend(frameon=False, fontsize=9.5, loc="lower right")
    ax.set_xlabel("videos, agrupados por el número real de peces (arriba)")
    fig.tight_layout()
    fig.savefig(carpeta / "error-videos.png")
    plt.close(fig)
    print(f"\nFiguras de la lección 12 guardadas en {carpeta}")


def figuras_leccion13(carpeta, cuenta, exp):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    estilo(plt)
    carpeta = Path(carpeta)

    # 1) La cuenta de m4, cuadro a cuadro
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.step(range(len(cuenta)), cuenta, where="post", color=ACENTO, lw=2, label="peces confirmados")
    ax.axhline(200, color=SUAVE, lw=1.2, ls="--", label="real: 200")
    ax.set_xlabel("cuadro de m4")
    ax.set_ylabel("cuenta")
    ax.set_xlim(0, len(cuenta) - 1)
    ax.set_ylim(0, 215)
    ax.legend(frameon=False, fontsize=9.5, loc="center left")
    fig.tight_layout()
    fig.savefig(carpeta / "cuenta-m4.png")
    plt.close(fig)

    # 2) Experimentos: cuánto cambia el conteo de las 6 lubinas de 800
    if exp:
        base = exp[0][1]
        nombres = [n for n, _ in exp[1:]][::-1]
        dif = [t - base for _, t in exp[1:]][::-1]
        fig, ax = plt.subplots(figsize=(8.5, 4.4))
        ax.barh(range(len(dif)), dif, color=ACENTO, height=0.6)
        for i, d in enumerate(dif):
            ax.text(d + (4 if d >= 0 else -4), i, f"{d:+d}".replace("-", "−"), va="center", ha="left" if d >= 0 else "right",
                    fontsize=9.5, color=TINTA)
        ax.axvline(0, color=SUAVE, lw=0.8)
        ax.set_yticks(range(len(dif)))
        ax.set_yticklabels(nombres)
        ax.set_xlim(min(dif) - 50, max(max(dif), 0) + 40)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}".replace("-", "−")))
        ax.set_xlabel(f"peces de diferencia con el contador tal como está ({base} de {int(GRUPO_EXPERIMENTOS) * 6})")
        fig.tight_layout()
        fig.savefig(carpeta / "experimentos.png")
        plt.close(fig)
    print(f"\nFiguras de la lección 13 guardadas en {carpeta}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", default=os.environ.get("FCDATAZJU", "FCDataZJU"),
                    help="carpeta FCDataZJU descomprimida")
    ap.add_argument("--figuras", help="carpeta donde guardar las figuras (opcional)")
    ap.add_argument("--web", help="carpeta donde guardar los datos de las aplicaciones interactivas (opcional)")
    ap.add_argument("--experimentos", action="store_true",
                    help="calcula los experimentos de la lección 13 (unos minutos más)")
    args = ap.parse_args()
    ruta = Path(args.datos) / VIDEO
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Descarga FCDataZJU de "
                         "https://doi.org/10.6084/m9.figshare.21601548.v2 e indica la carpeta con --datos.")
    cap = cv2.VideoCapture(str(ruta))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"OpenCV {cv2.__version__}, NumPy {np.__version__}")
    d = leccion1(cap, total, args.figuras)
    d2 = leccion2(d, args.figuras)
    d3 = leccion3(d2, recorte(d["gris"]), d2["F"], args.figuras)
    leccion4(cap, d, d2, d3, args.figuras, args.web)
    d5 = leccion5(d3, args.figuras)
    leccion6(args.datos, d2, d5, args.figuras)
    leccion7(args.datos, d2, d3, d5, args.figuras)
    leccion8(args.datos, d2, args.figuras)
    leccion9(args.datos, d2, args.figuras, args.web)
    d10 = leccion10(args.datos, args.figuras)
    leccion11(args.datos, d10, args.figuras)
    leccion12(args.datos, d10, args.figuras)
    leccion13(args.datos, args.figuras, args.experimentos)


if __name__ == "__main__":
    main()
