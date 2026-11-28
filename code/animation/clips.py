"""Text-free, square animation tiles (box content only) for the book website.
Render:  manim --disable_caching clips.py C5_DarkAges   (config below sets 1080x1080, 30 fps)
"""
from manim import *
import numpy as np

S = 5.6  # side of the square box in scene units = whole frame
config.pixel_width = 1080
config.pixel_height = 1080
config.frame_width = S
config.frame_height = S
config.frame_rate = 30
config.background_color = "#05060f"

FR = "frames_hd/"
C = ORIGIN
rng = np.random.default_rng(3)


def rgba(a):
    return np.concatenate([a, np.full(a.shape[:-1] + (1,), 255, np.uint8)], axis=-1)


def img(arr, size=S):
    m = ImageMobject(arr)
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
    return m.set_height(size).move_to(C)


def full(color, opacity):
    return Square(S * 1.02, stroke_width=0, fill_color=color, fill_opacity=opacity)


def source_glows(srcs, scale=1.0, color="#e8f4ff"):
    srcs = srcs[(srcs[:, 0] > 0.03) & (srcs[:, 0] < 0.97) & (srcs[:, 1] > 0.03) & (srcs[:, 1] < 0.97)]
    g = VGroup()
    for fx, fy, w in srcs:
        x, y = -S / 2 + fy * S, S / 2 - fx * S
        r = (0.03 + 0.05 * w) * scale
        g.add(VGroup(*[Circle(radius=r * f, stroke_width=0, fill_color=color, fill_opacity=o)
                       for f, o in [(3.0, 0.08), (1.8, 0.22), (1.0, 1.0)]]).move_to([x, y, 0]))
    return g


# ---------------------------------------------------------------------------
class C1_Inflation(Scene):
    def construct(self):
        im = img(np.load(FR + "inflation.npy")).set_height(0.02)
        glow = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#ffe9a8", fill_opacity=o)
                        for r, o in [(0.25, 0.08), (0.12, 0.25), (0.05, 1.0)]])
        self.play(FadeIn(glow, scale=0.3), run_time=1.0)
        self.wait(0.6)
        self.add(im)
        self.play(FadeOut(glow, run_time=0.4), im.animate(run_time=3.2, rate_func=lambda t: (np.exp(7 * t) - 1) / (np.exp(7) - 1)).set_height(S))
        self.play(im.animate.scale(1.08), run_time=4.0, rate_func=linear)


# ---------------------------------------------------------------------------
class C2_Nucleosynthesis(Scene):
    def construct(self):
        n_p, n_n, n_he = 84, 12, 6
        n = n_p + n_n
        half = S / 2 - 0.25
        base0 = np.zeros((n, 3))
        base0[:, :2] = rng.uniform(-half, half, (n, 2))
        base1 = base0.copy()
        centers = rng.uniform(-half + 0.3, half - 0.3, (n_he, 2))
        off = 0.075 * np.array([[-1, -1], [1, 1], [-1, 1], [1, -1]])
        bound = np.zeros(n)
        for k in range(n_he):
            for m, o in zip([2 * k, 2 * k + 1, n_p + 2 * k, n_p + 2 * k + 1], off):
                base1[m, :2] = centers[k] + o
                bound[m] = 1
        ph = rng.uniform(0, 2 * np.pi, (n, 2))
        fr = rng.uniform(2.0, 4.0, (n, 2))
        dots = VGroup(*[Dot(radius=0.075, color="#ff5a5f") for _ in range(n_p)],
                      *[Dot(radius=0.075, color="#c3cad6") for _ in range(n_n)])
        tt, al = ValueTracker(0), ValueTracker(0)

        def upd(g):
            t, a = tt.get_value(), al.get_value()
            s = smooth(a)
            for k, d in enumerate(g):
                amp = 0.09 * (1 - 0.85 * a * bound[k])
                p = base0[k] * (1 - s * bound[k]) + base1[k] * s * bound[k]
                d.move_to(p + amp * np.array([np.sin(fr[k, 0] * t + ph[k, 0]), np.cos(fr[k, 1] * t + ph[k, 1]), 0]))
        dots.add_updater(upd)
        upd(dots)
        heat = full("#ff6a2b", 0.12)
        self.play(FadeIn(heat), FadeIn(dots), tt.animate(rate_func=linear).set_value(1.0), run_time=1.0)
        self.play(tt.animate(rate_func=linear).set_value(3.5), run_time=2.5)
        self.play(al.animate.set_value(1), tt.animate(rate_func=linear).set_value(6.0), run_time=2.5)
        flashes = [Flash(Point(np.r_[c, 0]), color=YELLOW, line_length=0.15, flash_radius=0.25, run_time=0.8)
                   for c in centers]
        self.play(AnimationGroup(*flashes, lag_ratio=0.1), tt.animate(rate_func=linear).set_value(7.6), run_time=1.6)
        self.play(tt.animate(rate_func=linear).set_value(10.6), run_time=3.0)


# ---------------------------------------------------------------------------
class C3_Recombination(Scene):
    def construct(self):
        fog = full("#ff8c42", 0.45)
        half = S / 2 - 0.2
        npair = 36
        P = rng.uniform(-half, half, (npair, 2))
        E0 = rng.uniform(-half, half, (npair, 2))
        ang = rng.uniform(0, 6.28, npair)
        E1 = P + 0.11 * np.c_[np.cos(ang), np.sin(ang)]
        prot = VGroup(*[Dot(np.r_[q, 0], radius=0.07, color="#ff5a5f") for q in P])
        elec = VGroup(*[Dot(np.r_[q, 0], radius=0.045, color="#5ab0ff") for q in E0])
        tt, al = ValueTracker(0), ValueTracker(0)
        ph = rng.uniform(0, 6.28, (npair, 2))

        def upd_e(g):
            t, a = tt.get_value(), smooth(al.get_value())
            for k, d in enumerate(g):
                base = E0[k] * (1 - a) + E1[k] * a
                d.move_to(np.r_[base + 0.18 * (1 - a) * np.array([np.sin(3.1 * t + ph[k, 0]), np.cos(2.7 * t + ph[k, 1])]), 0])
        elec.add_updater(upd_e)
        upd_e(elec)

        def walk(nseg=10):
            pts = [rng.uniform(-half, half, 2)]
            for _ in range(nseg):
                pts.append(np.clip(pts[-1] + rng.normal(0, 0.9, 2), -half, half))
            return VMobject(stroke_color="#ffe066", stroke_width=3).set_points_as_corners([np.r_[q, 0] for q in pts])
        walks = VGroup(*[walk() for _ in range(5)])
        self.play(FadeIn(fog), FadeIn(prot), FadeIn(elec), tt.animate(rate_func=linear).set_value(1), run_time=1.0)
        self.play(*[Create(w, rate_func=linear) for w in walks], tt.animate(rate_func=linear).set_value(4.5), run_time=3.5)
        self.play(al.animate.set_value(1), FadeOut(fog), FadeOut(walks), tt.animate(rate_func=linear).set_value(7), run_time=2.5)
        rays = VGroup()
        for _ in range(14):
            a0 = rng.uniform(-half, half, 2)
            th = rng.uniform(0, 2 * np.pi)
            d = np.array([np.cos(th), np.sin(th)])
            ts = [((np.sign(d[i]) * S / 2) - a0[i]) / d[i] for i in range(2) if abs(d[i]) > 1e-3]
            rays.add(Arrow(np.r_[a0, 0], np.r_[a0 + d * min(ts), 0], buff=0, stroke_width=3, color="#ffe066",
                           max_tip_length_to_length_ratio=0.08, tip_length=0.15))
        self.play(LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.06), run_time=2.0)
        self.wait(2.0)


# ---------------------------------------------------------------------------
class C4_CMB(Scene):
    def construct(self):
        cmb = ImageMobject(np.load(FR + "cmb.npy"))
        cmb.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        cmb.set_width(S * 0.94).move_to(C)
        self.play(FadeIn(cmb, scale=0.92), run_time=2.0)
        self.wait(1.0)
        self.play(cmb.animate.scale(2.6).shift(RIGHT * 0.6), run_time=5.0, rate_func=smooth)
        self.wait(1.5)


# ---------------------------------------------------------------------------
class C5_DarkAges(Scene):
    def construct(self):
        web = rgba(np.load(FR + "web.npy"))
        im = img(web[0])
        k = ValueTracker(0)
        im.add_updater(lambda m: setattr(m, "pixel_array", web[min(int(round(k.get_value())), len(web) - 1)]))
        self.play(FadeIn(im), run_time=1.0)
        self.play(k.animate.set_value(len(web) - 1), run_time=7.0, rate_func=linear)
        im.clear_updaters()
        self.wait(1.5)


class C6_CosmicDawn(Scene):
    def construct(self):
        im = img(np.load(FR + "web.npy", mmap_mode="r")[-1].copy())
        dim = full(BLACK, 0.35)
        stars = source_glows(np.load(FR + "sources.npy"))
        self.add(im)
        self.play(FadeIn(dim), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(s, scale=0.2) for s in stars], lag_ratio=0.08), run_time=6.0)
        self.wait(2.0)


class C7_Reionization(Scene):
    def construct(self):
        eor = rgba(np.load(FR + "eor.npy"))
        srcs = np.load(FR + "sources.npy")
        im0 = img(np.load(FR + "web.npy", mmap_mode="r")[-1].copy())
        dim = full(BLACK, 0.35)
        stars = source_glows(srcs)
        self.add(im0, dim, stars)
        im = img(eor[0])
        small = source_glows(srcs, scale=0.45, color="#ffffff")
        self.play(FadeOut(im0), FadeOut(dim), FadeIn(im), ReplacementTransform(stars, small), run_time=1.5)
        k = ValueTracker(0)
        im.add_updater(lambda m: setattr(m, "pixel_array", eor[min(int(round(k.get_value())), len(eor) - 1)]))
        self.play(k.animate.set_value(70), run_time=3.5, rate_func=linear)
        self.play(k.animate.set_value(len(eor) - 1), FadeOut(small), run_time=5.0, rate_func=linear)
        im.clear_updaters()
        self.wait(1.5)
