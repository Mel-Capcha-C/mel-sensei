# Bayes Filter for drone localization — 3Blue1Brown-style Manim CE scenes
#
# Render (low quality preview):
#   manim -pql bayes_filter_scenes.py BeliefIntro
#   manim -pql bayes_filter_scenes.py PredictUpdateCycle
#   manim -pql bayes_filter_scenes.py GaussianKalman
# Final quality: replace -pql with -pqh

from manim import *
import numpy as np

BG = "#1C1C2E"
BLUE_3B = "#58C4DD"
GOLD_3B = "#FFD700"

# ---------------------------------------------------------------------------
# Shared world model: a circular 20-cell corridor (cell 19 wraps to cell 0) with
# landmarks ("doors") the drone's downward camera can detect. Labels in Spanish,
# notation x_k, u_k, z_k, as on the Mel Sensei course.
# ---------------------------------------------------------------------------
N = 20
DOORS = [2, 7, 15]
P_HIT, P_FALSE = 0.6, 0.2          # p(z=door | door), p(z=door | no door)
MOVE = 5                            # commanded move, in cells
KERNEL = np.array([0.1, 0.8, 0.1])  # motion noise: under/overshoot by one cell

CELL_W = 0.6
BASE_Y = -2.6
BAR_SCALE = 5.0
DRONE_Y = 1.6                       # below the top-corner labels
EQ_Y = 2.55                         # formulas: own row between the step label and the drone


def normalize(p):
    return p / p.sum()


def likelihood_door():
    lik = np.full(N, P_FALSE)
    lik[DOORS] = P_HIT
    return lik


def predict(p):
    # p(x_k | u_k, x_{k-1}): advance MOVE-1, MOVE or MOVE+1 cells, wrapping around
    return sum(w * np.roll(p, MOVE + d) for d, w in zip((-1, 0, 1), KERNEL))


def cell_x(i):
    return (i - (N - 1) / 2) * CELL_W


class BayesBase(Scene):
    """Helpers shared by the histogram scenes."""

    def setup(self):
        self.camera.background_color = BG

    def make_bars(self, p, color=BLUE_3B, scale=BAR_SCALE):
        bars = VGroup()
        for i, v in enumerate(p):
            h = max(v * scale, 0.02)
            bar = Rectangle(width=CELL_W * 0.8, height=h,
                            fill_color=color, fill_opacity=0.85, stroke_width=0)
            bar.move_to([cell_x(i), BASE_Y + h / 2, 0])
            bars.add(bar)
        return bars

    def make_corridor(self):
        floor = Line([cell_x(0) - CELL_W / 2, BASE_Y, 0],
                     [cell_x(N - 1) + CELL_W / 2, BASE_Y, 0], color=WHITE)
        doors = VGroup(*[
            Rectangle(width=CELL_W * 0.7, height=0.35, color=GOLD_3B,
                      fill_opacity=0.3).move_to([cell_x(d), BASE_Y - 0.3, 0])
            for d in DOORS
        ])
        return floor, doors

    def make_drone(self, cell):
        body = RoundedRectangle(width=0.5, height=0.16, corner_radius=0.06,
                                color=WHITE, fill_opacity=1)
        arms = VGroup(*[Line(ORIGIN, 0.35 * d).shift(0.06 * UP)
                        for d in (LEFT + 0.4 * UP, RIGHT + 0.4 * UP)])
        rotors = VGroup(*[Ellipse(width=0.3, height=0.07, color=BLUE_3B)
                          .move_to(a.get_end()) for a in arms])
        drone = VGroup(body, arms, rotors)
        drone.move_to([cell_x(cell), DRONE_Y, 0])
        return drone


# ---------------------------------------------------------------------------
# Scene 1: "Where am I?" — belief as a histogram, uniform to start.
# ---------------------------------------------------------------------------
class BeliefIntro(BayesBase):
    def construct(self):
        # --- Title
        title = Text("¿Dónde está el dron?", font_size=44)
        self.play(Write(title))
        self.wait(1.5)
        self.play(title.animate.scale(0.6).to_corner(UL))

        # --- Corridor and doors
        floor, doors = self.make_corridor()
        door_lbl = Text("puertas (puntos de referencia)", font_size=22, color=GOLD_3B)
        door_lbl.next_to(doors, DOWN, buff=0.15)
        self.play(Create(floor), FadeIn(doors), FadeIn(door_lbl))
        self.wait(1)

        # --- Drone appears with a question mark
        drone = self.make_drone(DOORS[0])
        q = MathTex("?", font_size=60, color=RED).next_to(drone, RIGHT)
        self.play(FadeIn(drone, shift=DOWN), Write(q))
        self.wait(1.5)

        # --- Belief: uniform histogram
        uniform = normalize(np.ones(N))
        bars = self.make_bars(uniform)
        bel = MathTex(r"bel(x_0) = \tfrac{1}{20}", color=BLUE_3B)
        bel.to_corner(UR)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars],
                              lag_ratio=0.05), Write(bel))
        self.wait(2)

        # --- Key idea: area of the bars is always 1
        brace = Brace(bars, UP, color=WHITE)
        area = MathTex(r"\sum_{x_0} bel(x_0) = 1").next_to(brace, UP)
        self.play(GrowFromCenter(brace), Write(area))
        self.wait(2.5)
        self.play(FadeOut(brace), FadeOut(area), FadeOut(q))
        self.wait(2)


# ---------------------------------------------------------------------------
# Scene 2: two filter iterations (k = 1: hover + door; k = 2: +5 + door).
# ---------------------------------------------------------------------------
class PredictUpdateCycle(BayesBase):
    def construct(self):
        floor, doors = self.make_corridor()
        true_cell = DOORS[0]
        drone = self.make_drone(true_cell)
        belief = normalize(np.ones(N))
        bars = self.make_bars(belief)
        self.add(floor, doors, drone, bars)

        step_lbl = Text("k = 0: no sé dónde estoy", font_size=30).to_corner(UL)
        self.add(step_lbl)

        # --- k = 1: hover (prediction = previous belief), camera sees a door
        belief, bars, step_lbl = self.update_step(belief, bars, drone, step_lbl, 1)

        # --- k = 2: prediction "advance 5 cells"
        true_cell += MOVE
        belief, bars, step_lbl = self.predict_step(belief, bars, drone,
                                                   true_cell, step_lbl)

        # --- k = 2: measurement again — only one hypothesis survives
        belief, bars, step_lbl = self.update_step(belief, bars, drone, step_lbl, 2)

        # --- Highlight the peak
        peak = int(np.argmax(belief))
        ring = SurroundingRectangle(bars[peak], color=RED, buff=0.08)
        found = Text(f"más probable: celda {peak}", font_size=30, color=RED).next_to(ring, UP)
        self.play(Create(ring), Write(found))
        self.wait(2)

    # Update: posterior ∝ likelihood × prior
    def update_step(self, belief, bars, drone, step_lbl, k):
        what = "quieto, la cámara ve una puerta" if k == 1 else "corregir, la cámara ve una puerta"
        new_lbl = Text(f"k = {k}: {what}", font_size=30,
                       color=GOLD_3B).to_corner(UL)
        beam = DashedLine(drone.get_bottom(), [drone.get_x(), BASE_Y - 0.3, 0],
                          color=GOLD_3B)
        self.play(Transform(step_lbl, new_lbl), Create(beam))
        self.wait(1)

        lik = likelihood_door()
        lik_bars = self.make_bars(lik / lik.max() * 0.4, color=GOLD_3B)
        lik_bars.set_fill(opacity=0.5)
        lik_eq = MathTex(r"p(z_k \mid x_k)", color=GOLD_3B).to_edge(RIGHT, buff=0.5).set_y(EQ_Y)
        self.play(FadeIn(lik_bars), Write(lik_eq))
        self.wait(2)

        # Multiply (unnormalized) then renormalize
        unnorm = lik * belief
        mult_eq = MathTex(r"p(z_k\mid x_k)\,\overline{bel}(x_k)").to_edge(RIGHT, buff=0.5).set_y(EQ_Y)
        self.play(Transform(bars, self.make_bars(unnorm * 2.5)),
                  FadeOut(lik_bars), Transform(lik_eq, mult_eq))
        self.wait(2)

        belief = normalize(unnorm)
        norm_eq = MathTex(r"bel(x_k) = \eta\, p(z_k\mid x_k)\,\overline{bel}(x_k)",
                          color=BLUE_3B).to_edge(RIGHT, buff=0.5).set_y(EQ_Y)
        self.play(Transform(bars, self.make_bars(belief)),
                  Transform(lik_eq, norm_eq), FadeOut(beam))
        self.wait(2.5)
        self.play(FadeOut(lik_eq))
        return belief, bars, step_lbl

    # Predict: shift by motion command, blur by motion noise
    def predict_step(self, belief, bars, drone, true_cell, step_lbl):
        new_lbl = Text(f"k = 2: predecir, avanzar {MOVE} celdas", font_size=30,
                       color=BLUE_3B).to_corner(UL)
        self.play(Transform(step_lbl, new_lbl))

        shifted = np.roll(belief, MOVE)  # circular corridor
        pred_eq = MathTex(r"\overline{bel}(x_k) = \sum_{x_{k-1}} "
                          r"p(x_k \mid u_k, x_{k-1})\, bel(x_{k-1})"
                          ).scale(0.8).to_edge(RIGHT, buff=0.5).set_y(EQ_Y)
        self.play(drone.animate.move_to([cell_x(true_cell), DRONE_Y, 0]),
                  Transform(bars, self.make_bars(shifted)),
                  Write(pred_eq), run_time=2.5)
        self.wait(1)

        belief = predict(belief)
        blur = Text("el ruido del movimiento reparte la creencia", font_size=22)
        blur.next_to(pred_eq, DOWN, buff=0.2).align_to(pred_eq, RIGHT)
        self.play(Transform(bars, self.make_bars(belief)), FadeIn(blur))
        self.wait(2.5)
        self.play(FadeOut(pred_eq), FadeOut(blur))
        return belief, bars, step_lbl


# ---------------------------------------------------------------------------
# Scene 3: Gaussian special case — the Kalman filter in one picture.
# ---------------------------------------------------------------------------
class GaussianKalman(Scene):
    def construct(self):
        self.camera.background_color = BG
        axes = Axes(x_range=[-2, 10, 1], y_range=[0, 0.6, 0.1],
                    x_length=11, y_length=4.0,
                    axis_config={"include_numbers": True, "font_size": 20})
        axes.shift(0.1 * DOWN)
        xlab = axes.get_x_axis_label(MathTex("x"))
        self.play(Create(axes), Write(xlab))

        def gauss(mu, s, color):
            return axes.plot(lambda x: np.exp(-0.5 * ((x - mu) / s) ** 2)
                             / (s * np.sqrt(2 * np.pi)),
                             x_range=[-2, 10], color=color)

        # --- Prior
        mu0, s0 = 2.0, 1.5
        prior = gauss(mu0, s0, BLUE_3B)
        prior_lbl = MathTex(r"\text{prior } \mathcal{N}(\mu, \sigma^2)",
                            color=BLUE_3B).to_corner(UL)
        self.play(Create(prior), Write(prior_lbl))
        self.wait(2)

        # --- Measurement likelihood
        z, sr = 4.0, 1.0
        meas = gauss(z, sr, GOLD_3B)
        meas_lbl = MathTex(r"\text{measurement } \mathcal{N}(z, \sigma_r^2)",
                           color=GOLD_3B).next_to(prior_lbl, DOWN, aligned_edge=LEFT)
        self.play(Create(meas), Write(meas_lbl))
        self.wait(2)

        # --- Product of Gaussians is a narrower Gaussian
        var = (s0**2 * sr**2) / (s0**2 + sr**2)
        mu1 = (mu0 * sr**2 + z * s0**2) / (s0**2 + sr**2)
        post = gauss(mu1, np.sqrt(var), RED)
        post_eq = MathTex(r"\mu' = \mu + K(z-\mu),\quad K=\frac{\sigma^2}"
                          r"{\sigma^2+\sigma_r^2}").scale(0.8).to_corner(UR)
        self.play(TransformFromCopy(VGroup(prior, meas), post), Write(post_eq),
                  run_time=2.5)
        self.wait(2)
        narrower = Text("sharper than either!", font_size=26, color=RED)
        narrower.next_to(axes.c2p(mu1, 0.5), RIGHT)
        self.play(FadeIn(narrower))
        self.wait(2.5)

        # --- Predict: shift and widen
        self.play(FadeOut(prior), FadeOut(meas), FadeOut(narrower),
                  FadeOut(prior_lbl), FadeOut(meas_lbl))
        u, q = 3.0, 0.8
        pred = gauss(mu1 + u, np.sqrt(var + q**2), BLUE_3B)
        pred_eq = MathTex(r"\mu \leftarrow \mu + u,\quad "
                          r"\sigma^2 \leftarrow \sigma^2 + \sigma_q^2",
                          color=BLUE_3B).scale(0.8).next_to(post_eq, DOWN)
        self.play(Transform(post, pred), Write(pred_eq), run_time=2.5)
        self.wait(2)

        loop = Text("predict  →  update  →  predict  → …", font_size=30)
        loop.to_edge(DOWN)
        self.play(Write(loop))
        self.wait(2)
