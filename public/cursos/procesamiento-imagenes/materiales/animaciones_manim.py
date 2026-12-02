"""Animaciones del curso «Procesamiento digital de imágenes: contar peces sin IA» (Mel Sensei).

Estilo 3Blue1Brown con Manim Community Edition. Render (calidad alta):

    manim -qh animaciones_manim.py MedianaTemporal      # lección 2: la mediana temporal de un píxel (32 s)
    manim -qh animaciones_manim.py AguaQueBaja          # lección 9: persistencia de cimas en dos perfiles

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
