"""Wide (3:1) chapter panoramas s00..s13 that read left -> right as a small story. Text-free.
2700 x 900 px JPG, for a full-width figure at each chapter opening."""
import os
import numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Ellipse, FancyArrowPatch, Wedge
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter, rotate

BG = "#05060f"
PROTON, NEUTRON, ELECTRON, PHOTON = "#ff5a5f", "#c3cad6", "#5ab0ff", "#ffe066"
DM, GAS, LAMBDA, BLUE = "#9b6bff", "#ff7eb6", "#2ec4b6", "#7fc8ff"
OUT = "output/banners"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(33)
W, H = 3.0, 1.0
web = np.load("frames_hd/web.npy", mmap_mode="r")
eor = np.load("frames_hd/eor.npy", mmap_mode="r")
gal = np.load("frames_b/galaxies.npy")
mw = np.load("frames_b/milkyway.npy")
cmb = np.load("frames_hd/cmb.npy")
wedge = np.load("frames_b/wedge.npy", mmap_mode="r")
src = np.load("frames_hd/sources.npy")


def canvas():
    fig = plt.figure(figsize=(9, 3), dpi=300, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off"); ax.set_facecolor(BG)
    return fig, ax


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.jpg", facecolor=BG, pil_kwargs={"quality": 86}); plt.close(fig)


def glow(ax, x, y, r, c, layers=((3, .08), (1.8, .22), (1, 1)), z=5):
    for f, a in layers:
        ax.add_patch(Circle((x, y), r * f, color=c, alpha=a, lw=0, zorder=z))


def zoomlines(ax, a, b, z=1, alpha=.55):
    (x, y, r), (x2, y2, r2) = a, b
    for s in (1, -1):
        ang = np.arctan2(y2 - y, x2 - x) + s * np.pi / 2
        ax.plot([x + r * np.cos(ang), x2 + r2 * np.cos(ang)], [y + r * np.sin(ang), y2 + r2 * np.sin(ang)],
                color=BLUE, lw=.8, alpha=alpha, zorder=z)


def disc_image(ax, img, x, y, r, z=3, alpha=1, scale=1.0):
    im = ax.imshow(img, extent=[x - r * scale, x + r * scale, y - r * scale, y + r * scale], zorder=z,
                   interpolation="bilinear", alpha=alpha)
    im.set_clip_path(Circle((x, y), r, transform=ax.transData))
    return im


def timelapse(frames, idx, rows=None):
    f0 = frames[0] if rows is None else frames[0][rows]
    n = f0.shape[1]
    out = np.empty(f0.shape, np.uint8)
    k = np.interp(np.arange(n), np.linspace(0, n - 1, len(idx)), idx).astype(int)
    for c in range(n):
        fr = frames[k[c]] if rows is None else frames[k[c]][rows]
        out[:, c] = fr[:, c]
    return out


def stars(ax, n=150):
    ax.scatter(rng.uniform(0, W, n), rng.uniform(0, H, n), s=rng.uniform(.2, 2.5, n), c="#59627a", lw=0, zorder=0)


# 0: Earth -> Solar System -> neighbours -> Milky Way -> Local Group -> cosmic web
def s00():
    fig, ax = canvas(); stars(ax)
    C = [(0.17, .5, .085), (0.52, .5, .13), (0.95, .5, .17), (1.48, .5, .22), (2.05, .5, .25), (2.66, .5, .3)]
    for a, b in zip(C[:-1], C[1:]):
        zoomlines(ax, (a[0], a[1], .02), b)
    x, y, r = C[0]
    ax.add_patch(Circle((x, y), r, color="#2b6cb0", zorder=3))
    clip = Circle((x, y), r, transform=ax.transData)
    for _ in range(6):
        e = Ellipse((x + rng.normal(0, .03), y + rng.normal(0, .03)), .05, .03, angle=rng.uniform(0, 180), color="#3f8f5a", zorder=4)
        ax.add_patch(e); e.set_clip_path(clip)
    ax.add_patch(Circle((x, y), r * 1.06, fill=False, ec="#9fd3ff", lw=2, alpha=.5, zorder=4))
    x, y, r = C[1]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.2, zorder=2))
    glow(ax, x, y, .012, "#ffd166", z=4)
    for a, c, t in [(.03, "#b9b2a7", 1), (.05, "#e8c27a", 3), (.07, "#5ab0ff", 5.2), (.095, "#e07a5f", 2.2), (.12, "#e3b98a", .6)]:
        ax.add_patch(Circle((x, y), a, fill=False, ec="#5b647a", lw=.7, zorder=3))
        glow(ax, x + a * np.cos(t), y + a * np.sin(t), .005, c, z=4)
    x, y, r = C[2]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.2, zorder=2))
    glow(ax, x, y, .01, "#ffd166", z=4)
    for _ in range(26):
        d, t = rng.uniform(.03, .15), rng.uniform(0, 2 * np.pi)
        glow(ax, x + d * np.cos(t), y + d * np.sin(t), rng.uniform(.003, .007), rng.choice(["#ff9a7a", "#ffe2b0", "#ffffff", "#cfe0ff"]), z=4)
    x, y, r = C[3]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.2, zorder=2))
    disc_image(ax, mw, x, y, r, scale=.95)
    glow(ax, x + .07, y, .007, "#ffd166", z=6)
    x, y, r = C[4]
    ax.add_patch(Circle((x, y), r, color="#0b0e1c", ec="#1d2336", lw=1.2, zorder=2))
    for gx, gy, s, inc, ang in [(x - .08, y - .03, .035, 1, 0), (x + .09, y + .05, .05, .35, 35), (x + .13, y - .05, .022, .6, -20)]:
        im = ax.imshow(mw, extent=[-s, s, -s, s], zorder=4, interpolation="bilinear")
        from matplotlib.transforms import Affine2D
        im.set_transform(Affine2D().scale(1, inc).rotate_deg(ang).translate(gx, gy) + ax.transData)
        im.set_clip_path(Circle((x, y), r, transform=ax.transData))
    for _ in range(18):
        glow(ax, x + rng.normal(0, .08), y + rng.normal(0, .07), .004, "#aab6cc", z=4)
    x, y, r = C[5]
    disc_image(ax, web[-1], x, y, r, alpha=.7)
    disc_image(ax, gal, x, y, r, z=4)
    ax.add_patch(Circle((x, y), r, fill=False, ec="#1d2336", lw=1.2, zorder=5))
    save(fig, "s00")


# 1: a patch at five moments of inflation (ripples freeze and stretch)
def s01():
    fig, ax = canvas()
    n = 512; r2 = np.random.default_rng(7)
    k1 = np.fft.fftfreq(n) * n; K = np.hypot(*np.meshgrid(k1, k1)); K[0, 0] = 1
    Wn, Fr = np.fft.fft2(r2.normal(size=(n, n))), np.fft.fft2(r2.normal(size=(n, n)))
    amp = K ** -1.0; amp[0, 0] = 0
    fld = lambda m, s=Wn: np.fft.ifft2(s * amp * m).real
    sig = fld(K < 200).std(); cm = matplotlib.colormaps["magma"]
    sz = [.12, .2, .33, .55, .9]; kh = [1.6, 4, 10, 25, 70]
    xs = [.05]
    for a, b in zip(sz[:-1], sz[1:]):
        xs.append(xs[-1] + a + .1)
    prev = None
    for s, x, k in zip(sz, xs, kh):
        y = .5 - s / 2
        img = fld(K < k) / sig + .55 * fld((K >= k) & (K < 2.6 * k), Fr) / sig
        ax.imshow(cm(np.clip(.5 + img / 5.5, 0, 1))[..., :3], extent=[x, x + s, y, y + s], zorder=3, interpolation="bilinear")
        ax.add_patch(Rectangle((x, y), s, s, fill=False, ec="#1d2336", lw=1.2, zorder=4))
        if prev:
            px, py, ps = prev
            for (a1, b1), (c1, d1) in [((px + ps, py + ps), (x, y + s)), ((px + ps, py), (x, y))]:
                ax.plot([a1, c1], [b1, d1], color=BLUE, lw=.8, alpha=.6, zorder=2)
        prev = (x, y, s)
    save(fig, "s01")


# 2: hot pair soup (left) -> annihilation flashes -> photons and a few survivors (right)
def s02():
    fig, ax = canvas()
    cm = LinearSegmentedColormap.from_list("t", ["#fff0c8", "#ff8a3d", "#5a1a10", BG])
    ax.imshow(cm(np.linspace(0, 1, 900)[None, :] ** .9 * np.ones((300, 1)))[..., :3], extent=[0, W, 0, H], alpha=.55, zorder=0)
    for _ in range(260):
        x = W * rng.beta(1.1, 3.0); y = rng.uniform(.04, .96)
        c = ELECTRON if rng.random() < .6 else "#b388ff"
        ax.add_patch(Circle((x, y), .016, color=c, zorder=3))
        ax.add_patch(Circle((x + rng.normal(0, .025), y + rng.normal(0, .025)), .015, fill=False, ec=c, lw=1.8, zorder=3))
    for _ in range(40):
        glow(ax, rng.uniform(.8, 1.7), rng.uniform(.06, .94), .014, "#ffffff", ((3, .1), (1.6, .3), (.7, 1)))
    ax.scatter(rng.uniform(1.0, W, 700), rng.uniform(.02, .98, 700), s=7, c=PHOTON, lw=0, zorder=2)
    for _ in range(7):
        x, y = rng.uniform(2.3, 2.9), rng.uniform(.1, .9)
        ax.add_patch(Circle((x, y), .018, color=PROTON, zorder=4)); ax.add_patch(Circle((x + .04, y + .01), .012, color=ELECTRON, zorder=4))
    save(fig, "s02")


# 3: free protons and neutrons (left) -> deuterium -> helium-4 (right), with the 75/25 ring
def s03():
    fig, ax = canvas()
    ax.add_patch(Rectangle((0, 0), W, H, color="#ff6a2b", alpha=.08, zorder=0))
    def nuc(x, y, parts, r=.016):
        offs = {1: [(0, 0)], 2: [(-.6, 0), (.6, 0)], 4: [(-.6, -.6), (.6, .6), (-.6, .6), (.6, -.6)]}[len(parts)]
        for (dx, dy), c in zip(offs, parts):
            ax.add_patch(Circle((x + dx * r * 1.4, y + dy * r * 1.4), r, color=c, zorder=4))
    for _ in range(70):
        x, y = rng.uniform(.03, .85), rng.uniform(.05, .95)
        nuc(x, y, [PROTON if rng.random() < .875 else NEUTRON])
    for _ in range(14):
        nuc(rng.uniform(.95, 1.75), rng.uniform(.08, .92), [PROTON, NEUTRON])
    for _ in range(40):
        nuc(rng.uniform(.95, 1.75), rng.uniform(.05, .95), [PROTON])
    for _ in range(9):
        x, y = rng.uniform(1.9, 2.35), rng.uniform(.08, .92)
        nuc(x, y, [PROTON, PROTON, NEUTRON, NEUTRON], .017)
    for _ in range(30):
        nuc(rng.uniform(1.9, 2.35), rng.uniform(.05, .95), [PROTON])
    cx, cy = 2.68, .5
    ax.add_patch(Wedge((cx, cy), .25, 90, 360, width=.07, color=PROTON, zorder=5))
    ax.add_patch(Wedge((cx, cy), .25, 0, 90, width=.07, color="#ffd166", zorder=5))
    nuc(cx, cy, [PROTON, PROTON, NEUTRON, NEUTRON], .035)
    for x in (.9, 1.82):
        ax.add_patch(FancyArrowPatch((x - .03, .5), (x + .07, .5), arrowstyle="-|>", mutation_scale=16, color=BLUE, zorder=6))
    save(fig, "s03")


# 4: the long fog: photons random-walk; a sound shell grows (three stages)
def s04():
    fig, ax = canvas()
    f = gaussian_filter(rng.normal(size=(300, 900)), 14); f = (f - f.min()) / np.ptp(f)
    ax.imshow(np.dstack([np.ones_like(f), .55 + .1 * f, .26 + .05 * f]), extent=[0, W, 0, H], alpha=.4, zorder=0)
    for cx, r in [(.5, .08), (1.45, .22), (2.45, .38)]:
        ax.add_patch(Circle((cx, .5), r, fill=False, ec="#ffd9a8", lw=5, alpha=.45, zorder=2))
        glow(ax, cx, .5, .03, DM, ((3, .12), (1.8, .3), (1, .9)), z=2)
    for _ in range(120):
        x, y = rng.uniform(.03, W - .03), rng.uniform(.03, .97)
        ax.add_patch(Circle((x, y), .011, color=PROTON, zorder=3))
        ax.add_patch(Circle((x + rng.normal(0, .04), y + rng.normal(0, .04)), .007, color=ELECTRON, zorder=3))
    for k in range(4):
        p = [np.array([rng.uniform(.2, 2.8), rng.uniform(.2, .8)])]
        for _ in range(24):
            p.append(np.clip(p[-1] + rng.normal(0, .06, 2), [.03, .03], [W - .03, .97]))
        p = np.array(p); ax.plot(p[:, 0], p[:, 1], color=PHOTON, lw=1.8, alpha=.9, zorder=4)
    save(fig, "s04")


# 5: fog (left) clears (middle); photons zig-zag then fly straight to the CMB sky (right)
def s05():
    fig, ax = canvas()
    a = np.clip(1.5 - 2.4 * np.linspace(0, 1, 900) * 1.5, 0, 1)[None, :] * np.ones((300, 1))
    ax.imshow(np.dstack([np.ones((300, 900)), np.full((300, 900), .55), np.full((300, 900), .26), a * .45]), extent=[0, W, 0, H], zorder=0)
    ax.imshow(cmb, extent=[2.0, 2.96, .26, .74], zorder=3, interpolation="bilinear")
    for y0 in (.25, .5, .75):
        p = [np.array([.04, y0])]
        while p[-1][0] < 1.0:
            p.append(p[-1] + np.array([abs(rng.normal(.03, .02)), rng.normal(0, .05)]))
        p = np.array(p); ax.plot(p[:, 0], p[:, 1], color=PHOTON, lw=2, zorder=4)
        ax.annotate("", xy=(1.95, .5 + (y0 - .5) * .5), xytext=p[-1], arrowprops=dict(arrowstyle="-|>", color=PHOTON, lw=2), zorder=4)
    for _ in range(110):
        x, y = rng.uniform(.03, 1.9), rng.uniform(.03, .97)
        ax.add_patch(Circle((x, y), .011, color=PROTON, zorder=3))
        if x < 1.0:
            ax.add_patch(Circle((x + rng.normal(0, .045), y + rng.normal(0, .045)), .007, color=ELECTRON, zorder=3))
        else:
            ax.add_patch(Circle((x + .016, y + .008), .007, color=ELECTRON, zorder=3))
    save(fig, "s05")


# 6: Dark Ages: the web grows from smooth (left) to filaments (right)
def s06():
    fig, ax = canvas()
    rows = slice(340, 340 + 341)
    ax.imshow(timelapse(web, np.linspace(5, 119, 12).astype(int), rows), extent=[0, W, 0, H], aspect="auto", interpolation="bilinear")
    save(fig, "s06")


# 7: first stars switch on: none on the left, many on the right
def s07():
    fig, ax = canvas()
    rows = slice(340, 681)
    ax.imshow(web[-1][rows], extent=[0, W, 0, H], aspect="auto", interpolation="bilinear", alpha=.6)
    for fx, fy, w in src:
        x, y = fy * W, 1 - (fx * 1024 - 340) / 341
        if 0 < y < 1 and rng.random() < x / W * 1.3:
            glow(ax, x, y, .008 + .012 * w * x / W, "#e8f4ff")
    save(fig, "s07")


# 8: reionization: 21-cm map from neutral (left) to ionized (right), like a lightcone
def s08():
    fig, ax = canvas()
    rows = slice(340, 681)
    ax.imshow(timelapse(eor, np.linspace(0, 179, 16).astype(int), rows), extent=[0, W, 0, H], aspect="auto", interpolation="bilinear")
    save(fig, "s08")


# 9: galaxies on the web, zoom to one spiral (right)
def s09():
    fig, ax = canvas()
    ax.imshow(web[-1][300:641], extent=[0, 2.1, 0, 1], aspect="auto", interpolation="bilinear", alpha=.45)
    ax.imshow(gal[300:641, :, :], extent=[0, 2.1, 0, 1], aspect="auto", interpolation="bilinear")
    sx, sy = 1.55, .52
    ax.add_patch(Circle((sx, sy), .03, fill=False, ec=BLUE, lw=1.5, zorder=6))
    zoomlines(ax, (sx, sy, .03), (2.55, .5, .42), z=6, alpha=.7)
    ax.add_patch(Circle((2.55, .5), .42, color=BG, zorder=7))
    disc_image(ax, mw, 2.55, .5, .42, z=8, scale=.9)
    ax.add_patch(Circle((2.55, .5), .42, fill=False, ec=BLUE, lw=1.5, zorder=9))
    save(fig, "s09")


# 10: the Milky Way with the Sun -> the Solar System -> the Earth
def s10():
    fig, ax = canvas(); stars(ax, 120)
    ax.imshow(mw, extent=[.02, 1.02, 0, 1], interpolation="bilinear")
    sx, sy = .52 + .27 * .4, .5
    glow(ax, sx + .02, sy, .01, "#ffd166", z=6)
    A = (sx + .02, sy, .02); B = (1.75, .5, .4); C = (2.62, .5, .2)
    zoomlines(ax, A, B, z=1); zoomlines(ax, (B[0] + .09, B[1] + .0, .01), C, z=1)
    ax.add_patch(Circle(B[:2], B[2], color=BG, ec=BLUE, lw=1.5, zorder=7))
    glow(ax, *B[:2], .02, "#ffd166", z=8)
    for a, c, t in [(.06, "#b9b2a7", 1), (.1, "#e8c27a", 3), (.14, "#5ab0ff", 0), (.2, "#e07a5f", 2.2), (.32, "#e3b98a", 4.2)]:
        ax.add_patch(Circle(B[:2], a, fill=False, ec="#5b647a", lw=.8, zorder=8))
        glow(ax, B[0] + a * np.cos(t), B[1] + a * np.sin(t), .008, c, z=9)
    x, y, r = C
    ax.add_patch(Circle((x, y), r, color="#2b6cb0", zorder=8))
    clip = Circle((x, y), r, transform=ax.transData)
    for _ in range(9):
        e = Ellipse((x + rng.normal(0, .07), y + rng.normal(0, .07)), .12, .07, angle=rng.uniform(0, 180), color="#3f8f5a", zorder=9)
        ax.add_patch(e); e.set_clip_path(clip)
    ax.add_patch(Circle((x, y), r * 1.05, fill=False, ec="#9fd3ff", lw=2, alpha=.5, zorder=9))
    save(fig, "s10")


# 11: the same comoving box at four times: matter thins out, dark energy (teal) stays the same
def s11():
    fig, ax = canvas()
    pm = rng.uniform(-.5, .5, (30, 2)); pr = rng.uniform(-.5, .5, (30, 2))
    boxes = [(.2, .22), (.62, .36), (1.3, .56), (2.35, .86)]
    for k, (cx, s) in enumerate(boxes):
        ax.add_patch(Rectangle((cx - s / 2, .5 - s / 2), s, s, color=LAMBDA, alpha=.25, ec="#8d97b0", lw=1.4, zorder=2))
        for p in pm:
            ax.add_patch(Circle((cx + p[0] * s, .5 + p[1] * s), .01, color=DM, zorder=3))
        col = matplotlib.colors.to_hex(np.array(matplotlib.colors.to_rgb("#ffd166")) * (1 - k / 4) + np.array(matplotlib.colors.to_rgb("#ff4d4d")) * k / 4)
        for p in pr:
            ax.add_patch(Circle((cx + p[0] * s, .5 + p[1] * s), .006, color=col, alpha=max(.15, 1 - k * .28), zorder=3))
    save(fig, "s11")


# 12: a galaxy survey: observer on the left, the cone opens to the right
def s12():
    fig, ax = canvas()
    w = np.rot90(np.asarray(wedge[-1]), -1)
    ax.imshow(w, extent=[0, 3.0, -1.0, 2.0], interpolation="bilinear")
    ox, oy, R, half = np.load("frames_b/wedge_meta.npy")
    glow(ax, 3.0 * (1 - oy), 2.0 - 3.0 * ox, .015, "#5ab0ff", z=6)
    save(fig, "s12")


# 13: futures fan out from today
def s13():
    fig, ax = canvas(); stars(ax, 200)
    x0, y0 = .9, .3
    xs = np.linspace(.05, x0, 60); ax.plot(xs, y0 * (xs / x0) ** .67, color="#c9d2e3", lw=3, zorder=3)
    futures = [("#ff6b6b", lambda u: y0 + .5 * u - .42 * u ** 2), (LAMBDA, lambda u: y0 + .06 * (np.exp(1.55 * u) - 1)),
               (BLUE, lambda u: y0 + .2 * u), ("#ff9f43", lambda u: y0 + .03 / (2.05 - u) - .03 / 2.05)]
    for c, f in futures:
        u = np.linspace(0, 2.05, 400); y = f(u); ok = (y > .02) & (y < .98)
        ax.plot((x0 + u)[ok], y[ok], color=c, lw=3, zorder=3); ax.plot((x0 + u)[ok], y[ok], color=c, lw=12, alpha=.12, zorder=2)
    glow(ax, x0, y0, .016, "#ffffff", z=5)
    save(fig, "s13")


for f in [s00, s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13]:
    f()
print("ok")
