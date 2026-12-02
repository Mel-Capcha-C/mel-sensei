"""Animaciones del curso «Procesamiento digital de imágenes: contar peces sin IA» (Mel Sensei).

Estilo 3Blue1Brown con Manim Community Edition. Render (calidad alta):

    manim -qh animaciones_manim.py MedianaTemporal      # lección 2: la mediana temporal de un píxel (32 s)
    manim -qh animaciones_manim.py AguaQueBaja          # lección 9: persistencia de cimas en dos perfiles
    manim -qh animaciones_manim.py Asociacion           # lección 11: voraz contra algoritmo húngaro

Los números salen de escena.py (lección 2): las 60 muestras del píxel (75, 491) del video m4 de
FCDataZJU (Zhou, 2022, CC BY 4.0), tomadas en 60 cuadros repartidos entre el 0 y el 498.
"""
from manim import *
import numpy as np

BG = "#1C1C2E"
AZUL = "#58C4DD"
ORO = "#FFD700"
ROJO = "#F08068"

# --- Datos (salida de escena.py, «Lección 2: mediana frente a media») ---------
SERIE = [187, 186, 182, 187, 189, 185, 191, 186, 189, 182, 189, 188, 169, 179, 117, 188, 186, 189,
         188, 192, 192, 192, 189, 191, 191, 57, 88, 192, 192, 117, 192, 193, 192, 192, 191, 189,
         185, 191, 188, 188, 192, 187, 191, 192, 185, 186, 186, 182, 191, 191, 186, 188, 191, 188,
         186, 187, 188, 189, 189, 188]
FONDO = np.median(SERIE)                         # 188
ES_PEZ = [v < FONDO - 60 for v in SERIE]         # las 4 muestras en que pasa un pez
CUADROS = np.linspace(0, 498, 60).astype(int)    # cuadros del video usados

# --- Geometría ------------------------------------------------------------------
N = len(SERIE)
PASO = 0.18                       # distancia entre barras
ANCHO = 0.13
X0 = -6.2                         # centro de la primera barra
BASE_Y = -2.9
ESCALA = 5.4 / 255                # unidades de pantalla por nivel de gris (193 → y ≈ 1.2)
X_FIN = X0 + (N - 1) * PASO       # centro de la última barra (≈ 4.42)


def x_de(i):
    return X0 + i * PASO


def y_de(v):
    return BASE_Y + v * ESCALA


class MedianaTemporal(Scene):
    def setup(self):
        self.camera.background_color = BG

    def rotulo(self, texto):
        return Text(texto, font_size=30, color=WHITE).to_corner(UL, buff=0.45)

    def cambiar_rotulo(self, viejo, texto):
        nuevo = self.rotulo(texto)
        self.play(FadeOut(viejo, shift=UP * 0.2), FadeIn(nuevo, shift=UP * 0.2), run_time=0.8)
        return nuevo

    def linea(self, v, color, discontinua=True):
        a, b = [x_de(0) - 0.15, y_de(v), 0], [X_FIN + 0.15, y_de(v), 0]
        return DashedLine(a, b, color=color, stroke_width=3, dash_length=0.12) if discontinua else \
            Line(a, b, color=color, stroke_width=3)

    def construct(self):
        # 1) Las 60 muestras en el orden del video ---------------------------------
        rot = self.rotulo("Un píxel en 60 cuadros del video")
        base = Line([X0 - 0.3, BASE_Y, 0], [X_FIN + 0.3, BASE_Y, 0], color=GREY_B, stroke_width=2)
        marcas = VGroup()
        for v in (0, 100, 200):
            marcas.add(Line([X0 - 0.38, y_de(v), 0], [X0 - 0.28, y_de(v), 0], color=GREY_B, stroke_width=2),
                       Text(str(v), font_size=20, color=GREY_B).next_to([X0 - 0.4, y_de(v), 0], LEFT, buff=0.08))
        eje_gris = Text("gris", font_size=20, color=GREY_B).next_to(marcas, UP, buff=0.15)
        tiempo = VGroup(
            Text("cuadro 0", font_size=20, color=GREY_B).next_to([x_de(0), BASE_Y, 0], DOWN, buff=0.15),
            Text("cuadro 498", font_size=20, color=GREY_B).next_to([X_FIN, BASE_Y, 0], DOWN, buff=0.15),
        )
        flecha_t = Arrow([x_de(12), BASE_Y - 0.33, 0], [x_de(48), BASE_Y - 0.33, 0], buff=0,
                         color=GREY_B, stroke_width=2, max_tip_length_to_length_ratio=0.04)
        barras = VGroup(*[
            Rectangle(width=ANCHO, height=v * ESCALA, stroke_width=0,
                      fill_color=ROJO if p else AZUL, fill_opacity=0.95)
            .move_to([x_de(i), BASE_Y + v * ESCALA / 2, 0])
            for i, (v, p) in enumerate(zip(SERIE, ES_PEZ))
        ])
        self.play(FadeIn(rot), Create(base), FadeIn(marcas), FadeIn(eje_gris))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in barras], lag_ratio=0.04, run_time=3),
                  FadeIn(tiempo), GrowArrow(flecha_t))
        leyenda = VGroup(
            Square(0.22, fill_color=AZUL, fill_opacity=1, stroke_width=0),
            Text("fondo", font_size=22),
            Square(0.22, fill_color=ROJO, fill_opacity=1, stroke_width=0),
            Text("pasa un pez", font_size=22),
        ).arrange(RIGHT, buff=0.15)
        leyenda[2].shift(RIGHT * 0.3)
        leyenda[3].shift(RIGHT * 0.3)
        leyenda.next_to(rot, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(FadeIn(leyenda))
        self.play(*[Indicate(b, color=ROJO, scale_factor=1.15) for b, p in zip(barras, ES_PEZ) if p])
        self.wait(1.5)

        # 2) La media ---------------------------------------------------------------
        rot = self.cambiar_rotulo(rot, "La media: cada pez tira hacia abajo")
        media = float(np.mean(SERIE))
        l_media = self.linea(media, WHITE)
        t_media = Text(f"media {media:.2f}", font_size=24, color=WHITE) \
            .next_to([X_FIN + 0.2, y_de(media), 0], RIGHT, buff=0.15).shift(DOWN * 0.2)
        self.play(Create(l_media), run_time=1.5)
        self.play(FadeIn(t_media))
        self.wait(2)

        # 3) Ordenar ----------------------------------------------------------------
        rot = self.cambiar_rotulo(rot, "Ordenar los 60 valores")
        orden = np.argsort(SERIE, kind="stable")          # orden[j] = muestra que va al puesto j
        puesto = np.empty(N, int)
        puesto[orden] = np.arange(N)
        nuevo_t = VGroup(
            Text("puesto 1", font_size=20, color=GREY_B).next_to([x_de(0), BASE_Y, 0], DOWN, buff=0.15),
            Text("puesto 60", font_size=20, color=GREY_B).next_to([X_FIN, BASE_Y, 0], DOWN, buff=0.15),
        )
        self.play(*[b.animate.move_to([x_de(puesto[i]), b.get_center()[1], 0]) for i, b in enumerate(barras)],
                  Transform(tiempo, nuevo_t), FadeOut(flecha_t), run_time=3)
        self.wait(1)
        pez_izq = VGroup(*[barras[i] for i in orden[:4]])
        llave_pez = Brace(pez_izq, DOWN, color=ROJO, buff=0.45)
        t_pez = Text("4 muestras de pez", font_size=22, color=ROJO).next_to(llave_pez, DOWN, buff=0.1) \
            .align_to(llave_pez, LEFT)
        self.play(GrowFromCenter(llave_pez), FadeIn(t_pez))
        self.wait(1.5)

        # 4) La mediana: puestos 30 y 31 --------------------------------------------
        rot = self.cambiar_rotulo(rot, "La mediana: el valor del medio")
        medio = VGroup(barras[orden[29]], barras[orden[30]])
        self.play(*[b.animate.set_fill(ORO) for b in medio], run_time=1)
        llave_m = Brace(medio, UP, color=ORO, buff=0.15)
        t_m = Text(f"puestos 30 y 31: {SERIE[orden[29]]} y {SERIE[orden[30]]}", font_size=22, color=ORO) \
            .next_to(llave_m, UP, buff=0.1)
        self.play(GrowFromCenter(llave_m), FadeIn(t_m))
        self.wait(1)
        l_med = self.linea(FONDO, ORO, discontinua=False)
        t_med = Text(f"mediana {FONDO:.0f}", font_size=24, color=ORO, weight=BOLD) \
            .next_to([X_FIN + 0.2, y_de(FONDO), 0], RIGHT, buff=0.15).shift(UP * 0.2)
        self.play(Create(l_med), FadeIn(t_med), run_time=1.5)
        self.wait(2)

        # 5) La regla -----------------------------------------------------------------
        rot = self.cambiar_rotulo(rot, "Menos de la mitad de pez: la mediana es fondo")
        formula = MathTex(r"F(x, y) = \text{mediana de las 60 muestras}", font_size=40, color=ORO) \
            .next_to(rot, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(FadeOut(leyenda), Write(formula), run_time=2)
        self.wait(2)


# =============================================================================
# Lección 9: el agua que baja (persistencia de cimas)
# Perfiles y eventos: salida de escena.py, «Lección 9: dos colinas a mano».
#   bajo:  [0, 4, 9, 14, 10, 5, 9, 13, 9, 4, 0]   nace 14 en t = 13.6, nace 13 en 12.8, se funden en 4.8
#   alto:  [0, 4, 9, 14, 13.5, 12.5, 13, 9, 4, 0] nace 14 en 13.6, nace 13 en 12.8, se funden en 12.4
# =============================================================================
PERFIL_BAJO = [0, 4, 9, 14, 10, 5, 9, 13, 9, 4, 0]
PERFIL_ALTO = [0, 4, 9, 14, 13.5, 12.5, 13, 9, 4, 0, 0]       # un 0 más para tener la misma longitud
RAZON = 0.88
AGUA = "#2E6F9E"


class AguaQueBaja(Scene):
    def setup(self):
        self.camera.background_color = BG

    def rotulo(self, texto):
        return Text(texto, font_size=30, color=WHITE).to_corner(UL, buff=0.45)

    def cambiar_rotulo(self, viejo, texto):
        nuevo = self.rotulo(texto)
        self.play(FadeOut(viejo, shift=UP * 0.2), FadeIn(nuevo, shift=UP * 0.2), run_time=0.8)
        return nuevo

    def construct(self):
        ax = Axes(x_range=[0, 10, 1], y_range=[0, 15, 5], x_length=10.5, y_length=4.3,
                  axis_config=dict(color=GREY_B, include_tip=False),
                  y_axis_config=dict(numbers_to_include=[0, 5, 10, 15], font_size=22)).shift(DOWN * 1.15)
        perfil = list(PERFIL_BAJO)
        t = ValueTracker(0.0)

        def y_en(x):
            i = min(int(np.floor(x)), len(perfil) - 2)
            return perfil[i] + (perfil[i + 1] - perfil[i]) * (x - i)

        xs = np.linspace(0, 10, 801)

        def curva():
            return VMobject(stroke_color=GREY_A, stroke_width=3).set_points_as_corners(
                [ax.c2p(i, v) for i, v in enumerate(perfil)])

        def agua():
            nivel = t.get_value()
            g = VGroup()
            debajo = [y_en(x) < nivel for x in xs]
            i = 0
            while i < len(xs):
                if not debajo[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < len(xs) and debajo[j + 1]:
                    j += 1
                pts = [ax.c2p(x, y_en(x)) for x in xs[i:j + 1]]
                pts += [ax.c2p(xs[j], nivel), ax.c2p(xs[i], nivel)]
                g.add(Polygon(*pts, stroke_width=0, fill_color=AGUA, fill_opacity=0.55))
                i = j + 1
            return g

        def islas():
            nivel = t.get_value()
            g = VGroup()
            if nivel < 0.05:                     # sin agua no hay islas que marcar
                return g
            arriba = [y_en(x) > nivel for x in xs]
            i = 0
            while i < len(xs):
                if not arriba[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < len(xs) and arriba[j + 1]:
                    j += 1
                tramo = xs[i:j + 1]
                alto = max(y_en(x) for x in tramo)
                color = AZUL if abs(alto - max(perfil)) < 1e-6 else ORO
                g.add(VMobject(stroke_color=color, stroke_width=7).set_points_as_corners(
                    [ax.c2p(x, y_en(x)) for x in tramo]))
                i = j + 1
            return g

        nivel_txt = always_redraw(lambda: MathTex(f"t = {t.get_value():.1f}", font_size=36, color=AZUL)
                                  .to_corner(UR, buff=0.5))

        # 1) Dos colinas -----------------------------------------------------------
        rot = self.rotulo("Dos colinas, un paso entre ellas")
        c = curva()
        self.play(FadeIn(rot), Create(ax), run_time=1.2)
        self.play(Create(c), run_time=1.5)
        et = VGroup(
            MathTex("14", font_size=30).next_to(ax.c2p(3, 14), UP, buff=0.12),
            MathTex("13", font_size=30).next_to(ax.c2p(7, 13), UP, buff=0.12),
            Text("paso: 5", font_size=22, color=GREY_A).next_to(ax.c2p(5, 5), DOWN, buff=0.45),
        )
        self.play(FadeIn(et))
        self.wait(1)

        # 2) El agua sube y empieza a bajar ----------------------------------------
        rot = self.cambiar_rotulo(rot, "Inundamos el relieve y bajamos el agua")
        w = always_redraw(agua)
        isl = always_redraw(islas)
        self.add(w, isl, nivel_txt)
        self.play(t.animate.set_value(14.0), run_time=1.5)
        self.wait(0.5)
        self.play(t.animate.set_value(13.6), run_time=0.8)
        n14 = VGroup(Dot(ax.c2p(3, 14), color=AZUL, radius=0.09),
                     Text("nace la cima de 14", font_size=22, color=AZUL).next_to(ax.c2p(3, 14), LEFT, buff=0.3))
        self.play(FadeIn(n14))
        self.play(t.animate.set_value(12.8), run_time=1)
        n13 = VGroup(Dot(ax.c2p(7, 13), color=ORO, radius=0.09),
                     Text("nace la cima de 13", font_size=22, color=ORO).next_to(ax.c2p(7, 13), RIGHT, buff=0.3))
        self.play(FadeIn(n13))
        self.wait(1)
        self.play(t.animate.set_value(5.2), run_time=3.5, rate_func=linear)
        self.wait(0.5)
        self.play(t.animate.set_value(4.8), run_time=0.6)
        fusion = Circle(radius=0.28, color=ROJO, stroke_width=4).move_to(ax.c2p(5, 5))
        self.play(Create(fusion))
        formula = MathTex(r"\text{se funden en } t = 4.8:\quad \frac{4.8}{13} = 0.369 < 0.88",
                          font_size=36, color=ORO).next_to(rot, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(Write(formula), run_time=1.5)
        veredicto = Text("dos peces", font_size=28, color=ORO, weight=BOLD).next_to(formula, RIGHT, buff=0.4)
        self.play(FadeIn(veredicto, shift=LEFT * 0.2))
        self.wait(2)

        # 3) Con un paso alto -------------------------------------------------------
        rot = self.cambiar_rotulo(rot, "Con un paso alto")
        self.play(FadeOut(formula), FadeOut(veredicto), FadeOut(fusion), FadeOut(n14), FadeOut(n13), FadeOut(et),
                  t.animate.set_value(0.0), run_time=1)
        nueva = VMobject(stroke_color=GREY_A, stroke_width=3).set_points_as_corners(
            [ax.c2p(i, v) for i, v in enumerate(PERFIL_ALTO)])
        self.play(Transform(c, nueva), run_time=1.2)
        perfil[:] = PERFIL_ALTO
        et2 = VGroup(
            MathTex("14", font_size=30).next_to(ax.c2p(3, 14), UP, buff=0.12),
            MathTex("13", font_size=30).next_to(ax.c2p(6, 13), UP, buff=0.12),
            Text("paso: 12.5", font_size=22, color=GREY_A).next_to(ax.c2p(5, 12.5), DOWN, buff=0.45),
        )
        self.play(FadeIn(et2))
        self.play(t.animate.set_value(13.6), run_time=1.2)
        self.play(t.animate.set_value(12.8), run_time=0.8)
        self.wait(0.5)
        self.play(t.animate.set_value(12.4), run_time=0.6)
        fusion = Circle(radius=0.28, color=ROJO, stroke_width=4).move_to(ax.c2p(5, 12.5))
        self.play(Create(fusion))
        formula = MathTex(r"\text{se funden en } t = 12.4:\quad \frac{12.4}{13} = 0.954 \ge 0.88",
                          font_size=36, color=GREY_A).next_to(rot, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(Write(formula), run_time=1.5)
        veredicto = Text("un pez", font_size=28, color=AZUL, weight=BOLD).next_to(formula, RIGHT, buff=0.4)
        self.play(FadeIn(veredicto, shift=LEFT * 0.2))
        self.wait(2)

        # 4) La regla ---------------------------------------------------------------
        rot = self.cambiar_rotulo(rot, "La regla del contador")
        regla = MathTex(r"\text{pez aparte si}\quad \frac{t}{c} < 0.88,\quad c \ge 7.5,\quad \text{área} \ge 60",
                        font_size=36, color=ORO).next_to(rot, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(FadeOut(formula), FadeOut(veredicto), FadeOut(fusion), Write(regla), run_time=1.8)
        self.wait(2)


# --- Lección 11: asociación (salida de escena.py, «el cuadro 355 de m4») ----------
# Pistas del cuadro 354: (id, centro, predicción del centro en el 355), coordenadas 1280 × 720
PISTAS = [(149, (631.6, 612.1), (1101.8, 607.5)),
          (150, (731.7, 580.0), (1243.4, 582.0)),
          (152, (721.7, 633.7), (1296.3, 613.9))]
SIGMA = (26.7, 10.8)                                   # σ de la predicción en x y en y (con memoria)
DETS = [(2, (1163.5, 600.5)), (3, (1116.6, 612.1)), (4, (1243.1, 587.4))]
PUNTAJES = [[12.93, 10.19, None], [10.38, 2.93, 12.19], [0.07, None, 7.98]]
PASOS_HUNGARO = [
    ("coste = −puntaje (0 si imposible)", [[-12.93, -10.19, 0], [-10.38, -2.93, -12.19], [-0.07, 0, -7.98]]),
    ("restar el mínimo de cada fila", [[0, 2.74, 12.93], [1.81, 9.26, 0], [7.91, 7.98, 0]]),
    ("restar el mínimo de cada columna", [[0, 0, 12.93], [1.81, 6.52, 0], [7.91, 5.24, 0]]),
    ("ajustar: −1.81 libres, +1.81 en el cruce", [[0, 0, 14.74], [0, 4.71, 0], [6.10, 3.43, 0]]),
]
VERDE = "#83C167"


class Asociacion(Scene):
    """Cuadro 355 de m4: tres pistas, tres detecciones; la elección voraz y la del algoritmo húngaro."""

    def rotulo(self, texto):
        return Text(texto, font_size=30, color=WHITE).to_corner(UL, buff=0.45)

    @staticmethod
    def P(x, y):                                      # canal → pantalla (vertical ×3 para separar los peces)
        return np.array([(x - 960) * 0.016, -(y - 600) * 0.048 - 0.3, 0])

    def celdas(self, valores, origen, fmt="{:.2f}", color=WHITE):
        g = VGroup()
        for i, fila in enumerate(valores):
            for j, v in enumerate(fila):
                t = r"\text{---}" if v is None else fmt.format(v + 0.0)
                m = MathTex(t, font_size=34, color=color)
                m.move_to(origen + np.array([1.45 * j, -0.75 * i, 0]))
                g.add(m)
        return g

    def construct(self):
        self.camera.background_color = BG
        colores = [AZUL, ORO, VERDE]

        # 1) Predicciones y detecciones
        r = self.rotulo("m4, del cuadro 354 al 355")
        self.play(Write(r))
        salida = DashedLine(self.P(1280, 545), self.P(1280, 670), color=GREY_B)
        t_sal = Text("salida", font_size=22, color=GREY_B).next_to(salida, UP, buff=0.1)
        nota = Text("(escala vertical ×3)", font_size=20, color=GREY_B).to_corner(DL, buff=0.4)
        self.play(Create(salida), FadeIn(t_sal), FadeIn(nota))
        puntos, flechas, elipses, nombres = VGroup(), VGroup(), VGroup(), VGroup()
        for (pid, c, pr), col in zip(PISTAS, colores):
            d = Dot(self.P(*c), radius=0.1, color=col)
            n = Text(str(pid), font_size=24, color=col).next_to(d, LEFT, buff=0.15)
            e = Ellipse(width=4 * SIGMA[0] * 0.016, height=4 * SIGMA[1] * 0.048, color=col).move_to(self.P(*pr))
            f = Arrow(self.P(*c), self.P(*pr), buff=0.1, color=col, stroke_width=3, max_tip_length_to_length_ratio=0.04)
            puntos.add(d)
            nombres.add(n)
            elipses.add(e)
            flechas.add(f)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in puntos], lag_ratio=0.2), FadeIn(nombres))
        self.play(Transform(r, self.rotulo("Cada pista predice su salto")))
        self.play(LaggedStart(*[GrowArrow(f) for f in flechas], lag_ratio=0.2), run_time=2)
        self.play(LaggedStart(*[Create(e) for e in elipses], lag_ratio=0.2))
        dets = VGroup()
        for j, c in DETS:
            sq = Square(0.22, color=WHITE, fill_opacity=0.9).move_to(self.P(*c))
            sq.add(Text(str(j), font_size=22, color=WHITE).next_to(sq, DOWN, buff=0.12))
            dets.add(sq)
        self.play(Transform(r, self.rotulo("Llegan tres detecciones: ¿cuál es cuál?")))
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dets], lag_ratio=0.2))
        self.wait(2)

        # 2) Grafo y matriz de puntajes
        self.play(FadeOut(VGroup(salida, t_sal, nota, flechas, elipses, puntos, nombres, dets)))
        self.play(Transform(r, self.rotulo("Un puntaje por pareja (— = imposible)")))
        izq = [np.array([-5.6, 1.2 - 1.2 * i, 0]) for i in range(3)]
        der = [np.array([-2.6, 1.2 - 1.2 * i, 0]) for i in range(3)]
        nodos_p = VGroup(*[VGroup(Dot(izq[i], radius=0.12, color=colores[i]),
                                  Text(str(PISTAS[i][0]), font_size=26, color=colores[i]).next_to(izq[i], LEFT))
                           for i in range(3)])
        nodos_d = VGroup(*[VGroup(Square(0.24, color=WHITE, fill_opacity=0.9).move_to(der[j]),
                                  Text(f"det. {DETS[j][0]}", font_size=24).next_to(der[j], RIGHT))
                           for j in range(3)])
        aristas = {}
        for i in range(3):
            for j in range(3):
                if PUNTAJES[i][j] is not None:
                    aristas[(i, j)] = Line(izq[i], der[j], color=GREY_C, stroke_width=2)
        origen = np.array([1.6, 1.2, 0])
        tabla = self.celdas(PUNTAJES, origen)
        cab_c = VGroup(*[Text(f"det. {DETS[j][0]}", font_size=22, color=GREY_B).move_to(origen + np.array([1.45 * j, 0.7, 0]))
                         for j in range(3)])
        cab_f = VGroup(*[Text(str(PISTAS[i][0]), font_size=24, color=colores[i]).move_to(origen + np.array([-1.1, -0.75 * i, 0]))
                         for i in range(3)])
        self.play(FadeIn(nodos_p), FadeIn(nodos_d), *[Create(a) for a in aristas.values()])
        self.play(FadeIn(cab_c), FadeIn(cab_f), Write(tabla))
        self.wait(1.5)

        def celda(i, j):
            return tabla[3 * i + j]

        # 3) Voraz
        self.play(Transform(r, self.rotulo("Voraz: la mejor pareja primero")))
        elegidas = []
        for (i, j) in ((0, 0), (1, 2)):
            caja = SurroundingRectangle(celda(i, j), color=ROJO, buff=0.1)
            self.play(Create(caja), aristas[(i, j)].animate.set_color(ROJO).set_stroke(width=6))
            otros = [celda(i, q) for q in range(3) if q != j] + [celda(q, j) for q in range(3) if q != i]
            self.play(*[m.animate.set_opacity(0.25) for m in otros])
            elegidas.append(caja)
        falta = Text("152: sin pareja", font_size=26, color=ROJO).move_to(np.array([-4.1, -2.3, 0]))
        suma_v = MathTex(r"\text{voraz: } 12.93 + 12.19 = 25.12", font_size=36, color=ROJO).move_to(np.array([3.0, -1.5, 0]))
        self.play(Indicate(nodos_p[2], color=ROJO), Write(falta))
        self.play(Write(suma_v))
        self.wait(2)
        self.play(FadeOut(VGroup(*elegidas, falta)), *[m.animate.set_opacity(1) for m in tabla],
                  *[a.animate.set_color(GREY_C).set_stroke(width=2) for a in aristas.values()],
                  suma_v.animate.scale(0.7).to_corner(DL, buff=0.45))

        # 4) Algoritmo húngaro
        self.play(Transform(r, self.rotulo("Algoritmo húngaro: el mejor conjunto")))
        paso_txt = None
        for k, (nombre, M) in enumerate(PASOS_HUNGARO):
            nueva = self.celdas(M, origen, color=WHITE)
            t = Text(nombre, font_size=24, color=ORO).move_to(np.array([3.05, -1.5, 0]))
            anim = [Transform(tabla, nueva)]
            anim.append(Transform(paso_txt, t) if paso_txt else FadeIn(t))
            self.play(*anim, run_time=1.5)
            paso_txt = paso_txt or t
            if k == 2:                                    # 2 líneas tapan todos los ceros: hace falta ajustar
                fila = Line(origen + np.array([-0.6, 0, 0]), origen + np.array([3.5, 0, 0]), color=ORO, stroke_width=6).set_opacity(0.6)
                col = Line(origen + np.array([2.9, 0.35, 0]), origen + np.array([2.9, -1.85, 0]), color=ORO, stroke_width=6).set_opacity(0.6)
                dos = Text("2 líneas < 3: ajustar", font_size=24, color=ORO).move_to(np.array([3.05, -2.1, 0]))
                self.play(Create(fila), Create(col), FadeIn(dos))
                self.wait(1.5)
                self.play(FadeOut(VGroup(fila, col, dos)))
            self.wait(1)
        asign = [(2, 2), (1, 0), (0, 1)]                  # se empieza por la fila con un solo cero
        cajas = VGroup()
        for i, j in asign:
            c = SurroundingRectangle(celda(i, j), color=VERDE, buff=0.1)
            cajas.add(c)
            self.play(Create(c), aristas[(i, j)].animate.set_color(VERDE).set_stroke(width=6), run_time=0.8)
        suma_h = MathTex(r"10.19 + 10.38 + 7.98 = 28.55", font_size=36, color=VERDE).move_to(np.array([3.05, -2.2, 0]))
        self.play(Transform(paso_txt, Text("una asignación de ceros: óptima", font_size=24, color=VERDE).move_to(np.array([3.05, -1.5, 0]))),
                  Write(suma_h))
        self.wait(1.5)
        self.play(Transform(r, self.rotulo("Óptimo de la suma, no de cada pareja")))
        self.wait(2)
