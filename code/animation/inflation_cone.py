"""Inflation as a cone (companion to the scale-of-the-universe cone).
One comoving patch, shown at successive moments of inflation (tile size grows exponentially).
Quantum jitter near the horizon scale (bright, 'fizzing') freezes once stretched outside it and
accumulates into a scale-invariant pattern; the last tile shows the same pattern as CMB temperature."""
import os
import numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from matplotlib import font_manager

for f in font_manager.findSystemFonts():
    if "Inter" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"
plt.rcParams["mathtext.fontset"] = "custom"
plt.rcParams["mathtext.rm"] = "Inter"
BG, EDGE = "#05060f", "#1d2336"
OUT = "output/inflation"
os.makedirs(OUT, exist_ok=True)

# ---- fields ----------------------------------------------------------------
n = 512
rng = np.random.default_rng(7)
k1 = np.fft.fftfreq(n) * n
K = np.hypot(*np.meshgrid(k1, k1)); K[0, 0] = 1
white = np.fft.fft2(rng.normal(size=(n, n)))
fresh = np.fft.fft2(rng.normal(size=(n, n)))
amp = K ** -1.0                      # 2D scale-invariant: P(k) ~ k^-2
amp[0, 0] = 0


def field(mask, src=white):
    f = np.fft.ifft2(src * amp * mask).real
    return f


full = field(K < 200)
sig = full.std()
kj = [1.6, 4, 10, 25, 62, 200]       # horizon wavenumber at each moment (comoving)
tiles = []
for j, kh in enumerate(kj):
    frozen = field(K < kh) / sig
    jitter = field((K >= kh) & (K < 2.6 * kh), fresh) / sig * 0.55
    img = frozen + jitter
    rgb = matplotlib.colormaps["magma"](np.clip(0.5 + img / 5.5, 0, 1))[..., :3]
    tiles.append(rgb)
cmb = matplotlib.colormaps["RdYlBu_r"](np.clip(0.5 + full / sig / 5.5, 0, 1))[..., :3]
tiles.append(cmb)
LAB = ["×1", "×10$^{5}$", "×10$^{10}$", "×10$^{16}$", "×10$^{21}$", "×10$^{26}$", "380 000 yr"]


def build(page, label, line, fill, suffix):
    mm = 1 / 25.4
    FW, gap, mx, lab = 165.0, 2.2, 1.6, 4.8
    hs = np.r_[8.0 * (40.0 / 8.0) ** (np.arange(6) / 5), 44.0]
    asp = (FW - 2 * mx - gap * (len(hs) - 1) - 3.0) / hs.sum()
    ws = asp * hs
    xs = mx + np.r_[0, np.cumsum(ws[:-1] + gap)]
    xs[-1] += 3.0                                  # small pause before the CMB tile
    FH = hs.max() + lab + 2.5
    cy = (lab + hs.max() / 2) / FH
    fig = plt.figure(figsize=(FW * mm, FH * mm), facecolor=page)
    # flaring envelope through the tile corners (inflation part), then straight to the CMB tile
    pts_t, pts_b = [], []
    for x, w, h in zip(xs, ws, hs):
        for xx in (x, x + w):
            pts_t.append((xx / FW, cy + (h / 2 + 0.7) / FH))
            pts_b.append((xx / FW, cy - (h / 2 + 0.7) / FH))
    fig.add_artist(Polygon(pts_t + pts_b[::-1], closed=True, transform=fig.transFigure, fc=fill, alpha=0.10,
                           ec=line, lw=0.5, zorder=0))
    for i, (x, w, h) in enumerate(zip(xs, ws, hs)):
        ax = fig.add_axes([x / FW, cy - h / 2 / FH, w / FW, h / FH])
        ax.set_facecolor(BG)
        im = tiles[i]
        c0 = int(n * (1 - w / h) / 2)               # crop to the tile aspect
        ax.imshow(im[:, c0:n - c0], extent=[0, 1, 0, 1], aspect="auto", interpolation="bilinear")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        clip = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.08", transform=ax.transAxes,
                              fc="none", ec=EDGE, lw=0.8, zorder=50, mutation_aspect=w / h)
        ax.add_patch(clip)
        for art in ax.get_children():
            if art is not clip and hasattr(art, "set_clip_path") and art.get_clip_path() is None:
                art.set_clip_path(clip)
        fig.text((x + w / 2) / FW, cy - (h / 2 + 1.0) / FH, LAB[i], color=label, ha="center", va="top",
                 fontsize=5.6 + 1.6 * i / (len(hs) - 1))
    for ext, kw in [("pdf", {}), ("svg", {}), ("png", {"dpi": 400})]:
        fig.savefig(f"{OUT}/inflation-cone{suffix}.{ext}", facecolor=page, **kw)
    plt.close(fig)
    print(suffix or "dark", FW, round(FH, 1), "mm; tiles", hs.round(1), "asp", round(asp, 2))


build("white", "#2b2f3a", "#3a78c2", "#3a78c2", "-white")
build(BG, "#c9d2e3", "#7fc8ff", "#7fc8ff", "")
