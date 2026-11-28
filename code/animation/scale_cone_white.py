"""Scale of the Universe: 9 rectangular panels (3:2), Earth -> observable Universe.
Same dark style as the animation tiles. Only numbers + units on scale bars (language-neutral).
Outputs: one A4-landscape PDF page + each panel as PDF and PNG."""
import os
import numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle
from matplotlib.transforms import Affine2D
from matplotlib import font_manager
from scipy.ndimage import gaussian_filter

for f in font_manager.findSystemFonts():
    if "Inter" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"
BG, EDGE, AX, TXT, BLUE = "#05060f", "#1d2336", "#5b647a", "#c9d2e3", "#7fc8ff"
rng = np.random.default_rng(42)
OUT = "output/scale"
os.makedirs(OUT, exist_ok=True)
HF = 2.0
PHF = 1 / 0.65
SHOW_BAR = False
BOXES = {}
os.makedirs(OUT + "/panels", exist_ok=True)
MW = np.load("frames_b/milkyway.npy")
WEB = np.load("frames_hd/web.npy", mmap_mode="r")[-1].copy()
GAL = np.load("frames_b/galaxies.npy")


def glow(ax, x, y, r, color, layers=((3.0, 0.07), (1.8, 0.2), (1.0, 1.0)), z=5):
    for f, a in layers:
        ax.add_patch(Circle((x, y), r * f, color=color, alpha=a, lw=0, zorder=z))


def prev_box(ax, w, h, cx=0, cy=0, W=1):
    """outline of the previous panel's field of view (min size so it stays visible)"""
    h = w * PHF
    mw = 0.07 * W
    if w >= mw:
        BOXES[ax] = (cx - w / 2, cy - h / 2, w, h)
    else:
        BOXES[ax] = (cx - mw / 2, cy - mw * h / w / 2, mw, mw * h / w)
    if w < mw:
        h, w = h * mw / w, mw
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, ec=BLUE, lw=0.7, ls=(0, (2, 1.5)), zorder=20))
    else:
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, ec=BLUE, lw=0.8, zorder=20))


def scalebar(ax, W, length, label):
    if not SHOW_BAR:
        return
    H = W * HF
    x0, y0 = W / 2 - 0.06 * W - length, -H / 2 + 0.08 * H
    ax.add_patch(FancyBboxPatch((x0 - 0.02 * W, y0 - 0.045 * H), length + 0.04 * W, 0.17 * H,
                                boxstyle="round,pad=0,rounding_size=%g" % (0.02 * W), fc=BG, ec="none", alpha=0.75, zorder=29))
    ax.plot([x0, x0 + length], [y0, y0], color=TXT, lw=2.2, solid_capstyle="butt", zorder=30)
    for xx in (x0, x0 + length):
        ax.plot([xx, xx], [y0 - 0.015 * H, y0 + 0.015 * H], color=TXT, lw=1.6, zorder=30)
    ax.text(x0 + length / 2, y0 + 0.035 * H, label, color=TXT, ha="center", va="bottom", fontsize=9, zorder=30)


def badge(ax, n, W):
    H = W * HF
    x, y = -W / 2 + 0.065 * W, H / 2 - 0.1 * H
    ax.add_patch(Circle((x, y), 0.038 * W, color="#0d1222", ec=BLUE, lw=1.2, zorder=40))
    ax.text(x, y, str(n), color=BLUE, ha="center", va="center", fontsize=10, fontweight="semibold", zorder=41)


def stars_bg(ax, W, n=120, col="#59627a"):
    H = W * HF
    ax.scatter(rng.uniform(-W / 2, W / 2, n), rng.uniform(-H / 2, H / 2, n), s=rng.uniform(0.02, 0.25, n), c=col, lw=0, zorder=1)


# ----------------------------------------------------------------------------- panels (units noted)
def p1_earth(ax):  # km
    W = 16000
    stars_bg(ax, W)
    R = 6371
    ax.add_patch(Circle((0, 0), R * 1.04, color="#9fd3ff", alpha=0.25, lw=0, zorder=4))
    disc = Circle((0, 0), R, color="#2b6cb0", lw=0, zorder=5)
    ax.add_patch(disc)
    for _ in range(16):
        e = Ellipse(rng.uniform(-R, R, 2) * 0.8, *rng.uniform(800, 2600, 2), angle=rng.uniform(0, 180), color="#3f8f5a", lw=0, zorder=6)
        ax.add_patch(e); e.set_clip_path(disc)
    for _ in range(22):
        e = Ellipse(rng.uniform(-R, R, 2), rng.uniform(1500, 4000), rng.uniform(150, 450), angle=rng.uniform(-30, 30), color="white", alpha=0.35, lw=0, zorder=7)
        ax.add_patch(e); e.set_clip_path(disc)
    sh = Rectangle((-R * 1.1, -R * 1.1), R * 0.9, R * 2.2, color="black", alpha=0.45, lw=0, zorder=8)
    ax.add_patch(sh); sh.set_clip_path(disc)
    scalebar(ax, W, 5000, "5 000 km")
    return W


def p2_moon(ax):  # km
    W = 1.0e6
    stars_bg(ax, W)
    ax.add_patch(Circle((0, 0), 384400, fill=False, ec=AX, lw=0.35, zorder=3))
    glow(ax, 0, 0, 6371 * 1.0, "#5ab0ff", ((4, 0.12), (2.2, 0.3), (1, 1)))
    th = np.radians(35)
    glow(ax, 384400 * np.cos(th), 384400 * np.sin(th), 1737 * 2.2, "#d9d9d9", ((5, 0.12), (2.5, 0.35), (1, 1)))
    prev_box(ax, 16000, 32000, W=W)
    scalebar(ax, W, 100000, "100 000 km")
    return W


def p3_inner(ax):  # AU
    W = 4.2
    stars_bg(ax, W)
    glow(ax, 0, 0, 0.06, "#ffd166", ((3, 0.08), (1.8, 0.25), (1, 1)))
    for a, col, ang in [(0.387, "#b9b2a7", 40), (0.723, "#e8c27a", 160), (1.0, "#5ab0ff", 300), (1.524, "#e07a5f", 210)]:
        ax.add_patch(Circle((0, 0), a, fill=False, ec=AX, lw=0.35, zorder=3))
        glow(ax, a * np.cos(np.radians(ang)), a * np.sin(np.radians(ang)), 0.025, col)
    ex, ey = np.cos(np.radians(300)), np.sin(np.radians(300))
    prev_box(ax, 1.0e6 / 1.496e8, 2.0e6 / 1.496e8, ex, ey, W=W)
    scalebar(ax, W, 1.0, "1 AU")
    return W


def p4_outer(ax):  # AU
    W = 105
    stars_bg(ax, W)
    glow(ax, 0, 0, 0.9, "#ffd166", ((3, 0.08), (1.8, 0.25), (1, 1)))
    for a in (0.39, 0.72, 1.0, 1.52):
        ax.add_patch(Circle((0, 0), a, fill=False, ec=AX, lw=0.25, alpha=0.6, zorder=3))
    for a, col, ang in [(5.2, "#e3b98a", 20), (9.58, "#e8d6a0", 130), (19.2, "#8fd3e0", 250), (30.1, "#5a7fd6", 330)]:
        ax.add_patch(Circle((0, 0), a, fill=False, ec=AX, lw=0.35, zorder=3))
        glow(ax, a * np.cos(np.radians(ang)), a * np.sin(np.radians(ang)), 0.6, col)
    r = rng.uniform(32, 48, 900); t = rng.uniform(0, 2 * np.pi, 900)
    ax.scatter(r * np.cos(t), r * np.sin(t), s=0.06, c="#8d97b0", lw=0, alpha=0.8, zorder=2)
    prev_box(ax, 4.2, 8.4, W=W)
    scalebar(ax, W, 10, "10 AU")
    return W


def p5_neigh(ax):  # pc
    W = 12
    stars_bg(ax, W, 60)
    glow(ax, 0, 0, 0.09, "#ffd166")
    known = [(1.34, 200, "#ffe2b0"), (1.83, 95, "#ff9a7a"), (2.4, 300, "#ff9a7a"), (2.64, 20, "#cfe0ff"), (2.9, 150, "#ff9a7a"),
             (3.2, 330, "#ffb38a"), (3.5, 60, "#ff9a7a"), (3.5, 250, "#ffe9c9"), (3.7, 120, "#ff9a7a"), (4.0, 10, "#ffd9a0")]
    for d, ang, col in known:
        glow(ax, d * np.cos(np.radians(ang)), d * np.sin(np.radians(ang)) * 0.95, rng.uniform(0.05, 0.1), col)
    for _ in range(45):
        d, ang = rng.uniform(1.5, 6.5), rng.uniform(0, 360)
        x, y = d * np.cos(np.radians(ang)), d * np.sin(np.radians(ang))
        if abs(y) < 3.9:
            glow(ax, x, y, rng.uniform(0.03, 0.065), rng.choice(["#ff9a7a", "#ffb38a", "#ffe2b0", "#ffffff", "#cfe0ff"]))
    prev_box(ax, 105 / 206265, 210 / 206265, W=W)
    scalebar(ax, W, 2, "2 pc")
    return W


def p6_milkyway(ax):  # kpc
    W = 48
    stars_bg(ax, W, 80)
    ax.imshow(MW, extent=[-8 - 15, -8 + 15, -15, 15], zorder=2, interpolation="bilinear")
    glow(ax, 0, 0, 0.25, "#ffd166", ((3, 0.15), (1.8, 0.35), (1, 1)))
    prev_box(ax, 0.012, 0.024, W=W)
    scalebar(ax, W, 10, "10 kpc")
    return W


def p7_localgroup(ax):  # kpc
    W = 1500
    stars_bg(ax, W, 90)
    mw_c, m31_c, m33_c = np.array([-330, -60]), np.array([360, 110]), np.array([470, -60])

    def gal(c, size, ang, incl):
        im = ax.imshow(MW, extent=[-size / 2, size / 2, -size / 2, size / 2], zorder=3, interpolation="bilinear")
        im.set_transform(Affine2D().scale(1, incl).rotate_deg(ang).translate(*c) + ax.transData)
        for f, a in ((5.0, 0.08), (3.0, 0.16), (1.6, 0.3)):
            ax.add_patch(Ellipse(tuple(c), size * f, size * f * max(incl, 0.45), angle=ang, color="#cfe0ff", alpha=a, lw=0, zorder=2))
    gal(mw_c, 30, 0, 1.0)
    gal(m31_c, 46, 38, 0.32)
    gal(m33_c, 18, -20, 0.6)
    for c, n, s in [(mw_c, 14, 90), (m31_c, 22, 110), (np.array([0, 0]), 10, 450)]:
        p = c + rng.normal(0, s, (n, 2))
        for x, y in p:
            if abs(x) < W / 2 * 0.95 and abs(y) < W / 3 * 0.9:
                glow(ax, x, y, rng.uniform(2.5, 5), "#aab6cc", ((2.5, 0.08), (1, 0.8)))
    prev_box(ax, 48, 96, *(mw_c + [8, 0]), W=W)
    scalebar(ax, W, 500, "500 kpc")
    return W


def p8_web(ax):  # Mpc
    W = 150
    H = 300
    web = WEB
    gal = GAL
    ax.imshow(web, extent=[-H / 2, H / 2, -H / 2, H / 2], zorder=1, interpolation="bilinear", alpha=0.55)
    ax.imshow(gal, extent=[-H / 2, H / 2, -H / 2, H / 2], zorder=2, interpolation="bilinear")
    prev_box(ax, 1.5, 3.0, W=W)
    scalebar(ax, W, 100, "100 Mpc")
    return W


def p9_universe(ax):  # Gpc
    W = 30.5
    n = 1400
    k = np.fft.fftfreq(n) * n
    K = np.hypot(*np.meshgrid(k, k)); K[0, 0] = 1
    f = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * K ** -0.6 * np.exp(-(K / 300) ** 2)).real
    f = np.exp(1.1 * f / f.std())
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) / (n / 2)
    rgb = matplotlib.colormaps["magma"](np.clip(np.log10(f) / 1.6 + 0.45, 0, 1))[..., :3] * 0.85
    rim = np.exp(-0.5 * ((r - 0.975) / 0.022) ** 2)[..., None] * np.array([1.0, 0.59, 0.24])
    img = np.clip(rgb * (r < 0.955)[..., None] + rim, 0, 1)
    a = (r < 1.0).astype(float)
    R = 14.3
    ax.imshow(np.dstack([img, a]), extent=[-R, R, -R, R], zorder=2, interpolation="bilinear")
    glow(ax, 0, 0, 0.12, "#5ab0ff", ((2.5, 0.2), (1, 1)))
    prev_box(ax, 0.15, 0.3, W=W)
    scalebar(ax, W, 10, "10 Gpc")
    return W


PANELS = [p1_earth, p2_moon, p3_inner, p4_outer, p5_neigh, p6_milkyway, p7_localgroup, p8_web, p9_universe]
NAMES = ["earth", "earth_moon", "inner_solar_system", "outer_solar_system", "solar_neighbourhood",
         "milky_way", "local_group", "cosmic_web", "observable_universe"]


def draw(ax, i):
    ax.set_facecolor(BG)
    W = PANELS[i](ax)
    H = W * HF
    ax.set_xlim(-W / 2, W / 2); ax.set_ylim(-H / 2, H / 2)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    clip = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.09", transform=ax.transAxes,
                          fc="none", ec=EDGE, lw=0.8, zorder=50, mutation_aspect=0.5)
    ax.add_patch(clip)
    for art in ax.get_children():
        if art is not clip and hasattr(art, "set_clip_path") and art.get_clip_path() is None:
            art.set_clip_path(clip)




# ---- cone layout: tiles grow from the Earth to the observable Universe
from matplotlib.patches import ConnectionPatch, Polygon
SIZES = ["16 000 km", "10$^6$ km", "4 AU", "100 AU", "12 pc", "50 kpc", "1.5 Mpc", "150 Mpc", "30 Gpc"]
mm = 1 / 25.4
PAGE, LABEL, SUFFIX = "white", "#2b2f3a", "-white"
FW, gap, nT, mx = 165.0, 1.2, 9, 1.6
h0, h1, asp = 9.0, None, 0.65          # tile height grows linearly; width = asp * height
h1 = 2 * ((FW - 2 * mx - (nT - 1) * gap) / asp / nT) - h0
hs = np.linspace(h0, h1, nT)
ws = asp * hs
lab = 4.5
FH = h1 + lab + 2.5
cy = (lab + h1 / 2) / FH                # common centre line (figure fraction)
fig = plt.figure(figsize=(FW * mm, FH * mm), facecolor=PAGE)
xs = mx + np.r_[0, np.cumsum(ws[:-1] + gap)]
# cone envelope behind the tiles
top = [(x / FW, cy + (h / 2 + 0.8) / FH) for x, h in zip(xs, hs)] + [((xs[-1] + ws[-1]) / FW, cy + (hs[-1] / 2 + 0.8) / FH)]
bot = [(x / FW, cy - (h / 2 + 0.8) / FH) for x, h in zip(xs, hs)] + [((xs[-1] + ws[-1]) / FW, cy - (hs[-1] / 2 + 0.8) / FH)]
fig.add_artist(Polygon([top[0], top[-1], bot[-1], bot[0]], closed=True, transform=fig.transFigure,
                       fc="#3a78c2", alpha=0.10, ec="#3a78c2", lw=0.5, zorder=0))
axes = []
for i in range(nT):
    HF = hs[i] / ws[i]
    ax = fig.add_axes([xs[i] / FW, cy - hs[i] / 2 / FH, ws[i] / FW, hs[i] / FH])
    draw(ax, i)
    axes.append(ax)
    fig.text((xs[i] + ws[i] / 2) / FW, cy - (hs[i] / 2 + 1.0) / FH, SIZES[i], color=LABEL, ha="center", va="top",
             fontsize=5.2 + 1.6 * i / (nT - 1))
for i in range(1, nT):
    a, b = axes[i - 1], axes[i]
    x, y, w, h = BOXES[b]
    for ya, yb in [(1, y + h), (0, y)]:
        fig.add_artist(ConnectionPatch(xyA=(1, ya), coordsA=a.transAxes, xyB=(x, yb), coordsB=b.transData,
                                       color="#3a78c2", lw=0.45, alpha=0.9, zorder=60))
os.makedirs(OUT + "/cone", exist_ok=True)
for ext, kw in [("pdf", {}), ("svg", {}), ("png", {"dpi": 400})]:
    fig.savefig(f"{OUT}/cone/scale-of-universe-cone{SUFFIX}.{ext}", facecolor=PAGE, **kw)
print("cone", FW, round(FH, 1), "mm; tiles", hs.round(1))
