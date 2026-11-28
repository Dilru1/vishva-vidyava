"""One text-free still per book chapter (s00..s13), designed as stills: time-lapse across the frame,
zoom sequences, before/after splits. Same palette as the animation tiles. 1200x1200 px."""
import os
import numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Ellipse, ConnectionPatch, FancyArrowPatch
from scipy.ndimage import gaussian_filter

BG = "#05060f"
PROTON, NEUTRON, ELECTRON, PHOTON = "#ff5a5f", "#c3cad6", "#5ab0ff", "#ffe066"
DM, GAS, LAMBDA, BLUE = "#9b6bff", "#ff7eb6", "#2ec4b6", "#7fc8ff"
OUT = "output/chapters"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(21)
web = np.load("frames_hd/web.npy", mmap_mode="r")
eor = np.load("frames_hd/eor.npy", mmap_mode="r")
gal = np.load("frames_b/galaxies.npy")
mw = np.load("frames_b/milkyway.npy")
cmb = np.load("frames_hd/cmb.npy")
infl = np.load("frames_hd/inflation.npy")
wedge = np.load("frames_b/wedge.npy", mmap_mode="r")


def canvas():
    fig = plt.figure(figsize=(6, 6), dpi=200, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.set_facecolor(BG)
    return fig, ax


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.jpg", facecolor=BG, pil_kwargs={"quality": 88})
    plt.close(fig)


def glow(ax, x, y, r, c, layers=((3, .08), (1.8, .22), (1, 1)), z=5, tr=None):
    for f, a in layers:
        ax.add_patch(Circle((x, y), r * f, color=c, alpha=a, lw=0, zorder=z))


def timelapse(frames, idx):
    """columns of the image taken from successive frames: early on the left, late on the right"""
    n = frames.shape[1]
    out = np.empty(frames.shape[1:], np.float32)
    cols = np.linspace(0, n, len(idx) + 1).astype(int)
    k = np.interp(np.arange(n), np.linspace(0, n - 1, len(idx)), idx).astype(int)
    for c in range(n):
        out[:, c] = frames[k[c]][:, c]
    return out.astype(np.uint8)


# s00 Looking up: zoom sequence Earth -> Solar System -> Milky Way -> cosmic web (circles)
def s00():
    fig, ax = canvas()
    spots = [(0.12, 0.87, 0.07), (0.28, 0.68, 0.105), (0.48, 0.46, 0.145), (0.80, 0.15, 0.0)]
    # cosmic web big disc bottom-right
    big = (0.76, 0.22, 0.205)
    for (x, y, r), (x2, y2, r2) in zip(spots[:3], spots[1:3] + [big]):
        for s in (1, -1):
            ang = np.arctan2(y2 - y, x2 - x) + s * np.pi / 2
            ax.plot([x + r * np.cos(ang), x2 + r2 * np.cos(ang)], [y + r * np.sin(ang), y2 + r2 * np.sin(ang)],
                    color=BLUE, lw=0.8, alpha=0.55, zorder=1)
    # 1 Earth
    x, y, r = spots[0]
    ax.add_patch(Circle((x, y), r, color="#2b6cb0", zorder=3))
    for _ in range(6):
        e = Ellipse((x + rng.normal(0, .03), y + rng.normal(0, .03)), .04, .025, angle=rng.uniform(0, 180), color="#3f8f5a", zorder=4)
        ax.add_patch(e); e.set_clip_path(Circle((x, y), r, transform=ax.transData))
    ax.add_patch(Circle((x, y), r * 1.06, fill=False, ec="#9fd3ff", lw=2, alpha=.5, zorder=4))
    # 2 Solar System
    x, y, r = spots[1]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.5, zorder=2))
    glow(ax, x, y, .012, "#ffd166", z=4)
    for a, c, t in [(.03, "#b9b2a7", 1), (.05, "#e8c27a", 3), (.068, "#5ab0ff", 5.2), (.09, "#e07a5f", 2.2), (.108, "#e3b98a", .6)]:
        ax.add_patch(Circle((x, y), a, fill=False, ec="#5b647a", lw=.7, zorder=3))
        glow(ax, x + a * np.cos(t), y + a * np.sin(t), .005, c, z=4)
    # 3 Milky Way
    x, y, r = spots[2]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.5, zorder=2))
    im = ax.imshow(mw, extent=[x - r * .95, x + r * .95, y - r * .95, y + r * .95], zorder=3, interpolation="bilinear")
    im.set_clip_path(Circle((x, y), r, transform=ax.transData))
    glow(ax, x + r * .3, y, .006, "#ffd166", z=5)
    # 4 cosmic web
    x, y, r = big
    im = ax.imshow(web[-1], extent=[x - r, x + r, y - r, y + r], zorder=3, interpolation="bilinear", alpha=.75)
    im.set_clip_path(Circle((x, y), r, transform=ax.transData))
    im2 = ax.imshow(gal, extent=[x - r, x + r, y - r, y + r], zorder=4, interpolation="bilinear")
    im2.set_clip_path(Circle((x, y), r, transform=ax.transData))
    ax.add_patch(Circle((x, y), r, fill=False, ec="#1d2336", lw=1.5, zorder=5))
    save(fig, "s00")


# s01 First instant: one patch at three moments of inflation; ripples freeze and stretch (as in the inflation cone)
def s01():
    fig, ax = canvas()
    n = 512
    r2 = np.random.default_rng(7)
    k1 = np.fft.fftfreq(n) * n
    K = np.hypot(*np.meshgrid(k1, k1)); K[0, 0] = 1
    W, Fr = np.fft.fft2(r2.normal(size=(n, n))), np.fft.fft2(r2.normal(size=(n, n)))
    amp = K ** -1.0; amp[0, 0] = 0
    fld = lambda m, src=W: np.fft.ifft2(src * amp * m).real
    sig = fld(K < 200).std()
    cmap = matplotlib.colormaps["magma"]
    sizes = [(0.04, 0.06, 0.13, 1.6), (0.21, 0.13, 0.25, 6), (0.49, 0.44, 0.48, 60)]
    for k, (x, y, s_, kh) in enumerate(sizes):
        img = fld(K < kh) / sig + 0.55 * fld((K >= kh) & (K < 2.6 * kh), Fr) / sig
        ax.imshow(cmap(np.clip(.5 + img / 5.5, 0, 1))[..., :3], extent=[x, x + s_, y, y + s_], zorder=3 + k, interpolation="bilinear")
        ax.add_patch(Rectangle((x, y), s_, s_, fill=False, ec="#1d2336", lw=1.5, zorder=6 + k))
        if k:
            px, py, ps, _ = sizes[k - 1]
            for (a_, b_), (c_, d_) in [((px + ps, py + ps), (x, y + s_)), ((px + ps, py), (x, y))]:
                ax.plot([a_, c_], [b_, d_], color=BLUE, lw=.9, alpha=.6, zorder=2)
    save(fig, "s01")


# s02 First second: hot pair soup on the left cooling to photons + a few survivors on the right
def s02():
    fig, ax = canvas()
    grad = np.linspace(0, 1, 600)[None, :] * np.ones((600, 1))
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("t", ["#fff0c8", "#ff8a3d", "#5a1a10", BG])
    ax.imshow(cm(grad ** .9)[..., :3], extent=[0, 1, 0, 1], alpha=.55, zorder=0)
    for _ in range(140):
        x = rng.beta(1.2, 2.6); y = rng.uniform(.04, .96)
        if rng.random() < .5:
            ax.add_patch(Circle((x, y), .014, color=ELECTRON if rng.random() < .6 else "#b388ff", zorder=3))
            ax.add_patch(Circle((x + rng.normal(0, .02), y + rng.normal(0, .02)), .013, fill=False,
                                ec=ELECTRON if rng.random() < .6 else "#b388ff", lw=2, zorder=3))
    for _ in range(26):
        x, y = rng.uniform(.25, .6), rng.uniform(.06, .94)
        glow(ax, x, y, .012, "#ffffff", ((3, .1), (1.6, .3), (.7, 1)))
    xs = rng.uniform(.35, .98, 260); ys = rng.uniform(.03, .97, 260)
    ax.scatter(xs, ys, s=9, c=PHOTON, lw=0, zorder=2)
    for _ in range(4):
        x, y = rng.uniform(.75, .95), rng.uniform(.1, .9)
        ax.add_patch(Circle((x, y), .016, color=PROTON, zorder=4))
        ax.add_patch(Circle((x + .035, y + .01), .011, color=ELECTRON, zorder=4))
    save(fig, "s02")


# s03 First three minutes: protons and neutrons; helium-4 nuclei; a 75/25 ring
def s03():
    fig, ax = canvas()
    ax.add_patch(Rectangle((0, 0), 1, 1, color="#ff6a2b", alpha=.10, zorder=0))
    for _ in range(90):
        x, y = rng.uniform(.04, .96, 2)
        if (x - .5) ** 2 + (y - .5) ** 2 < .26 ** 2:
            continue
        ax.add_patch(Circle((x, y), .016, color=PROTON, zorder=3))
    for _ in range(6):
        while True:
            x, y = rng.uniform(.08, .92, 2)
            if (x - .5) ** 2 + (y - .5) ** 2 > .3 ** 2:
                break
        for dx, dy, c in [(-1, -1, PROTON), (1, 1, PROTON), (-1, 1, NEUTRON), (1, -1, NEUTRON)]:
            ax.add_patch(Circle((x + dx * .012, y + dy * .012), .014, color=c, zorder=4))
    # central ring 75 / 25 by mass
    from matplotlib.patches import Wedge
    ax.add_patch(Wedge((.5, .5), .2, 90, 90 + 270, width=.06, color=PROTON, zorder=5))
    ax.add_patch(Wedge((.5, .5), .2, 90 - 90, 90, width=.06, color="#ffd166", zorder=5))
    for dx, dy, c in [(-1, -1, PROTON), (1, 1, PROTON), (-1, 1, NEUTRON), (1, -1, NEUTRON)]:
        ax.add_patch(Circle((.5 + dx * .03, .5 + dy * .03), .034, color=c, zorder=6))
    glow(ax, .5, .5, .05, "#ffd166", ((2.4, .08), (1.6, .12)), z=5)
    save(fig, "s03")


# s04 Long fog: orange fog, photon random walk, a faint sound ring
def s04():
    fig, ax = canvas()
    f = gaussian_filter(rng.normal(size=(300, 300)), 12); f = (f - f.min()) / np.ptp(f)
    fog = np.dstack([np.full_like(f, 1.0), .55 + .1 * f, .26 + .05 * f])
    ax.imshow(fog, extent=[0, 1, 0, 1], alpha=.42, zorder=0)
    ax.add_patch(Circle((.5, .5), .3, fill=False, ec="#ffd9a8", lw=6, alpha=.35, zorder=2))
    glow(ax, .5, .5, .03, DM, ((3, .12), (1.8, .3), (1, .9)), z=2)
    for k in range(3):
        p = [rng.uniform(.15, .85, 2)]
        for _ in range(26):
            p.append(np.clip(p[-1] + rng.normal(0, .06, 2), .04, .96))
        p = np.array(p)
        ax.plot(p[:, 0], p[:, 1], color=PHOTON, lw=2, alpha=.85, zorder=3)
        glow(ax, *p[-1], .012, PHOTON, z=4)
    for _ in range(60):
        x, y = rng.uniform(.03, .97, 2)
        ax.add_patch(Circle((x, y), .011, color=PROTON, zorder=3))
        ax.add_patch(Circle((x + rng.normal(0, .04), y + rng.normal(0, .04)), .007, color=ELECTRON, zorder=3))
    save(fig, "s04")


# s05 Oldest light: fog on the left clears to the right, a zig-zag photon becomes straight, ends on the CMB
def s05():
    fig, ax = canvas()
    a = np.clip(1.6 - 2.6 * np.linspace(0, 1, 500), 0, 1)[None, :] * np.ones((500, 1))
    ax.imshow(np.dstack([np.full((500, 500), 1.), np.full((500, 500), .55), np.full((500, 500), .26), a * .42]),
              extent=[0, 1, 0, 1], zorder=0)
    ax.imshow(cmb, extent=[.5, .97, .6, .835], zorder=3, interpolation="bilinear")
    for y0 in (.3, .5):
        p = [np.array([.03, y0])]
        while p[-1][0] < .5:
            p.append(p[-1] + np.array([abs(rng.normal(.02, .015)), rng.normal(0, .05)]))
        p = np.array(p)
        ax.plot(p[:, 0], p[:, 1], color=PHOTON, lw=2, zorder=4)
        ax.annotate("", xy=(.96, y0 + .02), xytext=p[-1], arrowprops=dict(arrowstyle="-|>", color=PHOTON, lw=2), zorder=4)
    for _ in range(70):
        x, y = rng.uniform(.03, .97), rng.uniform(.03, .55)
        if x < .5:
            ax.add_patch(Circle((x, y), .011, color=PROTON, zorder=3))
            ax.add_patch(Circle((x + rng.normal(0, .04), y + rng.normal(0, .04)), .007, color=ELECTRON, zorder=3))
        else:
            ax.add_patch(Circle((x, y), .011, color=PROTON, zorder=3))
            ax.add_patch(Circle((x + .016, y + .008), .007, color=ELECTRON, zorder=3))
    save(fig, "s05")


# s06 Dark Ages: time-lapse of the cosmic web growing from smooth (left) to filaments (right)
def s06():
    fig, ax = canvas()
    ax.imshow(timelapse(web, np.linspace(5, 119, 9).astype(int)), extent=[0, 1, 0, 1], interpolation="bilinear")
    save(fig, "s06")


# s07 First stars: dim web with glowing first stars at the nodes, one bright
def s07():
    fig, ax = canvas()
    ax.imshow(web[-1], extent=[0, 1, 0, 1], interpolation="bilinear", alpha=.6)
    src = np.load("frames_hd/sources.npy")
    for fx, fy, w in src[:45]:
        glow(ax, fy, 1 - fx, .006 + .01 * w, "#e8f4ff")
    fx, fy, w = src[0]
    glow(ax, fy, 1 - fx, .05, "#cfe6ff", ((4, .05), (2.5, .1), (1.4, .25), (.6, 1)))
    save(fig, "s07")


# s08 Reionization: time-lapse of the 21-cm map, neutral (left) to ionized (right)
def s08():
    fig, ax = canvas()
    ax.imshow(timelapse(eor, np.linspace(0, 179, 12).astype(int)), extent=[0, 1, 0, 1], interpolation="bilinear")
    src = np.load("frames_hd/sources.npy")
    for fx, fy, w in src[:40]:
        glow(ax, fy, 1 - fx, .004 + .005 * w, "#ffffff", ((2.5, .15), (1, .9)))
    save(fig, "s08")


# s09 Galaxies and the cosmic web: galaxies on the web + a zoom onto one spiral
def s09():
    fig, ax = canvas()
    ax.imshow(web[-1], extent=[0, 1, 0, 1], interpolation="bilinear", alpha=.45)
    ax.imshow(gal, extent=[0, 1, 0, 1], interpolation="bilinear")
    x, y, r = .7, .7, .22
    sx, sy = .35, .4
    ax.add_patch(Circle((sx, sy), .025, fill=False, ec=BLUE, lw=1.5, zorder=6))
    for s in (1, -1):
        ang = np.arctan2(y - sy, x - sx) + s * np.pi / 2
        ax.plot([sx + .025 * np.cos(ang), x + r * np.cos(ang)], [sy + .025 * np.sin(ang), y + r * np.sin(ang)], color=BLUE, lw=.9, alpha=.7, zorder=6)
    ax.add_patch(Circle((x, y), r, color=BG, zorder=7))
    im = ax.imshow(mw, extent=[x - r * .9, x + r * .9, y - r * .9, y + r * .9], zorder=8, interpolation="bilinear")
    im.set_clip_path(Circle((x, y), r, transform=ax.transData))
    ax.add_patch(Circle((x, y), r, fill=False, ec=BLUE, lw=1.5, zorder=9))
    save(fig, "s09")


# s10 Sun and Earth: the Milky Way with the Sun marked, zoom onto the Solar System
def s10():
    fig, ax = canvas()
    ax.imshow(mw, extent=[-.05, 1.05, -.05, 1.05], interpolation="bilinear")
    sx, sy = .5 + .27 * 1.1 * .5, .5
    sx, sy = .62, .45
    glow(ax, sx, sy, .008, "#ffd166", z=6)
    x, y, r = .24, .2, .16
    for s in (1, -1):
        ang = np.arctan2(y - sy, x - sx) + s * np.pi / 2
        ax.plot([sx + .012 * np.cos(ang), x + r * np.cos(ang)], [sy + .012 * np.sin(ang), y + r * np.sin(ang)], color=BLUE, lw=.9, alpha=.7, zorder=6)
    ax.add_patch(Circle((x, y), r, color=BG, ec=BLUE, lw=1.5, zorder=7))
    glow(ax, x, y, .014, "#ffd166", z=8)
    for a, c, t in [(.04, "#b9b2a7", 1), (.065, "#e8c27a", 3), (.09, "#5ab0ff", 5.2), (.125, "#e07a5f", 2.2)]:
        ax.add_patch(Circle((x, y), a, fill=False, ec="#5b647a", lw=.8, zorder=8))
        glow(ax, x + a * np.cos(t), y + a * np.sin(t), .006, c, z=9)
    save(fig, "s10")


# s11 Speeds up: the same box at three times; matter thins out, the dark-energy fill stays the same
def s11():
    fig, ax = canvas()
    pm = rng.uniform(-.5, .5, (28, 2))
    for k, (s, cx, cy) in enumerate([(.16, .14, .82), (.3, .33, .58), (.56, .66, .3)]):
        ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s, color=LAMBDA, alpha=.25, ec="#8d97b0", lw=1.5, zorder=2 + k))
        for p in pm:
            ax.add_patch(Circle((cx + p[0] * s, cy + p[1] * s), .009, color=DM, zorder=3 + k))
    ax.add_patch(FancyArrowPatch((.2, .72), (.27, .66), arrowstyle="-|>", mutation_scale=14, color=BLUE, zorder=8))
    ax.add_patch(FancyArrowPatch((.44, .48), (.52, .42), arrowstyle="-|>", mutation_scale=14, color=BLUE, zorder=8))
    save(fig, "s11")


# s12 Today: a galaxy survey wedge
def s12():
    fig, ax = canvas()
    ax.imshow(wedge[-1], extent=[0, 1, 0, 1], interpolation="bilinear")
    ox, oy, R, half = np.load("frames_b/wedge_meta.npy")
    glow(ax, ox, 1 - oy, .012, "#5ab0ff", z=6)
    save(fig, "s12")


# s13 Tomorrow: possible futures fanning out from today
def s13():
    fig, ax = canvas()
    t = np.linspace(0, 1, 400)
    x0, y0 = .18, .22
    ax.plot(np.linspace(.03, x0, 50), y0 * (np.linspace(.03, x0, 50) / x0) ** .67, color="#c9d2e3", lw=3, zorder=3)
    futures = [("#ff6b6b", lambda u: y0 + .55 * u - .9 * u ** 2), (LAMBDA, lambda u: y0 + .08 * (np.exp(3.2 * u) - 1)),
               (BLUE, lambda u: y0 + .55 * u), ("#ff9f43", lambda u: y0 + .02 / (1.02 - u) - .02)]
    for c, f in futures:
        u = np.linspace(0, .82, 300)
        x = x0 + u
        y = f(u)
        ok = (y > 0.02) & (y < .98)
        ax.plot(x[ok], y[ok], color=c, lw=3, zorder=3)
        ax.plot(x[ok], y[ok], color=c, lw=10, alpha=.12, zorder=2)
    glow(ax, x0, y0, .014, "#ffffff", z=5)
    for _ in range(80):
        ax.add_patch(Circle(tuple(rng.uniform(0, 1, 2)), rng.uniform(.001, .003), color="#59627a", zorder=1))
    save(fig, "s13")


for f in [s00, s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13]:
    f()
print("ok")
