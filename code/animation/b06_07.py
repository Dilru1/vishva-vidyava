from common import *

rng = np.random.default_rng(5)


# ---------------------------------------------------------------- Ch 6.1
class ch06_1_powers_of_ten(Scene):
    """Zoom out from the Earth to the observable Universe, every object drawn at its true relative size."""

    def construct(self):
        objs = []

        def add(mob, logw, lo=0.025, hi=12.0):
            for sm in mob.family_members_with_points():
                sm.bf, sm.bs = sm.get_fill_opacity(), sm.get_stroke_opacity()
            mob.cur_w, mob.logw, mob.lo, mob.hi = 1.0, logw, lo, hi
            objs.append(mob)
            return mob

        # Earth (width = diameter)
        earth = VGroup(Circle(radius=0.5, stroke_width=0, fill_color="#2b6cb0", fill_opacity=1))
        for _ in range(9):
            c = rng.uniform(-0.3, 0.3, 2)
            earth.add(Circle(radius=rng.uniform(0.05, 0.14), stroke_width=0, fill_color="#3f8f5a", fill_opacity=0.9).move_to([*c, 0]))
        earth.add(Arc(radius=0.5, start_angle=PI / 2, angle=PI, stroke_width=0, fill_color=BLACK, fill_opacity=0.35))
        earth.add(Circle(radius=0.53, stroke_color="#9fd3ff", stroke_width=3, stroke_opacity=0.5))
        add(earth, 7.1)
        # Earth's orbit (Earth at origin, Sun to the left)
        orbit = VGroup(Circle(radius=0.5, stroke_color="#4a5878", stroke_width=2).move_to([-0.5, 0, 0]),
                       glow("#ffd166", 0.012).move_to([-0.5, 0, 0]), Dot([0, 0, 0], radius=0.005, color="#5ab0ff"))
        add(orbit, 11.48)
        # solar neighbourhood
        nb = VGroup(glow("#ffd166", 0.006))
        for _ in range(45):
            r, th = rng.uniform(0.08, 0.5), rng.uniform(0, TAU)
            col = rng.choice(["#ffd9a0", "#ffffff", "#ffb38a", "#b9d4ff", "#ff9a7a"])
            nb.add(glow(col, rng.uniform(0.004, 0.009)).move_to([r * np.cos(th), r * np.sin(th), 0]))
        add(nb, 17.6)
        # Milky Way (Sun at origin, centre 8 kpc away)
        mw = img(np.load("frames_b/milkyway.npy"), 1.0).move_to([0.27, 0, 0])
        mw.cur_w, mw.logw, mw.lo, mw.hi = 1.0, 20.97, 0.025, 12.0
        objs.append(mw)
        # Local Group
        lg = VGroup(galaxy("#cfe0ff", 0.018, 0.3).move_to([0, 0, 0]),
                    galaxy("#ffe9c9", 0.026, 0.8).move_to([0.19, 0.17, 0]))
        for _ in range(22):
            base = np.array([0, 0]) if rng.random() < 0.5 else np.array([0.19, 0.17])
            lg.add(Dot([*(base + rng.normal(0, 0.04, 2)), 0], radius=0.005, color="#aab6cc"))
        add(lg, 22.97)
        # cosmic web and observable Universe
        web = img(np.load("frames_hd/web.npy", mmap_mode="r")[-1].copy(), 1.0)
        gal = img(np.load("frames_b/galaxies.npy"), 1.0)
        uni = img(np.load("frames_b/universe.npy"), 1.0)
        for m, lw in [(web, 24.97), (gal, 24.97), (uni, 26.94)]:
            m.cur_w, m.logw, m.lo, m.hi, m.fadedex = 1.0, lw, 0.025, 12.0, 1.0
            objs.append(m)
        order = [uni, web, gal, lg, mw, nb, orbit, earth]
        s = ValueTracker(7.1)
        W0 = 5.0

        def upd(m):
            w = W0 * 10 ** (m.logw - s.get_value())
            o = 1.0
            if w < 0.25:
                o = np.clip(np.log10(w / m.lo) / np.log10(0.25 / m.lo), 0, 1)
            elif w > m.hi:
                o = np.clip(1 - np.log10(w / m.hi) / getattr(m, 'fadedex', 0.5), 0, 1)
            w = float(w) if o > 0.001 else 1e-4
            m.scale(w / m.cur_w, about_point=ORIGIN)
            m.cur_w = w
            if isinstance(m, ImageMobject):
                m.set_opacity(o if m is not gal else 0.9 * o)
            else:
                for sm in m.family_members_with_points():
                    sm.set_fill(opacity=sm.bf * o)
                    sm.set_stroke(opacity=sm.bs * o)
        for m in order:
            m.scale(1.0)
            upd(m)
            m.add_updater(upd)
            self.add(m)
        self.wait(1.2)
        for target in [11.48, 17.6, 20.97, 22.97, 24.97, 26.94]:
            self.play(s.animate.set_value(target), run_time=2.0, rate_func=smooth)
            self.wait(0.6)
        self.wait(1.0)


# ---------------------------------------------------------------- Ch 6.1.2
class ch06_1_parallax(Scene):
    def construct(self):
        sun_p, R = np.array([0, -1.9, 0]), 1.35
        star_p = np.array([0.0, 1.0, 0])
        yb = 3.25
        band = Rectangle(width=S * 1.02, height=1.0, stroke_width=0, fill_color="#0d1222", fill_opacity=1).move_to([0, yb, 0])
        bgs = VGroup(*[Dot([x, y, 0], radius=r, color="#8d97b0") for x, y, r in
                       zip(rng.uniform(-4, 4, 70), rng.uniform(yb - 0.42, yb + 0.42, 70), rng.uniform(0.012, 0.03, 70))])
        sun = glow("#ffd166", 0.11).move_to(sun_p)
        orbit = Circle(radius=R, stroke_color=AXIS, stroke_width=2).move_to(sun_p)
        star = glow("#ff9a7a", 0.07).move_to(star_p)
        ph = ValueTracker(0)
        ep = lambda: sun_p + R * np.array([np.cos(ph.get_value()), np.sin(ph.get_value()) * 0.45, 0])
        orbit.stretch(0.45, 1)
        earth = always_redraw(lambda: Dot(ep(), radius=0.09, color="#5ab0ff"))

        def hit():
            e = ep()
            d = star_p - e
            return e + d * (yb - e[1]) / d[1]
        sight = always_redraw(lambda: DashedLine(ep(), hit(), color="#ff9a7a", stroke_width=2, dash_length=0.08, stroke_opacity=0.7))
        app = always_redraw(lambda: glow("#ff9a7a", 0.06).move_to(hit()))
        self.add(band, bgs)
        self.play(FadeIn(sun), Create(orbit), FadeIn(star), run_time=1.2)
        self.add(sight, earth, app)
        self.play(ph.animate.set_value(TAU), run_time=6.0, rate_func=linear)
        # extremes and the parallax angle
        e1 = sun_p + np.array([R, 0, 0])
        e2 = sun_p + np.array([-R, 0, 0])
        l1, l2 = Line(e1, star_p, color=PHOTON, stroke_width=2.5), Line(e2, star_p, color=PHOTON, stroke_width=2.5)
        ang = Angle(Line(star_p, e2), Line(star_p, e1), radius=0.6, color=PHOTON, stroke_width=3)
        base = Line(e1, e2, color=PHOTON, stroke_width=2.5)
        self.play(Create(l1), Create(l2), Create(base), Create(ang), ph.animate.set_value(TAU + PI), run_time=3.0, rate_func=linear)
        self.play(ph.animate.set_value(2 * TAU), run_time=3.0, rate_func=linear)
        self.wait(0.5)


# ---------------------------------------------------------------- Ch 6.2
class ch06_2_homogeneity(Scene):
    def construct(self):
        mos = np.load("frames_b/mosaic.npy")
        cur = img(mos[0])
        self.play(FadeIn(cur), run_time=1.0)
        self.wait(1.2)
        for k in range(1, len(mos)):
            nxt = img(mos[k])
            self.play(FadeIn(nxt), run_time=0.9)
            self.remove(cur)
            cur = nxt
            self.wait(0.6)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 7.2-7.3
class ch07_3_hubble_any_galaxy(Scene):
    def construct(self):
        n, sp = 31, 0.6
        g = np.stack(np.meshgrid(np.arange(n) - n // 2, np.arange(n) - n // 2), -1).reshape(-1, 2) * sp
        X = g + rng.normal(0, 0.1, g.shape)
        iO = np.argmin(np.hypot(*(g - [0, 0]).T))
        iB = np.argmin(np.hypot(*(g - [4 * sp, 3 * sp]).T))
        a, rx, ry = ValueTracker(1.0), ValueTracker(X[iO, 0]), ValueTracker(X[iO, 1])
        obs = {"i": iO}
        P = lambda: a.get_value() * (X - np.array([rx.get_value(), ry.get_value()]))
        gals = VGroup(*[galaxy(rng.choice([GAL, "#ffe9c9", "#cfe0ff"]), 0.06, rng.uniform(0, PI)) for _ in X])

        def upd(gr):
            p = P()
            for k, m in enumerate(gr):
                m.move_to([p[k, 0], p[k, 1], 0])
        gals.add_updater(upd)
        upd(gals)
        arr_on = ValueTracker(0)

        def arrows():
            p = P()
            o = p[obs["i"]]
            grp = VGroup()
            if arr_on.get_value() < 0.01:
                return grp
            for k in range(len(p)):
                d = p[k] - o
                if k == obs["i"] or np.abs(p[k]).max() > 3.8:
                    continue
                v = 0.22 * d
                grp.add(Arrow([*p[k], 0], [*(p[k] + v), 0], buff=0.1, stroke_width=2.5, color=ELECTRON,
                              max_tip_length_to_length_ratio=0.35, tip_length=0.1, stroke_opacity=arr_on.get_value()))
            return grp
        arrs = always_redraw(arrows)
        ring = always_redraw(lambda: Circle(radius=0.22, color=PHOTON, stroke_width=3).move_to([*P()[obs["i"]], 0]))
        self.add(gals)
        self.play(Create(ring), run_time=0.8)
        self.add(arrs)
        self.play(arr_on.animate.set_value(1), run_time=0.6)
        self.play(a.animate.set_value(1.45), run_time=4.0, rate_func=linear)
        self.play(arr_on.animate.set_value(0), run_time=0.5)
        obs["i"] = iB
        self.play(rx.animate.set_value(X[iB, 0]), ry.animate.set_value(X[iB, 1]), run_time=2.0)
        self.play(arr_on.animate.set_value(1), run_time=0.6)
        self.play(a.animate.set_value(2.1), run_time=4.0, rate_func=linear)
        self.wait(1.0)


# ---------------------------------------------------------------- Ch 7.5
class ch07_5_redshift_wave(Scene):
    def construct(self):
        xo, chis = 3.3, 4.2
        t = ValueTracker(0.0)
        a = lambda: 1 + t.get_value()
        c = chis / np.log(2.0)
        chi_ph = lambda: c * np.log(1 + t.get_value())
        ticks = VGroup(*[Dot(radius=0.035, color=AXIS) for _ in range(16)])

        def upd_t(gr):
            for k, d in enumerate(gr):
                d.move_to([xo - a() * k * 0.6, -0.9, 0])
        ticks.add_updater(upd_t)
        upd_t(ticks)
        src = always_redraw(lambda: glow("#cfe0ff", 0.12).move_to([xo - a() * chis, 0, 0]))
        obs = glow(WHITE, 0.08).move_to([xo, 0, 0])
        col = lambda: interpolate_color(ManimColor("#6aa8ff"), ManimColor("#ff4d4d"), np.clip(t.get_value(), 0, 1))

        def wave():
            lam = 0.32 * a()
            x0 = xo - a() * (chis - chi_ph())
            w = 1.6 * lam
            f = ParametricFunction(lambda u: np.array([x0 + u, 0.45 * np.exp(-0.5 * (u / w) ** 2) * np.sin(TAU * u / lam), 0]),
                                   t_range=[-3.2 * w, 3.2 * w, 0.01], stroke_width=4, color=col())
            return f
        wv = always_redraw(wave)
        self.add(ticks)
        self.play(FadeIn(src), FadeIn(obs), run_time=0.8)
        self.add(wv)
        self.play(t.animate.set_value(0.995), run_time=8.0, rate_func=linear)
        self.remove(wv)
        # emitted vs received wavelength, side by side
        e = ParametricFunction(lambda u: np.array([u, 0.3 * np.sin(TAU * u / 0.32), 0]), t_range=[-1.3, 1.3, 0.01],
                               color="#6aa8ff", stroke_width=4).move_to([0, 2.4, 0])
        r = ParametricFunction(lambda u: np.array([u, 0.3 * np.sin(TAU * u / 0.64), 0]), t_range=[-1.3, 1.3, 0.01],
                               color="#ff4d4d", stroke_width=4).move_to([0, 1.5, 0])
        self.play(FadeIn(e), FadeIn(r), Flash(obs, color=PHOTON), run_time=1.2)
        self.wait(2.0)
