"""Text-free animated graphs: axes only, labels go in the book/web caption."""
from common import *
from scipy.integrate import solve_ivp, quad

W, H = 6.8, 6.0
CEN = np.array([0.15, 0.0, 0])


def axes():
    return mini_axes(W, H, CEN)


def to_screen(o, x, y, xr, yr):
    return o + np.array([(x - xr[0]) / (xr[1] - xr[0]) * W, (y - yr[0]) / (yr[1] - yr[0]) * H, 0])


def partial(o, xs, ys, xr, yr, k, color, width=4, dot=True):
    def f():
        n = max(2, int(k.get_value() * (len(xs) - 1)) + 1)
        pts = [to_screen(o, x, y, xr, yr) for x, y in zip(xs[:n], ys[:n]) if np.isfinite(y)]
        pts = [p for p in pts if -0.05 <= (p - o)[1] <= H + 0.05]
        g = VGroup()
        if len(pts) > 1:
            g.add(VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(pts))
            if dot:
                g.add(Dot(pts[-1], radius=0.07, color=color))
        return g
    return always_redraw(f)


# ---------------------------------------------------------------- Ch 8.4
class ch08_4_density_eras(Scene):
    """log(energy density) vs log(a): radiation (a^-4), matter (a^-3), vacuum (constant)."""

    def construct(self):
        ax, o = axes()
        xr, yr = (-6.0, 1.0), (-1.5, 21.0)
        la = np.linspace(*xr, 400)
        comps = [(lambda l: np.log10(9e-5) - 4 * l, RAD), (lambda l: np.log10(0.31) - 3 * l, MATTER),
                 (lambda l: np.log10(0.69) + 0 * l, LAMBDA)]
        k = ValueTracker(0)
        curves = [partial(o, la, f(la), xr, yr, k, c, 4) for f, c in comps]

        def band():
            l = xr[0] + k.get_value() * (xr[1] - xr[0])
            vals = [f(l) for f, _ in comps]
            c = comps[int(np.argmax(vals))][1]
            x = to_screen(o, l, 0, xr, yr)[0]
            return VGroup(Rectangle(width=max(x - o[0], 0.01), height=H, stroke_width=0, fill_color=c, fill_opacity=0.08)
                          .move_to([(o[0] + x) / 2, o[1] + H / 2, 0]),
                          DashedLine([x, o[1], 0], [x, o[1] + H, 0], color=AXIS, stroke_width=2))
        bd = always_redraw(band)
        self.play(FadeIn(ax), run_time=0.6)
        self.add(bd, *curves)
        self.play(k.animate.set_value(1), run_time=10.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 8.5 / 18.8
def histories(models, t_lo=-1.6, t_hi=2.6):
    out = []
    for comps in models:
        def acc(t, y):
            a = max(y[0], 1e-4)
            return [y[1], -0.5 * a * sum(Om * (1 + 3 * w) * a ** (-3 * (1 + w)) for Om, w in comps)]
        stop_lo = lambda t, y: y[0] - 0.01
        stop_lo.terminal = True
        stop_hi = lambda t, y: y[0] - 9.0
        stop_hi.terminal = True
        Ok = 1 - sum(Om for Om, w in comps)
        comps2 = comps + [(Ok, -1 / 3)]
        def acc2(t, y, comps2=comps2):
            a = max(y[0], 1e-4)
            return [y[1], -0.5 * a * sum(Om * (1 + 3 * w) * a ** (-3 * (1 + w)) for Om, w in comps2)]
        b = solve_ivp(acc2, [0, t_lo], [1, 1], max_step=0.002, events=[stop_lo, stop_hi], rtol=1e-8)
        f = solve_ivp(acc2, [0, t_hi], [1, 1], max_step=0.002, events=[stop_lo, stop_hi], rtol=1e-8)
        t = np.r_[b.t[::-1], f.t[1:]]
        a = np.r_[b.y[0][::-1], f.y[0][1:]]
        out.append((t, a))
    return out


class ch08_5_expansion_histories(Scene):
    """a(t) for closed, critical and open matter universes and for LCDM, all matched today (dot)."""

    def construct(self):
        ax, o = axes()
        xr, yr = (-1.6, 2.6), (0, 4.0)
        models = [[(3.0, 0)], [(1.0, 0)], [(0.3, 0)], [(0.3, 0), (0.7, -1)]]
        cols = ["#ff6b6b", WHITE, ELECTRON, LAMBDA]
        hs = histories(models, *xr)
        k = ValueTracker(0)
        T = np.linspace(*xr, 900)
        curves = []
        for (t, a), c in zip(hs, cols):
            ai = np.interp(T, t, a, left=np.nan, right=np.nan)
            curves.append(partial(o, T, ai, xr, yr, k, c, 4))
        today = VGroup(DashedLine(to_screen(o, 0, 0, xr, yr), to_screen(o, 0, 4, xr, yr), color=AXIS, stroke_width=2),
                       glow(WHITE, 0.06).move_to(to_screen(o, 0, 1, xr, yr)))
        self.play(FadeIn(ax), FadeIn(today), run_time=0.8)
        self.add(*curves)
        self.play(k.animate.set_value(1), run_time=10.0, rate_func=linear)
        self.wait(1.5)


class ch18_8_fates(Scene):
    """Futures: recollapse (crunch), LCDM (exponential), quintessence (w=-0.8), phantom (w=-1.5, big rip)."""

    def construct(self):
        ax, o = axes()
        xr, yr = (-1.2, 2.4), (0, 6.0)
        models = [[(1.4, 0), (-0.4, -1)], [(0.3, 0), (0.7, -1)], [(0.3, 0), (0.7, -0.8)], [(0.3, 0), (0.7, -1.5)]]
        cols = ["#ff6b6b", LAMBDA, "#7fc8ff", "#ff9f43"]
        hs = histories(models, *xr)
        T = np.linspace(*xr, 900)
        k = ValueTracker(0)
        curves = [partial(o, T, np.interp(T, t, a, left=np.nan, right=np.nan), xr, yr, k, c, 4) for (t, a), c in zip(hs, cols)]
        today = VGroup(DashedLine(to_screen(o, 0, 0, xr, yr), to_screen(o, 0, 6, xr, yr), color=AXIS, stroke_width=2),
                       glow(WHITE, 0.06).move_to(to_screen(o, 0, 1, xr, yr)))
        self.play(FadeIn(ax), FadeIn(today), run_time=0.8)
        self.add(*curves)
        self.play(k.animate.set_value(1), run_time=10.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 11.2
class ch11_2_bbn_abundances(Scene):
    """Schematic mass fractions vs log time (1 s to 3 h): n, p, D, 3He, 4He, 7Li."""

    def construct(self):
        ax, o = axes()
        xr, yr = (0.0, 4.0), (-10.5, 0.3)
        lt = np.linspace(*xr, 500)
        t = 10 ** lt
        sig = lambda x: 1 / (1 + np.exp(-x))
        T = 1.0 / np.sqrt(t)
        Xeq = 1 / (1 + np.exp(1.293 / T))
        Xn = np.minimum(Xeq * 0 + np.where(T > 0.8, Xeq, 0.155 * np.exp(-t / 880)), 0.5)
        Xn = np.maximum(Xn * np.exp(-(t / 210) ** 4), 1e-12)
        Y = 0.247 * sig((lt - np.log10(200)) / 0.04) + 1e-12 * t
        D = 10 ** np.interp(lt, [0, 1, 2.0, 2.3, 2.6, 3.0, 4.0], [-12, -11, -4.5, -2.2, -3.6, -4.6, -4.62])
        He3 = 10 ** np.interp(lt, [0, 1, 2.0, 2.3, 2.6, 4.0], [-13, -12, -6.5, -4.4, -4.9, -4.95])
        Li = 10 ** np.interp(lt, [0, 1.5, 2.2, 2.5, 4.0], [-14, -13, -10.5, -9.2, -9.3])
        Xp = 1 - Xn - Y
        series = [(Xn, NEUTRON), (Xp, PROTON), (Y, PHOTON), (D, ELECTRON), (He3, "#7fe0d0"), (Li, "#7ee081")]
        k = ValueTracker(0)
        curves = [partial(o, lt, np.log10(np.maximum(s, 1e-14)), xr, yr, k, c, 4) for s, c in series]
        self.play(FadeIn(ax), run_time=0.6)
        self.add(*curves)
        self.play(k.animate.set_value(1), run_time=10.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 12.1
class ch12_1_blackbody_cooling(Scene):
    """Planck spectrum (log-log) as the radiation cools by a factor 30: peak moves to lower frequency, amplitude falls as T^3."""

    def construct(self):
        ax, o = axes()
        xr, yr = (-2.2, 1.6), (-5.6, 0.6)
        lx = np.linspace(*xr, 500)
        B = lambda T: np.log10(np.maximum((10 ** lx) ** 3 / np.expm1(np.minimum(10 ** lx / T, 700)), 1e-30))
        Tt = ValueTracker(1.0)
        pts = lambda T: [to_screen(o, x, y, xr, yr) for x, y in zip(lx, B(T) - B(1.0).max()) if yr[0] <= y <= yr[1]]
        col = lambda T: interpolate_color(ManimColor("#ff4d4d"), ManimColor("#fff1c1"), np.clip(np.log10(T * 30) / np.log10(30), 0, 1))
        cur = always_redraw(lambda: VMobject(stroke_color=col(Tt.get_value()), stroke_width=5).set_points_as_corners(pts(Tt.get_value())))
        self.play(FadeIn(ax), run_time=0.6)
        self.add(cur)
        self.wait(0.8)
        for Tn in [1 / 3.1, 1 / 10, 1 / 30]:
            ghost = VMobject(stroke_color=col(Tt.get_value()), stroke_width=2, stroke_opacity=0.35).set_points_as_corners(pts(Tt.get_value()))
            self.add(ghost)
            self.play(Tt.animate.set_value(Tn), run_time=3.0, rate_func=smooth)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 15.3
class ch15_3_growth_factor(Scene):
    """Linear growth factor D(a): matter-only (D = a, dashed) vs LCDM, where growth stalls once Lambda dominates."""

    def construct(self):
        ax, o = axes()
        xr, yr = (0.0, 2.0), (0.0, 2.0)
        a = np.linspace(0.005, 2.0, 400)
        Om, OL = 0.31, 0.69
        E = lambda x: np.sqrt(Om / x ** 3 + OL)
        D = np.array([2.5 * Om * E(x) * quad(lambda y: 1 / (y * E(y)) ** 3, 0, x)[0] for x in a])
        k = ValueTracker(0)
        eds = partial(o, a, a, xr, yr, k, "#c9d2e3", 3)
        lc = partial(o, a, D, xr, yr, k, LAMBDA, 5)
        today = DashedLine(to_screen(o, 1, 0, xr, yr), to_screen(o, 1, 2, xr, yr), color=AXIS, stroke_width=2)
        self.play(FadeIn(ax), FadeIn(today), run_time=0.8)
        self.add(eds, lc)
        self.play(k.animate.set_value(1), run_time=9.0, rate_func=linear)
        self.wait(1.5)


# ---------------------------------------------------------------- Ch 17.6
class ch17_6_global_21cm(Scene):
    """Sky-averaged 21-cm brightness temperature vs redshift (illustrative shape)."""

    def construct(self):
        def xHI(z):
            y, yre, dy = (1 + z) ** 1.5, (1 + 7.7) ** 1.5, 1.5 * (1 + 7.7) ** 0.5 * 1.4
            return 1 - 0.5 * (1 + np.tanh((yre - y) / dy))

        def dTb(z):
            u = np.log(1 + z)
            g = lambda zc, w, A: A * np.exp(-0.5 * ((u - np.log(1 + zc)) / w) ** 2)
            return (g(85, 0.45, -40) + g(17, 0.17, -160) + g(10.5, 0.12, 25)) * xHI(z)
        ax, o = axes()
        xr, yr = (-np.log(201), -np.log(6.5)), (-180, 45)
        xs = np.linspace(*xr, 700)
        ys = dTb(np.exp(-xs) - 1)
        bands = VGroup()
        for z1, z2, c in [(200, 30, "#2b3350"), (30, 15, "#3a2f55"), (15, 6.5, "#1f4a4a")]:
            x1, x2 = to_screen(o, -np.log(1 + z1), 0, xr, yr)[0], to_screen(o, -np.log(1 + z2), 0, xr, yr)[0]
            bands.add(Rectangle(width=x2 - x1, height=H, stroke_width=0, fill_color=c, fill_opacity=0.5).move_to([(x1 + x2) / 2, o[1] + H / 2, 0]))
        zero = DashedLine(to_screen(o, xr[0], 0, xr, yr), to_screen(o, xr[1], 0, xr, yr), color=AXIS, stroke_width=2)
        k = ValueTracker(0)
        cur = partial(o, xs, ys, xr, yr, k, "#7fc8ff", 5)
        self.play(FadeIn(bands), FadeIn(ax), Create(zero), run_time=1.0)
        self.add(cur)
        self.play(k.animate.set_value(1), run_time=9.0, rate_func=linear)
        self.wait(1.5)
