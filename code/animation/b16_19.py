from common import *

rng = np.random.default_rng(16)
BGRGB = np.array([5, 6, 15], np.uint8)


# ---------------------------------------------------------------- Ch 16.6 (series A8)
class ch16_6_today_galaxies_on_web(Scene):
    def construct(self):
        web = img(np.load("frames_hd/web.npy", mmap_mode="r")[-1].copy())
        dim = full(BLACK, 0.55)
        gal = img(np.load("frames_b/galaxies.npy"))
        grp = Group(web, dim, gal)
        self.play(FadeIn(web), run_time=1.0)
        self.play(FadeIn(dim), FadeIn(gal), run_time=2.0)
        self.play(grp.animate.scale(1.35), run_time=8.0, rate_func=linear)


# ---------------------------------------------------------------- Ch 16.5
class ch16_5_bias(Scene):
    def construct(self):
        fr = np.load("frames_b/bias.npy", mmap_mode="r")
        frame_player(self, fr, run_time=10.0)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 16.7
class ch16_7_survey_wedge(Scene):
    def construct(self):
        fr = np.load("frames_b/wedge.npy", mmap_mode="r")
        ox, oy, Rm, half = np.load("frames_b/wedge_meta.npy")
        P = lambda px, py: np.array([(px - 0.5) * S, (0.5 - py) * S, 0])
        o = P(ox, oy)
        L = Rm * S
        e1 = o + L * np.array([np.sin(-half), np.cos(-half), 0])
        e2 = o + L * np.array([np.sin(half), np.cos(half), 0])
        edge = VGroup(Line(o, e1, color=AXIS, stroke_width=2), Line(o, e2, color=AXIS, stroke_width=2),
                      Arc(radius=L, start_angle=PI / 2 - half, angle=2 * half, arc_center=o, color=AXIS, stroke_width=2))
        obs = glow("#5ab0ff", 0.08).move_to(o)
        self.play(Create(edge), FadeIn(obs), run_time=1.0)
        m = frame_player(self, fr, run_time=10.0)
        self.bring_to_front(edge, obs)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 17.5
class ch17_5_lyman_alpha_forest(Scene):
    """Quasar light crosses intervening hydrogen clouds; each cloud prints an absorption line blueward of Ly-alpha.
    Then a higher-redshift sightline: many more neutral clouds and the forest saturates into a trough."""

    def construct(self):
        yr, xq, xo = 2.1, 3.3, -3.5
        q = glow("#fff1c1", 0.18).move_to([xq, yr, 0])
        ob = glow(WHITE, 0.08).move_to([xo, yr, 0])
        ray = Line([xo, yr, 0], [xq, yr, 0], color="#6f7891", stroke_width=1.5)
        c1x = np.sort(rng.uniform(-2.8, 2.8, 9))
        c2x = np.sort(rng.uniform(-3.0, 2.9, 45))

        def clouds(xs):
            return VGroup(*[Ellipse(width=rng.uniform(0.25, 0.5), height=rng.uniform(0.5, 1.1), stroke_width=0,
                                    fill_color="#6fd1a6", fill_opacity=0.32).move_to([x, yr + rng.normal(0, 0.15), 0]) for x in xs])
        cl1, cl2 = clouds(c1x), clouds(c2x)
        ax, o = mini_axes(7.2, 2.8, np.array([0, -1.8, 0]))
        xem = 5.3
        lpos = lambda xc: 0.2 + (xc - xo) / (xq - xo) * (xem - 0.2)
        d1, d2 = rng.uniform(0.35, 0.85, len(c1x)), rng.uniform(0.6, 0.98, len(c2x))
        front = ValueTracker(xq)
        front2 = ValueTracker(xq + 1)

        def spec():
            xf, xf2 = front.get_value(), front2.get_value()

            def f(x):
                y = 0.45 + 0.85 * np.exp(-0.5 * ((x - xem) / 0.12) ** 2) + 0.25 * np.exp(-0.5 * ((x - xem) / 0.5) ** 2)
                for xc, d in zip(c1x, d1):
                    on = np.clip((xc - xf) / 0.3, 0, 1)
                    y *= 1 - on * d * np.exp(-0.5 * ((x - lpos(xc)) / 0.045) ** 2)
                for xc, d in zip(c2x, d2):
                    on = np.clip((xc - xf2) / 0.3, 0, 1)
                    y *= 1 - on * d * np.exp(-0.5 * ((x - lpos(xc)) / 0.07) ** 2)
                return y
            return ParametricFunction(lambda x: o + np.array([x, f(x) * 1.9, 0]), t_range=[0.05, 7.1, 0.006],
                                      color="#f2f5ff", stroke_width=3)
        sp = always_redraw(spec)
        fr_dot = always_redraw(lambda: glow(PHOTON, 0.06).move_to([max(front.get_value(), xo), yr, 0]))
        self.play(FadeIn(q), FadeIn(ob), Create(ray), FadeIn(cl1), FadeIn(ax), run_time=1.2)
        self.add(sp, fr_dot)
        self.play(front.animate.set_value(xo - 0.4), run_time=5.0, rate_func=linear)
        self.wait(0.8)
        self.remove(fr_dot)
        fr_dot2 = always_redraw(lambda: glow(PHOTON, 0.06).move_to([max(front2.get_value(), xo), yr, 0]))
        self.play(FadeIn(cl2), run_time=1.0)
        self.add(fr_dot2)
        self.play(front2.animate.set_value(xo - 0.4), run_time=4.5, rate_func=linear)
        self.remove(fr_dot2)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 17.6
class ch17_6_21cm_lightcone(Scene):
    def construct(self):
        eor = np.load("frames_hd/eor.npy", mmap_mode="r")
        strip = np.load("frames_b/lightcone.npy")
        nf = eor.shape[0]
        k = ValueTracker(0)
        ki = lambda: int(round(k.get_value()))
        sl = img(eor[0], 4.6, np.array([0, 1.55, 0]))
        sl.add_updater(lambda m: setattr(m, "pixel_array", rgba(np.ascontiguousarray(eor[ki()]))))
        st = ImageMobject(rgba(strip))
        st.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        st.stretch_to_fit_width(7.6).stretch_to_fit_height(2.5).move_to([0, -2.55, 0])

        def su(m):
            a = strip.copy()
            a[:, ki() + 1:] = BGRGB
            m.pixel_array = rgba(a)
        st.add_updater(su)
        su(st)
        cut = always_redraw(lambda: Line([-2.3 + 4.6 * (ki() / (nf - 1)), -0.75, 0], [-2.3 + 4.6 * (ki() / (nf - 1)), 3.85, 0],
                                         color=WHITE, stroke_width=2.5))
        cur = always_redraw(lambda: Line([-3.8 + 7.6 * (ki() + 0.5) / nf, -3.8, 0], [-3.8 + 7.6 * (ki() + 0.5) / nf, -1.3, 0],
                                         color=WHITE, stroke_width=2.5))
        frames = VGroup(Rectangle(width=4.6, height=4.6, stroke_color=AXIS, stroke_width=2).move_to([0, 1.55, 0]),
                        Rectangle(width=7.6, height=2.5, stroke_color=AXIS, stroke_width=2).move_to([0, -2.55, 0]))
        self.add(sl, st, frames)
        self.play(FadeIn(cut), FadeIn(cur), run_time=0.6)
        self.play(k.animate.set_value(nf - 1), run_time=11.0, rate_func=linear)
        for m in (sl, st):
            m.clear_updaters()
        self.wait(1.2)


# ---------------------------------------------------------------- Ch 18.4
class ch18_4_bao_ruler(Scene):
    """The same comoving BAO ring placed at three distances subtends ever smaller angles."""

    def construct(self):
        o = np.array([0, -3.5, 0])
        bgx, bgy = rng.uniform(-4, 4, 260), rng.uniform(-3.2, 4, 260)
        bg = VGroup(*[Dot([x, y, 0], radius=0.025, color="#59627a") for x, y in zip(bgx, bgy)])
        obs = glow("#5ab0ff", 0.09).move_to(o)
        R = 0.72
        cens = [np.array([-1.25, -1.35, 0]), np.array([1.2, 0.55, 0]), np.array([-0.35, 2.85, 0])]
        cols = ["#ff9f43", "#ffe066", "#7fc8ff"]
        self.play(FadeIn(bg), FadeIn(obs), run_time=1.0)
        for c, col, ar in zip(cens, cols, [0.8, 1.15, 1.5]):
            th = rng.uniform(0, TAU, 40)
            ring = VGroup(*[glow(col, 0.03).move_to(c + (R + rng.normal(0, 0.05)) * np.array([np.cos(a), np.sin(a), 0])) for a in th])
            ring.add(*[glow(col, 0.03).move_to(c + rng.normal(0, 0.12, 3) * np.array([1, 1, 0])) for _ in range(14)])
            d = c - o
            dist = np.linalg.norm(d)
            phi0 = np.arctan2(d[1], d[0])
            dp = np.arcsin(R / dist)
            L = dist * np.cos(dp)
            t1 = Line(o, o + L * np.array([np.cos(phi0 + dp), np.sin(phi0 + dp), 0]), color=col, stroke_width=2)
            t2 = Line(o, o + L * np.array([np.cos(phi0 - dp), np.sin(phi0 - dp), 0]), color=col, stroke_width=2)
            ang = Arc(radius=ar, start_angle=phi0 - dp, angle=2 * dp, arc_center=o, color=col, stroke_width=5)
            dashed = DashedVMobject(Circle(radius=R, color=col, stroke_width=1.5).move_to(c), num_dashes=40)
            self.play(LaggedStart(*[FadeIn(g, scale=0.3) for g in ring], lag_ratio=0.02), Create(dashed), run_time=1.6)
            self.play(Create(t1), Create(t2), Create(ang), run_time=1.2)
            self.wait(0.4)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 18.2
class ch18_2_lambda_dilution(Scene):
    """As space expands, matter thins out (a^-3), radiation fades and reddens (a^-4), but the vacuum energy density stays the same."""

    def construct(self):
        a = ValueTracker(1.0)
        L0 = 2.0
        pm = rng.uniform(-0.48, 0.48, (30, 2))
        pr = rng.uniform(-0.48, 0.48, (30, 2))
        box = always_redraw(lambda: Square(L0 * a.get_value(), stroke_color="#8d97b0", stroke_width=2.5,
                                           fill_color=LAMBDA, fill_opacity=0.22))
        mat = VGroup(*[Dot(radius=0.07, color=MATTER) for _ in pm])
        rad = VGroup(*[Dot(radius=0.045, color=RAD) for _ in pr])

        def um(g):
            for d, p in zip(g, pm):
                d.move_to([*(p * L0 * a.get_value()), 0])

        def ur(g):
            av = a.get_value()
            c = interpolate_color(ManimColor(RAD), ManimColor("#ff4d4d"), np.clip((av - 1) / 2.4, 0, 1))
            for d, p in zip(g, pr):
                d.move_to([*(p * L0 * av), 0])
                d.set_fill(c, opacity=float(np.clip(1.0 / av ** 1.2, 0.08, 1)))
        mat.add_updater(um)
        rad.add_updater(ur)
        um(mat)
        ur(rad)
        self.add(box, rad, mat)
        self.wait(1.0)
        self.play(a.animate.set_value(3.6), run_time=10.0, rate_func=smooth)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 19.3
class ch19_3_sbi_loop(Scene):
    """Simulate -> compress with a neural network -> learn the posterior, which tightens as simulations accumulate."""

    def construct(self):
        web = np.load("frames_hd/web.npy", mmap_mode="r")
        sim = img(web[90], 2.6, np.array([-2.3, 2.0, 0]))
        simbox = Square(2.6, stroke_color=AXIS, stroke_width=2).move_to(sim)
        layers = [4, 6, 6, 2]
        nodes = []
        for i, nl in enumerate(layers):
            xs = 0.9 + i * 0.85
            nodes.append([np.array([xs, 2.0 + (j - (nl - 1) / 2) * 0.42, 0]) for j in range(nl)])
        edges = VGroup(*[Line(p, q, color="#2a3350", stroke_width=1.2) for l in range(3) for p in nodes[l] for q in nodes[l + 1]])
        dots = [VGroup(*[Circle(radius=0.11, stroke_color="#7fc8ff", stroke_width=2, fill_color="#0d1222", fill_opacity=1).move_to(p)
                         for p in layer]) for layer in nodes]
        arr1 = Arrow([-0.9, 2.0, 0], [0.6, 2.0, 0], color=AXIS, buff=0.1, stroke_width=3)
        arr2 = Arrow([3.4, 1.0, 0], [2.6, -0.4, 0], color=AXIS, buff=0.1, stroke_width=3)
        ax, o = mini_axes(6.6, 3.6, np.array([0, -2.0, 0]))
        truth = np.array([0.5, -2.1, 0])
        star = Star(n=5, outer_radius=0.14, inner_radius=0.06, color=PHOTON, fill_opacity=1).move_to(truth)
        self.play(FadeIn(sim), Create(simbox), Create(edges), *[FadeIn(d) for d in dots], GrowArrow(arr1), GrowArrow(arr2),
                  FadeIn(ax), FadeIn(star), run_time=1.5)
        post = None
        widths = [5.6, 3.8, 2.6, 1.8, 1.3, 1.0]
        pts_all = VGroup()
        for it, w in enumerate(widths):
            new = img(web[rng.integers(40, 120)], 2.6, sim.get_center())
            pulse = [d.animate(rate_func=there_and_back).set_fill("#7fc8ff", opacity=1) for layer in dots for d in layer]
            pts = VGroup(*[Dot(o + np.array([rng.uniform(0.2, 6.4), rng.uniform(0.2, 3.4), 0]), radius=0.03, color="#8d97b0")
                           for _ in range(14)])
            ell = VGroup(*[Ellipse(width=w * f, height=w * f * 0.55, color=LAMBDA, stroke_width=3, stroke_opacity=op,
                                   fill_color=LAMBDA, fill_opacity=0.08).rotate(0.5).move_to(truth + np.array([0.15, 0.05, 0]) / (it + 1))
                           for f, op in [(1.0, 0.5), (0.62, 0.8), (0.3, 1.0)]])
            anims = [FadeIn(new), LaggedStart(*pulse, lag_ratio=0.02), FadeIn(pts)]
            anims.append(FadeIn(ell) if post is None else ReplacementTransform(post, ell))
            self.play(*anims, run_time=1.4)
            self.remove(sim)
            sim = new
            post = ell
            pts_all.add(pts)
        self.wait(2.0)
