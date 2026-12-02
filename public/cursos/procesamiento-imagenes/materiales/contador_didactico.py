"""Contador didáctico de peces sin IA: el algoritmo completo del curso en un solo archivo.

Curso «Procesamiento digital de imágenes: contar peces sin IA» (Mel Sensei), lección 13. Es una versión
para leer del contador de Mel Capcha (https://github.com/Mel-Capcha-C/Fish_Counter_PDI): con los mismos
parámetros da los mismos conteos que él en los 52 videos de FCDataZJU.

Uso:
    python contador_didactico.py video.mp4
    python contador_didactico.py video.mp4 --pez carpin --real 500
    python contador_didactico.py video.mp4 --umbral 130 --sin-recuperar

Datos: FCDataZJU (Zhou, 2022, https://doi.org/10.6084/m9.figshare.21601548.v2), licencia CC BY 4.0.
Requiere: numpy, opencv-python, scipy.

Coordenadas: la segmentación y la separación trabajan en píxeles de la ROI; el seguimiento, en la ROI
estirada a 1280 × 720 (lección 10).
"""
import argparse
import math
from collections import deque

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment

# --- Parámetros (perfiles canal_fcdatazju y pez_lubina del contador) ------------------------------
LUBINA = dict(
    # Lecciones 1 a 3: ROI, fondo, campo plano y suavizado
    roi_x0=66, roi_y0=36, fondo_cuadros=60, nivel=200.0, gauss=3,
    # Lecciones 4 a 6: umbral, apertura, área mínima y objetos estáticos
    umbral=146, apertura=3, area_min=350, quietos_ventana=10, quietos_min=6, quietos_fraccion=0.6,
    # Lecciones 7 a 9: solidez, huecos, distancia y persistencia
    solidez_libre=0.94, hueco_max=60, umbral2=125, umbral3=105, razon=0.88, cima_min=7.5, area_cima=60,
    # Lección 10: modelo de movimiento
    c0=499.30775610688494, c1=203.193267626779, c2=-264.2565671983073, c3=35.375961377154425,
    c4=-274.4120955880478, sx=54.26900338485275, sx2=26.727726103499542, rho=0.8321242287064106,
    my=14.736842105263122, sy=20.288210526315776, sy2=10.761165358327887, rhoy=0.6559375657048443,
    # Lección 11: asociación
    slw=0.15779232161656512, slh=0.22138722729843924, pob_w=4.737556514639931, pob_sw=0.3764639718862855,
    pob_h=4.2412749080244625, pob_sh=0.44898594732604236, p_perdido=0.02, p_medio=0.004, max_perdidos=1,
    vistas_por_pez=2.8, margen_entrada=30.0, margen_salida=40.0, borde=4.0,
    # Lección 12: peces ocultos
    razon_clara=0.4, exceso=1.25, margen_oclusion=10.0, retro_salto=450.0,
)
# pez_carassius: igual salvo el movimiento y la talla, calibrados con carpines
CARPIN = dict(
    LUBINA, c0=468.1246416984113, c1=230.61734527496534, c2=-275.90837076871543, c3=-42.36285285957065,
    c4=-266.47034406912314, sx=62.204480772336304, sx2=34.329342943351556, rho=0.8876084485665046,
    my=3.1578947368420813, sy=24.97010526315793, sy2=13.314251754987698, rhoy=0.6437354421639877,
    slw=0.26600094596567686, slh=0.30338991921512415, pob_w=4.57755178686882, pob_sw=0.40584310574662236,
    pob_h=4.230619621427117, pob_sh=0.4260812655927669,
)
W, H = 1280, 720                     # coordenadas del seguimiento
VACIO = -1e6                         # puntaje de una pareja imposible


# === 1. Fondo y campo plano (lecciones 1 y 2) ========================================================
def recorte(gris, p):
    return gris[p["roi_y0"]:, p["roi_x0"]:]


def estimar_fondo(ruta, p):
    """Mediana de `fondo_cuadros` cuadros repartidos por todo el video."""
    cap = cv2.VideoCapture(str(ruta))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    elegidos = set(np.linspace(0, total - 1, p["fondo_cuadros"]).astype(int).tolist())
    muestras, k = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if k in elegidos:
            muestras.append(recorte(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), p))
        k += 1
    return np.median(np.stack(muestras), axis=0).astype(np.float32)


def preprocesar(gris, F, p):
    """Campo plano (el fondo pasa a gris `nivel`) y suavizado gaussiano (lecciones 2 y 3)."""
    plano = np.minimum(recorte(gris, p).astype(np.float32) * (p["nivel"] / np.maximum(F, 1.0)), 255)
    return cv2.GaussianBlur(plano.astype(np.uint8), (p["gauss"], p["gauss"]), 0)


# === 2. Segmentación (lecciones 4 a 6) ===============================================================
class Estaticos:
    """Una celda de 4 × 4 oscura en `quietos_min` de los últimos `quietos_ventana` cuadros no es un pez."""

    def __init__(self, p):
        self.p, self.hist = p, deque()

    def persistentes(self, forma):
        if not self.hist or sum(self.hist).max() < self.p["quietos_min"]:
            return None
        return cv2.resize((sum(self.hist) >= self.p["quietos_min"]).astype(np.uint8), forma[::-1],
                          interpolation=cv2.INTER_NEAREST)

    def guardar(self, binaria):
        h, w = binaria.shape
        self.hist.append((cv2.resize(binaria * 255, (w // 4, h // 4), interpolation=cv2.INTER_AREA) >= 128).astype(int))
        if len(self.hist) > self.p["quietos_ventana"]:
            self.hist.popleft()


def manchas(g, est, p):
    """Manchas de pez del cuadro: [(x, y, silueta, grises, área, bordes de la ROI que toca)]."""
    binaria = (g < p["umbral"]).astype(np.uint8)
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (p["apertura"], p["apertura"]))
    abierta = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cruz)
    n, lab, st, _ = cv2.connectedComponentsWithStats(abierta, connectivity=4)
    per = est.persistentes(g.shape) if p["quietos_ventana"] else None
    H_, W_ = g.shape
    L = []
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in st[i])
        if a < p["area_min"]:
            continue
        r = (lab[y:y + h, x:x + w] == i).astype(np.uint8)
        if per is not None and per[y:y + h, x:x + w][r > 0].mean() >= p["quietos_fraccion"]:
            continue                                     # objeto estático
        gr = np.where(r > 0, g[y:y + h, x:x + w], 255).astype(np.uint8)
        L.append((x, y, r, gr, a, (x <= 1, x + w >= W_ - 1, y <= 1, y + h >= H_ - 1)))
    est.guardar(binaria)
    return L


# === 3. Separación (lecciones 7 a 9) =================================================================
def solidez(r, area):
    c = max(cv2.findContours(r, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    return area / max(1.0, cv2.contourArea(cv2.convexHull(c)))


def rellenar_huecos(gr, p):
    o = gr.copy()
    h, w = gr.shape
    for T in (p["umbral"], p["umbral2"], p["umbral3"]):
        n, lab, st, _ = cv2.connectedComponentsWithStats((o >= T).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            x, y, a, b, c = (int(v) for v in st[i])
            if c <= p["hueco_max"] and x > 0 and y > 0 and x + a < w and y + b < h:
                o[lab == i] = 90                             # brillo cerrado y pequeño: es cuerpo
    return o


def campo_distancia(gris, toca, p):
    """Media de la distancia al fondo con los tres umbrales; el corte de la ROI no cuenta como fondo."""
    h, w = gris.shape
    izq, der, arr, aba = toca
    b = [12 if t else 1 for t in (arr, aba, izq, der)]
    tipo = cv2.BORDER_REPLICATE if any(toca) else cv2.BORDER_CONSTANT
    cruz = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    o = np.zeros((h, w), np.float32)
    umbrales = (p["umbral"], p["umbral2"], p["umbral3"])
    for T in umbrales:
        k = (gris < T).astype(np.uint8)
        if T < p["umbral"]:
            k = cv2.morphologyEx(k, cv2.MORPH_OPEN, cruz)
        q = cv2.copyMakeBorder(k, *b, tipo, value=0)
        for lado, t in zip((np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1]), (arr, aba, izq, der)):
            if not t:
                q[lado] = 0
        o += cv2.distanceTransform(q, cv2.DIST_L2, 5)[b[0]:b[0] + h, b[2]:b[2] + w]
    return o / len(umbrales)


def cimas(f, p, paso=0.4):
    """El agua baja: [(fila, col, razón)] de las cimas que son peces; la primera es la más alta."""
    f = cv2.copyMakeBorder(f, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    if f.max() <= 0:
        return []
    islas, aceptadas = [], []                            # isla: (altura de su cima, (fila, col), área)
    for t in np.arange(float(f.max()) - paso, 0.2, -paso):
        n, lab, st, _ = cv2.connectedComponentsWithStats((f > t).astype(np.uint8), connectivity=8)
        nuevas = []
        for i in range(1, n):
            dentro = sorted((c for c in islas if lab[c[1]] == i), key=lambda c: -c[0])
            if not dentro:                               # nace una cima
                x, y, w, h = st[i, :4]
                sub = np.where(lab[y:y + h, x:x + w] == i, f[y:y + h, x:x + w], 0)
                r, c = np.unravel_index(sub.argmax(), sub.shape)
                nuevas.append((float(sub[r, c]), (int(r + y), int(c + x)), int(st[i, 4])))
                continue
            for c in dentro[1:]:                         # se funden: ¿la menor era un pez aparte?
                if t < p["razon"] * c[0] and c[0] >= p["cima_min"] and c[2] >= p["area_cima"]:
                    aceptadas.append((*c[1], float(t / c[0])))
            nuevas.append((dentro[0][0], dentro[0][1], int(st[i, 4])))
        islas = nuevas
    if not islas:
        return []
    islas.sort(key=lambda c: -c[0])
    aceptadas += [(*c[1], 0.01) for c in islas[1:] if c[0] >= p["cima_min"] and c[2] >= p["area_cima"]]
    lista = [(*islas[0][1], min([q[2] for q in aceptadas], default=0.0))] + aceptadas
    return [(r - 1, c - 1, q) for r, c, q in lista]


def repartir(f, cs, silueta, paso=0.8):
    lab = np.zeros(f.shape, np.uint8)
    for i, (r, c, _) in enumerate(cs):
        cv2.circle(lab, (c, r), 2, i + 1, -1)
    lab[silueta == 0] = 0
    k8 = np.ones((3, 3), np.uint8)
    for t in [*np.arange(float(f.max()) - paso, 0, -paso), -1.0]:
        libres = (silueta > 0) & (lab == 0) & (f > t)
        while True:
            vecina = cv2.dilate(lab, k8)
            nuevos = libres & (vecina > 0)
            if not nuevos.any():
                break
            lab[nuevos] = vecina[nuevos]
            libres &= ~nuevos
    return lab


def detecciones(ms, p, fx, fy):
    """Filas: x0, y0, x1, y1 (coordenadas del seguimiento), área, razón de la separación."""
    L = []
    for x0, y0, r, gr, a, toca in ms:
        h, w = r.shape
        piezas = [(0, 0, w, h, a, 0.0)]
        if p["solidez_libre"] < 1 and solidez(r, a) <= p["solidez_libre"]:      # mancha sospechosa
            rel = rellenar_huecos(gr, p)
            silueta = ((gr < 255) | (rel < p["umbral"])).astype(np.uint8)
            f = campo_distancia(rel, toca, p)
            cs = cimas(f, p)
            if len(cs) >= 2:
                lab = repartir(f, cs, silueta)
                pz = []
                for j, (_, _, q) in enumerate(cs):
                    ys, xs = np.nonzero(lab == j + 1)
                    if len(xs):
                        pz.append((xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1, len(xs), q))
                piezas = pz or piezas
        for x, y, ww, hh, ar, q in piezas:
            x, y = x0 + x, y0 + y
            L.append([x * fx, y * fy, (x + ww) * fx, (y + hh) * fy, ar, q])
    return np.array(L, float).reshape(-1, 6)


# === 4. Seguimiento (lecciones 10 y 11) ==============================================================
def centro(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def salto(p, x, y):
    u, w = min(max(x, 0), 700) / 1000 - 0.3, y / 720 - 0.5
    return p["c0"] + p["c1"] * u + p["c2"] * u * u + p["c3"] * w + p["c4"] * w * w


def salto_medido(a, b, borde):
    """Salto en x y factor de incertidumbre; con una caja cortada se usa el lado que se ve en las dos."""
    izq, der = a[0] < borde, b[2] > W - borde
    if izq and der:
        return (b[0] + b[2] - a[0] - a[2]) / 2, 2.0
    if izq:
        return b[2] - a[2], 1.1
    if der:
        return b[0] - a[0], 1.1
    return (b[0] + b[2] - a[0] - a[2]) / 2, 1.0


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def log_colas(d, s):
    g = lambda q: np.exp(-0.5 * (d / q) ** 2) / (q * 2.5066)
    return float(np.log(0.95 * g(s) + 0.05 * g(3 * s) + 1e-12))


class Pista:
    def __init__(self, i, k, b):
        self.id, self.k, self.b = i, k, b
        self.rx = self.ry = None
        self.perdida, self.n = 0, 1


class Rastreador:
    def __init__(self, p):
        self.p, self.act, self.nid, self.confirmadas, self.tasa = p, [], 0, 0, 1.0

    def prediccion(self, t, pasos):
        p, (x, y) = self.p, centro(t.b)
        con = t.rx is not None
        dx = dy = 0.0
        for i in range(1, pasos + 1):                    # el residuo se olvida un factor ρ por paso
            dx += salto(p, x + dx, y + dy) + (p["rho"] ** i * t.rx if con else 0.0)
            dy += p["my"] + (p["rhoy"] ** i * t.ry if con else 0.0)
        s = pasos ** 0.75
        return dx, dy, (p["sx2"] if con else p["sx"]) * s, (p["sy2"] if con else p["sy"]) * s

    def p_visible(self, t, dx, sx):
        return min(max(Phi((W + self.p["margen_salida"] - centro(t.b)[0] - dx) / sx), 0.01), 0.995)

    def entrada(self, b):
        p, (x, y) = self.p, centro(b)
        v0 = salto(p, 0, y)
        s = 1 - Phi((x + p["margen_entrada"] - v0) / p["sx"])
        return float(np.log(max(self.tasa, 0.2) * max(s, p["p_medio"]) / (v0 * H)))

    def puntaje(self, t, pasos, b, ent, pr):
        """Log de la razón de verosimilitudes «mismo pez» / «otro pez» (lección 11)."""
        p = self.p
        dx, dy, sx, sy = pr
        pv = self.p_visible(t, dx, sx)
        d, inc = salto_medido(t.b, b, p["borde"])
        ddx, ddy = d - dx, centro(b)[1] - centro(t.b)[1] - dy
        if abs(ddx) > 5 * sx * inc or abs(ddy) > 6 * sy:
            return VACIO                                 # fuera de la puerta
        if pasos == 1:
            s = np.log(pv * (1 - p["p_perdido"])) - np.log(1 - pv + p["p_perdido"] * pv)
        else:
            s = np.log(p["p_perdido"] * pv) - np.log(0.5)
        s += log_colas(ddx, sx * inc) + log_colas(ddy, sy * inc) - ent
        if inc == 1.0 and t.b[0] > p["borde"]:           # la talla, solo con cajas enteras
            for lo, hi, sd, mu, sp in ((0, 2, p["slw"], p["pob_w"], p["pob_sw"]),
                                       (1, 3, p["slh"], p["pob_h"], p["pob_sh"])):
                lb, la = np.log(max(b[hi] - b[lo], 1.0)), np.log(max(t.b[hi] - t.b[lo], 1.0))
                s += log_colas(lb - la, sd) - log_colas(lb - mu, sp)
        return float(s)

    def paso(self, k, cajas):
        """Empareja las pistas con las detecciones del cuadro k; devuelve el id de cada detección."""
        p = self.p
        cand = [(t, 1 + t.perdida) for t in self.act]
        ids = [-1] * len(cajas)
        ent = [self.entrada(b) for b in cajas]
        G = np.full((len(cand), len(cajas)), VACIO)
        for i, (t, pasos) in enumerate(cand):
            pr = self.prediccion(t, pasos)
            for j, b in enumerate(cajas):
                G[i, j] = self.puntaje(t, pasos, b, ent[j], pr)
        usado = set()
        if G.size:
            for i, j in zip(*linear_sum_assignment(-np.maximum(G, 0))):      # algoritmo húngaro
                if G[i, j] <= 0:
                    continue
                t, pasos = cand[i]
                if pasos == 1:                           # memoria del residuo (AR(1))
                    d, _ = salto_medido(t.b, cajas[j], p["borde"])
                    x, y = centro(t.b)
                    t.rx = float(np.clip(d - salto(p, x, y), -3 * p["sx"], 3 * p["sx"]))
                    t.ry = float(np.clip(centro(cajas[j])[1] - y - p["my"], -3 * p["sy"], 3 * p["sy"]))
                t.k, t.b, t.perdida, t.n = k, cajas[j], 0, t.n + 1
                self.confirmadas += t.n == 2
                ids[j] = t.id
                usado.add(i)
        sig = []
        for i, (t, pasos) in enumerate(cand):
            if i in usado:
                sig.append(t)
                continue
            dx, _, sx, _ = self.prediccion(t, pasos)
            if t.perdida < p["max_perdidos"] and self.p_visible(t, dx, sx) > 0.3:
                t.perdida += 1                           # se la espera un cuadro más
                sig.append(t)
        nuevos = 0
        for j, b in enumerate(cajas):
            if ids[j] < 0:                               # un pez nuevo
                sig.append(Pista(self.nid, k, b))
                ids[j] = self.nid
                self.nid += 1
                nuevos += 1
        self.act = sig
        self.tasa = 0.7 * self.tasa + 0.3 * max(nuevos, len(cajas) / p["vistas_por_pez"])
        return ids


# === 5. Conteo (lección 12) ==========================================================================
def oculta(i, obs, dets, ids, p):
    """¿La pista i, de una sola vista, estuvo oculta en una detección vecina demasiado grande?"""
    cortada = lambda d: d[0] < p["borde"] or d[2] > W - p["borde"]
    k, j = obs[i][0]
    d = dets[k][j]
    if d[5] > p["razon_clara"]:
        return False
    x, y = centro(d)
    for sg in (1, -1):
        v = salto(p, x, y) if sg > 0 else salto(p, max(x - p["retro_salto"], 0), y)
        xp, yp = x + sg * v, y + sg * p["my"]
        if not -20 < xp < W + 20 or k + sg not in dets or not len(dets[k + sg]):
            continue
        q = dets[k + sg]
        en = ((q[:, 0] - p["sx"] < xp) & (xp < q[:, 2] + p["sx"]) &
              (q[:, 1] - p["margen_oclusion"] < yp) & (yp < q[:, 3] + p["margen_oclusion"]))
        for t in np.flatnonzero(en):
            if cortada(q[t]):
                continue
            otra = ids[k + sg][t]
            A = [dets[a][b][4] for a, b in obs[otra] if a != k + sg and not cortada(dets[a][b])]
            if A and q[t][4] >= p["exceso"] * np.median(A):
                return True
    return False


def contar_video(ruta, p, recuperar=True):
    """Cuenta los peces de un video. Devuelve un diccionario con el conteo y la cuenta cuadro a cuadro."""
    F = estimar_fondo(ruta, p)
    fy, fx = H / F.shape[0], W / F.shape[1]
    est, rastreador = Estaticos(p), Rastreador(p)
    dets, ids, obs, cuenta = {}, {}, {}, []
    cap = cv2.VideoCapture(str(ruta))
    k = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        g = preprocesar(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), F, p)
        dets[k] = detecciones(manchas(g, est, p), p, fx, fy)
        ids[k] = rastreador.paso(k, dets[k][:, :4])
        for j, i in enumerate(ids[k]):
            obs.setdefault(i, []).append((k, j))
        cuenta.append(rastreador.confirmadas)
        k += 1
    una = [i for i, o in obs.items() if len(o) == 1]
    recuperadas = sum(oculta(i, obs, dets, ids, p) for i in una) if recuperar else 0
    return dict(cuadros=k, detecciones=sum(len(d) for d in dets.values()), pistas=len(obs),
                confirmadas=rastreador.confirmadas, recuperadas=recuperadas,
                conteo=rastreador.confirmadas + recuperadas, cuenta=cuenta)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--pez", choices=["lubina", "carpin"], default="lubina")
    ap.add_argument("--real", type=int, help="número real de peces, para dar el error")
    ap.add_argument("--umbral", type=int, help="umbral global (146)")
    ap.add_argument("--area-min", type=int, help="área mínima de una mancha (350)")
    ap.add_argument("--razon", type=float, help="razón de la persistencia (0.88)")
    ap.add_argument("--sin-separar", action="store_true", help="no separa las manchas sospechosas")
    ap.add_argument("--sin-memoria", action="store_true", help="ρ = 0 y σ del primer salto: sin memoria AR(1)")
    ap.add_argument("--sin-recuperar", action="store_true", help="no recupera los peces ocultos")
    a = ap.parse_args()
    p = dict(LUBINA if a.pez == "lubina" else CARPIN)
    for clave, valor in (("umbral", a.umbral), ("area_min", a.area_min), ("razon", a.razon)):
        if valor is not None:
            p[clave] = valor
    if a.sin_separar:
        p["solidez_libre"] = 1.0
    if a.sin_memoria:                                    # cada salto se predice como el primero
        p.update(rho=0.0, rhoy=0.0, sx2=p["sx"], sy2=p["sy"])
    r = contar_video(a.video, p, recuperar=not a.sin_recuperar)
    print(f"{r['cuadros']} cuadros, {r['detecciones']} detecciones, {r['pistas']} pistas")
    print(f"confirmadas {r['confirmadas']} + recuperadas {r['recuperadas']} = {r['conteo']} peces")
    if a.real:
        print(f"real {a.real}: error {r['conteo'] - a.real:+d} ({100 * (r['conteo'] - a.real) / a.real:+.2f} %)")


if __name__ == "__main__":
    main()
