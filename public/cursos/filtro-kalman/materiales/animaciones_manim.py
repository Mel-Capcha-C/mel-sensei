# Kalman filter course — Manim CE scenes (3Blue1Brown style), Mel Sensei.
#   manim -s -qh kalman_scenes.py KalmanCover     (still image for the course card)
from manim import *
import numpy as np

BG = "#1C1C2E"
BLUE_3B = "#58C4DD"
GOLD_3B = "#FFD700"


def ellipse(cov, k, color, center, scale, **kw):
    """k-sigma ellipse of a 2x2 covariance, in scene units."""
    lam, vec = np.linalg.eigh(np.array(cov, float))
    e = Ellipse(width=2 * k * np.sqrt(lam[1]) * scale, height=2 * k * np.sqrt(lam[0]) * scale, color=color, **kw)
    e.rotate(np.arctan2(vec[1, 1], vec[0, 1]))
    return e.move_to(center)


class KalmanCover(Scene):
    """Prediction (gold) and corrected belief (blue) from the course example:
    prediction mean [6, 6], covariance diag(2, 4); measurement z = [7, 7], Q = I."""

    def construct(self):
        self.camera.background_color = BG
        rng = np.random.default_rng(3)
        s = 0.55                                   # scene units per metre
        origin = np.array([-2.6, -0.35, 0])        # where (6, 6) is drawn, shifted for the layout
        to_scene = lambda p: origin + s * np.array([p[0] - 6, p[1] - 6, 0])

        pred_mu, pred_S = np.array([6, 6]), np.diag([2.0, 4.0])
        K = pred_S @ np.linalg.inv(pred_S + np.eye(2))
        post_mu = pred_mu + K @ (np.array([7, 7]) - pred_mu)
        post_S = (np.eye(2) - K) @ pred_S

        pts = rng.multivariate_normal(pred_mu, pred_S, 260)
        dots = VGroup(*[Dot(to_scene(p), radius=0.03, color=GOLD_3B, fill_opacity=0.45) for p in pts])
        pts2 = rng.multivariate_normal(post_mu, post_S, 160)
        dots2 = VGroup(*[Dot(to_scene(p), radius=0.03, color=BLUE_3B, fill_opacity=0.7) for p in pts2])

        pred = VGroup(ellipse(pred_S, 1, GOLD_3B, to_scene(pred_mu), s, stroke_width=4),
                      DashedVMobject(ellipse(pred_S, 2, GOLD_3B, to_scene(pred_mu), s, stroke_width=3), num_dashes=40))
        post = VGroup(ellipse(post_S, 1, BLUE_3B, to_scene(post_mu), s, stroke_width=5),
                      DashedVMobject(ellipse(post_S, 2, BLUE_3B, to_scene(post_mu), s, stroke_width=3), num_dashes=30))
        z = Cross(stroke_color=RED, stroke_width=6, scale_factor=0.18).move_to(to_scene([7, 7]))

        lab_pred = MathTex(r"\overline{bel}(x_k)", color=GOLD_3B, font_size=46).next_to(pred, UP, buff=0.1).shift(1.3 * LEFT)
        lab_post = MathTex(r"bel(x_k)", color=BLUE_3B, font_size=46).next_to(pred, RIGHT, buff=0.35).shift(0.25 * DOWN)
        lab_z = MathTex(r"z_k", color=RED, font_size=42).move_to(to_scene([9.4, 9.6]))
        lead = Line(lab_z.get_corner(DL) + 0.05 * (DOWN + LEFT), z.get_center() + 0.16 * (UP + RIGHT), color=RED, stroke_width=2)

        eqs = VGroup(
            MathTex(r"\overline{\mu}_k = A_k\mu_{k-1} + B_k u_k", font_size=40),
            MathTex(r"\overline{\Sigma}_k = A_k\Sigma_{k-1}A_k^T + R_k", font_size=40),
            MathTex(r"K_k = \overline{\Sigma}_k C_k^T (C_k\overline{\Sigma}_k C_k^T + Q_k)^{-1}", font_size=40),
            MathTex(r"\mu_k = \overline{\mu}_k + K_k (z_k - C_k\overline{\mu}_k)", font_size=40, color=BLUE_3B),
            MathTex(r"\Sigma_k = (I - K_k C_k)\overline{\Sigma}_k", font_size=40, color=BLUE_3B),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28).to_edge(RIGHT, buff=0.55).shift(0.2 * UP)
        eqs[:2].set_color(GOLD_3B)

        self.add(dots, dots2, pred, post, z, lead, lab_pred, lab_post, lab_z, eqs)
