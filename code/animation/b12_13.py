from common import *

rng = np.random.default_rng(12)


# ---------------------------------------------------------------- Ch 12.4 / 18.4
class ch12_4_sound_shell(Scene):
    """One initial overdensity: the baryon-photon shell travels out, photons escape at decoupling,
    baryons stall, and dark matter and baryons end with a peak at the centre and a ring at the sound horizon."""

    def construct(self):
        fr = np.load("frames_b/shell.npy", mmap_mode="r")
        m = img(fr[0])
        self.play(FadeIn(m), run_time=0.6)
        self.remove(m)
        frame_player(self, fr, run_time=11.0)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 13.2
class ch13_2_hubble_sphere(Scene):
    """Comoving view: the Hubble length (shaded band) shrinks during inflation, modes exit and freeze,
    then re-enter after inflation (smallest first) and oscillate again."""

    def construct(self):
        lams = np.array([0.28, 0.45, 0.7, 1.1, 1.7, 2.6])
        ys = np.linspace(2.9, -2.9, len(lams))
        nT = 420
        tt = np.linspace(0, 1, nT)
        R = np.where(tt < 0.42, 3.9 * np.exp(-np.log(3.9 / 0.12) * tt / 0.42),
                     np.where(tt < 0.5, 0.12, 0.12 + (3.9 - 0.12) * ((tt - 0.5) / 0.5) ** 1.6))
        dt = 12.0 / nT
        phase = np.zeros((nT, len(lams)))
        inside = np.zeros((nT, len(lams)), bool)
        ph = rng.uniform(0, TAU, len(lams))
        for j in range(nT):
            ins = lams < R[j]
            inside[j] = ins
            ph = ph + ins * (TAU * 0.9 / lams) * dt
            phase[j] = ph
        k = ValueTracker(0)
        idx = lambda: int(round(k.get_value()))
        band = always_redraw(lambda: VGroup(
            Rectangle(width=2 * R[idx()], height=S * 1.02, stroke_width=0, fill_color=LAMBDA, fill_opacity=0.14),
            Line([-R[idx()], -4.1, 0], [-R[idx()], 4.1, 0], color=LAMBDA, stroke_width=2.5),
            Line([R[idx()], -4.1, 0], [R[idx()], 4.1, 0], color=LAMBDA, stroke_width=2.5)))

        def waves():
            j = idx()
            g = VGroup()
            for i, (lam, y) in enumerate(zip(lams, ys)):
                A = 0.38 * np.cos(phase[j, i])
                col = "#7fc8ff" if inside[j, i] else "#a08be0"
                g.add(FunctionGraph(lambda x, A=A, lam=lam, y=y: y + A * np.sin(TAU * x / lam), x_range=[-3.9, 3.9, 0.01],
                                    color=col, stroke_width=3.5))
            return g
        wv = always_redraw(waves)
        self.add(band, wv)
        self.play(k.animate.set_value(nT - 1), run_time=12.0, rate_func=linear)
        self.wait(1.0)


# ---------------------------------------------------------------- Ch 13.3
class ch13_3_inflaton_roll(Scene):
    """Slow roll on a plateau with quantum jitter, then the fall into the minimum and reheating."""

    def construct(self):
        V = lambda p: (1 - np.exp(-0.9 * p)) ** 2 if p > 0 else (1 - np.exp(-0.9 * p)) ** 2
        X = lambda p: -2.6 + 0.95 * p
        Y = lambda p: -2.4 + 3.6 * min(V(p), 1.6)
        ax, o = mini_axes(7.2, 5.6, np.array([0, 0.2, 0]))
        curve = ParametricFunction(lambda p: np.array([X(p), Y(p), 0]), t_range=[-1.05, 6.6, 0.01], color="#c9d2e3", stroke_width=4)
        nT = 360
        T = np.linspace(0, 1, nT)
        phi = np.empty(nT)
        noise = np.cumsum(rng.normal(0, 0.03, nT))
        for j, t in enumerate(T):
            if t < 0.55:
                s = t / 0.55
                phi[j] = 6.3 - 4.3 * s ** 2.2 + 0.08 * np.sin(noise[j] * 6) * (1 - s)
            elif t < 0.65:
                s = (t - 0.55) / 0.1
                phi[j] = 2.0 - 2.9 * s ** 1.5
            else:
                s = (t - 0.65) / 0.35
                phi[j] = -0.9 * np.exp(-3.2 * s) * np.cos(TAU * 3.2 * s)
        k = ValueTracker(0)
        pos = lambda: np.array([X(phi[int(round(k.get_value()))]), Y(phi[int(round(k.get_value()))]) + 0.16, 0])
        ball = always_redraw(lambda: glow("#7fc8ff", 0.12).move_to(pos()))
        self.play(FadeIn(ax), Create(curve), run_time=1.2)
        self.add(ball)
        self.play(k.animate.set_value(int(0.65 * nT)), run_time=7.0, rate_func=linear)
        sparks = VGroup()
        for _ in range(70):
            c = rng.choice([PHOTON, PROTON, ELECTRON, GAS, WHITE])
            st = np.array([X(0) + rng.normal(0, 0.15), Y(0) + 0.2, 0])
            sh = np.array([rng.normal(0, 1.4), abs(rng.normal(1.2, 0.8)), 0])
            d = Dot(radius=0.04, color=c).move_to(st + sh)
            d.sh = sh
            sparks.add(d)
        self.play(k.animate.set_value(nT - 1),
                  LaggedStart(*[FadeIn(d, shift=d.sh, run_time=1.8) for d in sparks], lag_ratio=0.05),
                  run_time=5.0, rate_func=linear)
        self.wait(1.0)
