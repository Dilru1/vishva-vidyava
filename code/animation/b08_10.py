from common import *
from scipy.integrate import solve_ivp

rng = np.random.default_rng(8)


# ---------------------------------------------------------------- Ch 8.1
class ch08_1_dust_sphere(Scene):
    """Newtonian expanding ball of dust: recollapse (E<0), critical (E=0), coasting (E>0)."""

    def construct(self):
        M, R0, T = 0.5, 0.02, 8.9
        ts = np.linspace(0, T, 400)
        curves = []
        for E in [-0.25, 0.0, 0.25]:
            def f(t, y):
                return [y[1], -M / max(y[0], 1e-3) ** 2]
            v0 = np.sqrt(2 * M / R0 + 2 * E)
            sol = solve_ivp(f, [0, T], [R0, v0], t_eval=ts, rtol=1e-8, atol=1e-10, max_step=0.01)
            R = np.clip(np.interp(ts, sol.t, sol.y[0], right=0.0), 0.0, None)
            if E < 0:
                R[np.argmax(R):][R[np.argmax(R):] < 0.05] = 0.0
                imin = np.argmax(R) + np.argmax(R[np.argmax(R):] < 0.05)
                R[imin:] = 0
            curves.append(R)
        cols = ["#ff6b6b", WHITE, ELECTRON]
        xs = [-2.6, 0.0, 2.6]
        u = rng.uniform(0, 1, 140)
        th = rng.uniform(0, TAU, 140)
        unit = np.c_[np.sqrt(u) * np.cos(th), np.sqrt(u) * np.sin(th)]
        k = ValueTracker(0)
        scale = 0.17
        balls = VGroup()
        for i in range(3):
            g = VGroup(*[Dot(radius=0.035, color=cols[i]) for _ in unit])
            g.i = i
            balls.add(g)

        def upd(g):
            R = np.interp(k.get_value(), np.arange(len(ts)), curves[g.i])
            for d, p in zip(g, unit):
                d.move_to([xs[g.i] + scale * R * p[0], 1.6 + scale * R * p[1], 0])
        for g in balls:
            g.add_updater(upd)
            upd(g)
        ax, o = mini_axes(7.0, 2.6, np.array([0, -2.1, 0]))
        sx, sy = 7.0 / T, 2.6 / 7.5

        def traces():
            n = int(k.get_value()) + 1
            grp = VGroup()
            for i in range(3):
                pts = [o + np.array([ts[j] * sx, curves[i][j] * sy, 0]) for j in range(n)]
                if len(pts) > 1:
                    grp.add(VMobject(stroke_color=cols[i], stroke_width=4).set_points_as_corners(pts))
                grp.add(Dot(pts[-1], radius=0.06, color=cols[i]))
            return grp
        tr = always_redraw(traces)
        self.play(FadeIn(ax), run_time=0.6)
        self.add(balls, tr)
        self.play(k.animate.set_value(len(ts) - 1), run_time=10.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 9.2
class ch09_2_photon_path(Scene):
    """Light from a distant galaxy first recedes, then turns round when it crosses the Hubble sphere (matter era)."""

    def construct(self):
        te, k = 0.1, 2.1
        chi_e, ang = 3 * (1 - te ** (1 / 3)), np.radians(200)
        dirn = np.array([np.cos(ang), np.sin(ang), 0])
        u = ValueTracker(0.0)
        t = lambda: te * (1 / te) ** u.get_value()
        a = lambda: t() ** (2 / 3)
        nG = 170
        rr = 1.8 * np.sqrt(rng.uniform(0.02, 1, nG))
        th = rng.uniform(0, TAU, nG)
        chi = np.c_[rr * np.cos(th), rr * np.sin(th)]
        gals = VGroup(*[galaxy(rng.choice([GAL, "#ffe9c9"]), 0.045, rng.uniform(0, PI)) for _ in range(nG)])

        def upd(g):
            for m, c in zip(g, chi):
                m.move_to([k * a() * c[0], k * a() * c[1], 0])
        gals.add_updater(upd)
        upd(gals)
        emit = always_redraw(lambda: glow("#ff9a7a", 0.09).move_to(k * a() * chi_e * dirn))
        us = VGroup(glow(WHITE, 0.08), Circle(radius=0.18, color=PHOTON, stroke_width=3))
        hub = always_redraw(lambda: DashedVMobject(Circle(radius=max(k * 1.5 * t(), 0.05), color=LAMBDA, stroke_width=2.5), num_dashes=60))
        D = lambda: a() * 3 * (1 - t() ** (1 / 3))
        ph = always_redraw(lambda: glow(PHOTON, 0.07).move_to(k * D() * dirn))
        trail = TracedPath(lambda: k * D() * dirn, stroke_color=PHOTON, stroke_width=4)
        self.add(gals, us)
        self.play(FadeIn(emit), Create(hub), run_time=1.0)
        self.add(trail, ph)
        self.play(Flash(k * a() * chi_e * dirn, color=PHOTON, run_time=0.6))
        self.play(u.animate.set_value(0.999), run_time=10.0, rate_func=linear)
        self.play(Flash(ORIGIN, color=PHOTON), run_time=0.8)
        self.wait(1.2)


# ---------------------------------------------------------------- Ch 10.6
class ch10_6_cooling_universe(Scene):
    """Pairs annihilate as the Universe cools: heavy particles first, then e+e-, leaving photons and a small excess of matter."""

    def construct(self):
        half = S / 2 - 0.3
        parts, kind, base, mid, stage = VGroup(), [], [], [], []

        def add(m, b, md, st):
            parts.add(m)
            base.append(b)
            mid.append(md)
            stage.append(st)
        for _ in range(12):
            b1 = rng.uniform(-half, half, 2)
            b2 = np.clip(b1 + rng.normal(0, 0.8, 2), -half, half)
            md = (b1 + b2) / 2
            add(Dot(radius=0.11, color="#b388ff"), b1, md, 1)
            add(Circle(radius=0.1, color="#b388ff", stroke_width=4), b2, md, 1)
        for _ in range(26):
            b1 = rng.uniform(-half, half, 2)
            b2 = np.clip(b1 + rng.normal(0, 0.8, 2), -half, half)
            md = (b1 + b2) / 2
            add(Dot(radius=0.065, color=ELECTRON), b1, md, 2)
            add(Circle(radius=0.06, color=ELECTRON, stroke_width=3), b2, md, 2)
        for _ in range(3):
            b = rng.uniform(-half, half, 2)
            add(Dot(radius=0.065, color=ELECTRON), b, b, 0)
            add(Dot(radius=0.09, color=PROTON), np.clip(b + rng.normal(0, 0.5, 2), -half, half), b, 0)
        for _ in range(50):
            b = rng.uniform(-half, half, 2)
            add(Dot(radius=0.035, color=PHOTON), b, b, 0)
        base, mid, stage = np.array(base), np.array(mid), np.array(stage)
        n = len(parts)
        ph = rng.uniform(0, TAU, (n, 2))
        fr = rng.uniform(1.5, 3.5, (n, 2))
        tt, a1, a2, temp = ValueTracker(0), ValueTracker(0), ValueTracker(0), ValueTracker(1.0)

        def upd(g):
            t = tt.get_value()
            s1, s2 = smooth(a1.get_value()), smooth(a2.get_value())
            amp0 = 0.12 + 0.35 * temp.get_value()
            for i, m in enumerate(g):
                s = s1 if stage[i] == 1 else (s2 if stage[i] == 2 else 0)
                p = base[i] * (1 - s) + mid[i] * s
                j = amp0 * (1 - s) * np.array([np.sin(fr[i, 0] * t + ph[i, 0]), np.cos(fr[i, 1] * t + ph[i, 1])])
                m.move_to([*(p + j), 0])
        parts.add_updater(upd)
        upd(parts)
        bg = Square(S * 1.02, stroke_width=0)

        def bgu(m):
            T = temp.get_value()
            if T > 0.5:
                c = interpolate_color(ManimColor("#ff6a2b"), ManimColor("#fff3d0"), (T - 0.5) / 0.5)
                op = 0.18 + 0.14 * (T - 0.5) / 0.5
            else:
                c = ManimColor("#ff6a2b")
                op = 0.18 * T / 0.5
            m.set_fill(c, opacity=op)
        bg.add_updater(bgu)
        bgu(bg)
        self.add(bg, parts)
        heavy = [m for m, s in zip(parts, stage) if s == 1]
        light = [m for m, s in zip(parts, stage) if s == 2]
        new1 = VGroup(*[Dot(radius=0.035, color=PHOTON).move_to([*(mid[i] + rng.normal(0, 0.25, 2)), 0])
                        for i in range(n) if stage[i] == 1])
        new2 = VGroup(*[Dot(radius=0.035, color=PHOTON).move_to([*(mid[i] + rng.normal(0, 0.25, 2)), 0])
                        for i in range(n) if stage[i] == 2])
        lin = lambda v: tt.animate(rate_func=linear).set_value(v)
        self.play(lin(2.0), run_time=2.0)
        self.play(a1.animate.set_value(1), temp.animate.set_value(0.75), lin(4.2), run_time=2.2)
        fl1 = [Flash(Point([*mid[i], 0]), color=WHITE, line_length=0.15, flash_radius=0.2, run_time=0.7) for i in range(0, n, 2) if stage[i] == 1]
        self.play(*fl1, *[FadeOut(m) for m in heavy], FadeIn(new1), lin(5.0), run_time=0.8)
        self.play(temp.animate.set_value(0.45), lin(6.8), run_time=1.8)
        self.play(a2.animate.set_value(1), temp.animate.set_value(0.25), lin(8.8), run_time=2.0)
        fl2 = [Flash(Point([*mid[i], 0]), color=WHITE, line_length=0.12, flash_radius=0.16, run_time=0.7) for i in range(0, n, 2) if stage[i] == 2]
        self.play(*fl2, *[FadeOut(m) for m in light], FadeIn(new2), lin(9.6), run_time=0.8)
        self.play(temp.animate.set_value(0.0), lin(12.0), run_time=2.4)
