from common import *

rng = np.random.default_rng(14)


# ---------------------------------------------------------------- Ch 14.1
class ch14_1_rotation_curve(Scene):
    """Left: Keplerian fall-off (visible mass only). Right: flat rotation curve with a dark halo."""

    def construct(self):
        rc, v0, Rg = 0.35, 1.3, 1.7
        n = 260
        r = Rg * np.sqrt(rng.uniform(0.01, 1, n))
        arm = rng.integers(2, size=n)
        th0 = arm * PI + 2.2 * np.log(r / 0.1 + 1) + rng.normal(0, 0.25, n)
        vk = lambda r: np.where(r < rc, v0 * r / rc, v0 * np.sqrt(rc / r))
        vf = lambda r: v0 * np.minimum(r / rc, 1.0) * (1 - np.exp(-r / 0.15))
        cen = [np.array([-2.0, 1.1, 0]), np.array([2.0, 1.1, 0])]
        halo = VGroup(*[Circle(radius=rad, stroke_width=0, fill_color=DM, fill_opacity=op).move_to(cen[1])
                        for rad, op in [(2.0, 0.06), (1.6, 0.07), (1.2, 0.08)]])
        t = ValueTracker(0)
        gals = []
        for i, vfun in enumerate([vk, vf]):
            om = vfun(r) / r
            g = VGroup(*[Dot(radius=0.032, color=rng.choice([STAR, WHITE, "#cfe0ff"])) for _ in range(n)])
            g.add(glow("#ffe2b0", 0.16).move_to(cen[i]))

            def upd(gr, om=om, c=cen[i]):
                ang = th0 + om * t.get_value()
                for d, rr, a in zip(gr[:-1], r, ang):
                    d.move_to(c + rr * np.array([np.cos(a), np.sin(a), 0]))
            g.add_updater(upd)
            upd(g)
            gals.append(g)
        plots = VGroup()
        rs = np.linspace(0.01, Rg, 200)
        for i, (vfun, col) in enumerate([(vk, "#ff9a7a"), (vf, "#7fc8ff")]):
            ax, o = mini_axes(3.2, 1.7, np.array([cen[i][0], -2.4, 0]))
            pts = [o + np.array([x / Rg * 3.1, vfun(np.array([x]))[0] / v0 * 1.4, 0]) for x in rs]
            plots.add(ax, VMobject(stroke_color=col, stroke_width=4).set_points_as_corners(pts))
        self.add(halo)
        self.add(*gals)
        self.play(FadeIn(plots), t.animate(rate_func=linear).set_value(1.0), run_time=1.0)
        self.play(t.animate.set_value(13.0), run_time=11.0, rate_func=linear)


# ---------------------------------------------------------------- Ch 14.3
class ch14_3_lensing(Scene):
    def construct(self):
        fr = np.load("frames_b/lens.npy", mmap_mode="r")
        frame_player(self, fr, run_time=11.0)
        self.wait(0.5)


# ---------------------------------------------------------------- Ch 14.2
class ch14_2_bullet_cluster(Scene):
    """Dark matter and galaxies pass through each other; the hot gas collides and is left behind in the middle."""

    def construct(self):
        s = ValueTracker(0.0)
        dmA = lambda v: 2.0 - 3.3 * v
        dmB = lambda v: -3.8 + 6.2 * v

        def gas(dm, Dfin):
            def g(v):
                if v < 0.5:
                    return dm(v)
                return dm(0.5) + Dfin * (1 - np.exp(-(v - 0.5) * 6)) / (1 - np.exp(-3))
            return g
        gA, gB = gas(dmA, -0.55), gas(dmB, 1.6)
        mk = lambda n, sig: rng.normal(0, sig, (n, 2))
        offs = {"dA": mk(380, 0.55), "dB": mk(220, 0.33), "gA": mk(260, 0.6), "gB": mk(160, 0.38),
                "sA": mk(40, 0.45), "sB": mk(25, 0.28)}
        y0 = 0.0
        dmdots = VGroup(*[Dot(radius=0.03, color=DM, fill_opacity=0.65) for _ in range(600)])
        gasdots = VGroup(*[Dot(radius=0.11, color=GAS, fill_opacity=0.13) for _ in range(420)])
        galdots = VGroup(*[glow(GAL, 0.03) for _ in range(65)])

        def place(gr, keyA, keyB, fA, fB, squeeze=False):
            v = s.get_value()
            pa, pb = offs[keyA], offs[keyB]
            sq = 1 - 0.45 * np.clip((v - 0.5) * 3, 0, 1) if squeeze else 1.0
            for i, m in enumerate(gr):
                if i < len(pa):
                    m.move_to([fA(v) + pa[i, 0], y0 + pa[i, 1], 0])
                else:
                    q = pb[i - len(pa)]
                    m.move_to([fB(v) + q[0] * sq, y0 + q[1], 0])
        dmdots.add_updater(lambda g: place(g, "dA", "dB", dmA, dmB))
        gasdots.add_updater(lambda g: place(g, "gA", "gB", gA, gB, True))
        galdots.add_updater(lambda g: place(g, "sA", "sB", dmA, dmB))
        for g in (dmdots, gasdots, galdots):
            g.update()
        shock = always_redraw(lambda: Arc(radius=0.75, start_angle=-PI / 2.6, angle=2 * PI / 2.6, color=GAS, stroke_width=3,
                                          stroke_opacity=float(np.clip((s.get_value() - 0.55) * 4, 0, 0.8))).move_to([gB(s.get_value()) + 0.55, y0, 0]))
        self.add(gasdots, dmdots, galdots, shock)
        self.play(s.animate.set_value(1.0), run_time=10.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 15.2
class ch15_2_jeans(Scene):
    """A small cloud: pressure wins and it oscillates. A large cloud: gravity wins and it collapses."""

    def construct(self):
        t = ValueTracker(0)
        clouds = []
        for c, R, n, mode in [(np.array([-2.0, 0, 0]), 1.0, 150, "osc"), (np.array([2.0, 0, 0]), 1.7, 320, "col")]:
            u = rng.uniform(0, 1, n)
            th = rng.uniform(0, TAU, n)
            p = np.c_[np.sqrt(u) * np.cos(th), np.sqrt(u) * np.sin(th)] * R
            ph = rng.uniform(0, TAU, (n, 2))
            g = VGroup(*[Dot(radius=0.035, color="#cfe0ff") for _ in range(n)])
            core = glow("#ffb38a", 0.12)
            core.move_to(c)

            def upd(gr, p=p, ph=ph, c=c, mode=mode, core=core):
                tv = t.get_value()
                if mode == "osc":
                    f = 1 + 0.2 * np.sin(TAU * tv / 2.4)
                else:
                    x = np.clip(tv / 9.0, 0, 1)
                    f = 1 - 0.85 * x ** 2.2
                j = 0.05 * np.array([np.sin(3 * tv + ph[:, 0]), np.cos(2.6 * tv + ph[:, 1])]).T
                for d, q, jj in zip(gr, p, j):
                    d.move_to(c + np.array([*(q * f + jj), 0]))
            g.add_updater(upd)
            upd(g)
            clouds.append(g)
            if mode == "col":
                core.add_updater(lambda m: m.set_opacity(float(np.clip((t.get_value() - 5) / 4, 0, 0.7))))
                core.update()
                self.add(core)
        self.add(*clouds)
        self.play(t.animate.set_value(11.0), run_time=11.0, rate_func=linear)
        self.wait(0.5)


# ---------------------------------------------------------------- Ch 15.6
class ch15_6_spherical_collapse(Scene):
    """An overdense sphere expands with the Universe, turns around, collapses and virializes while the background keeps expanding."""

    def construct(self):
        n, sp = 33, 0.25
        g = (np.stack(np.meshgrid(np.arange(n) - n // 2, np.arange(n) - n // 2), -1).reshape(-1, 2) * sp)
        g = g + rng.normal(0, 0.025, g.shape)
        rad = np.hypot(g[:, 0], g[:, 1])
        ins = rad < 0.62
        t0 = 0.2
        tv = ValueTracker(t0)
        a = lambda t: (t / t0) ** (2 / 3)
        ths = np.linspace(1e-3, 2 * np.pi, 4000)
        tt = (ths - np.sin(ths)) / (2 * np.pi)
        bb = (1 - np.cos(ths)) / 2
        bnorm = np.interp(t0, tt, bb)
        b = lambda t: np.interp(t, tt, bb) / bnorm * 0.97
        tvir = (1.5 * np.pi + 1) / (2 * np.pi)
        nv = ins.sum()
        rv = 0.42 * np.sqrt(rng.uniform(0.02, 1, nv))
        phv = rng.uniform(0, TAU, nv)
        omv = rng.choice([-1, 1], nv) * rng.uniform(4, 9, nv)
        dots = VGroup(*[Dot(radius=0.05 if i else 0.03, color=BARYON if i else "#8d97b0") for i in ins])
        dirs = g[ins] / rad[ins][:, None]

        def upd(gr):
            t = tv.get_value()
            P = g * a(t)
            if t < tvir:
                P[ins] = g[ins] * b(t)
            else:
                w = np.clip((t - tvir) / 0.04, 0, 1)
                col = g[ins] * b(tvir)
                orb = np.c_[rv * np.cos(phv + omv * (t - tvir)), rv * np.sin(phv + omv * (t - tvir))]
                P[ins] = col * (1 - w) + orb * w
            for d, p in zip(gr, P):
                d.move_to([p[0], p[1], 0])
        dots.add_updater(upd)
        upd(dots)
        self.add(dots)
        self.wait(0.6)
        self.play(tv.animate.set_value(1.0), run_time=10.0, rate_func=linear)
        self.play(tv.animate.set_value(1.12), run_time=2.0, rate_func=linear)


# ---------------------------------------------------------------- Ch 15.7-15.8
class ch15_7_hierarchical_merging(Scene):
    def construct(self):
        fr = np.load("frames_b/nbody.npy", mmap_mode="r")[:150]
        fr = np.clip(fr.astype(np.float32) * 1.7, 0, 255).astype(np.uint8)
        frame_player(self, fr, run_time=11.0)
        self.wait(1.0)
