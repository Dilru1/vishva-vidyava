"""Inflation (the first instant only) as one continuous funnel (single image, no tiles).
x = time (e-folds), funnel height = physical size of one comoving region (exponential growth).
Each column is a 1D cut through the region: modes already stretched beyond the (constant physical)
horizon are frozen and stretch with the funnel; modes near the horizon are fresh quantum jitter that
changes from moment to moment. The funnel opens onto the CMB sky (same seeds, as temperature)."""
import os
import numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from matplotlib import font_manager
from scipy.ndimage import gaussian_filter1d

for f in font_manager.findSystemFonts():
    if "Inter" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"
plt.rcParams["mathtext.fontset"] = "custom"
plt.rcParams["mathtext.rm"] = "Inter"
OUT = "output/inflation"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

# ---- geometry (pixels) --------------------------------------------------------
PX = 4300                       # image width (inflation funnel part)
PY = 1320
x0, x1 = 110, 4190               # funnel from x0 to x1; CMB face at x1
h0, h1 = 70, 1180               # funnel height at start/end (factor ~17 = cartoon of e^60)
nx = x1 - x0
t = np.linspace(0, 1, nx)
h = h0 * (h1 / h0) ** t
kmax = 400
ks = np.arange(1, kmax + 1)
A = (rng.normal(size=kmax) + 1j * rng.normal(size=kmax)) * ks ** -0.5   # 1D scale-invariant
kh = 1.6 * h / h0                                   # comoving horizon wavenumber (physical horizon fixed)
# quantum jitter: new random phases, correlated over a short time
J = (rng.normal(size=(nx, kmax)) + 1j * rng.normal(size=(nx, kmax)))
J = gaussian_filter1d(J.real, 6, axis=0) + 1j * gaussian_filter1d(J.imag, 6, axis=0)
J *= ks ** -0.5 * 2.6
img = np.zeros((PY, PX, 3))
alpha = np.zeros((PY, PX))
cm = matplotlib.colormaps["magma"]
sig = np.sqrt(0.5 * np.sum(np.abs(A[:int(2.6 * kh[-1])]) ** 2))
for i in range(nx):
    hi = int(round(h[i]))
    yc = (np.arange(hi) + 0.5) / hi
    wf = 1 / (1 + np.exp((ks - kh[i]) / (0.18 * kh[i])))          # frozen (outside horizon), smooth
    wj = (1 - wf) * np.exp(-0.5 * ((ks / kh[i] - 1.6) / 0.6) ** 2)  # fresh jitter near the horizon
    use = (wf > 1e-3) | (wj > 1e-3)
    ph = np.exp(2j * np.pi * np.outer(yc, ks[use]))
    v = (ph @ (A[use] * wf[use])).real + 0.55 * (ph @ (J[i, use] * wj[use])).real
    v = v / sig
    col = cm(np.clip(0.5 + v / 5.0, 0, 1))[:, :3]
    shade = 0.62 + 0.38 * np.sin(np.pi * yc) ** 0.6            # tube shading
    y0 = PY // 2 - hi // 2
    img[y0:y0 + hi, x0 + i] = col * shade[:, None]
    alpha[y0:y0 + hi, x0 + i] = 1
final = (np.exp(2j * np.pi * np.outer((np.arange(int(h1)) + 0.5) / h1, ks)) @ (A * (ks < 2.6 * kh[-1]))).real / sig

# ---- CMB face: 2D field whose central vertical cut matches the funnel's last column -----
n = 600
yy = (np.arange(n) + 0.5) / n
k2x = np.fft.fftfreq(n) * n
KX, KY = np.meshgrid(k2x, k2x)
Kr = np.hypot(KX, KY); Kr[0, 0] = 1
f2 = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * Kr ** -1.0 * (Kr < 2.6 * kh[-1])).real
f2 = f2 / f2.std()
cut = np.interp(yy, (np.arange(int(h1)) + 0.5) / h1, final)
cut = cut / cut.std()
xx = np.abs(np.arange(n) - n / 2) / (n / 2)
cmb = matplotlib.colormaps["RdYlBu_r"](np.clip(0.5 + f2 / 5.0, 0, 1))[..., :3]


def build(page, label, axisc, suffix):
    mm = 1 / 25.4
    FW, FH = 165.0, 58.0
    fig = plt.figure(figsize=(FW * mm, FH * mm), facecolor=page)
    ax = fig.add_axes([0.0, 0.14, 1.0, 0.86])
    ax.set_xlim(0, PX); ax.set_ylim(PY, 0); ax.axis("off")
    ax.imshow(np.dstack([img, alpha]), extent=[0, PX, PY, 0], interpolation="bilinear", zorder=1)
    # funnel rims
    xs = x0 + np.arange(nx)
    for sgn in (-1, 1):
        ax.plot(xs, PY / 2 + sgn * h / 2, color=axisc, lw=0.6, alpha=0.8, zorder=2)
    # time axis (language-neutral labels)
    lax = fig.add_axes([0.0, 0.0, 1.0, 0.14]); lax.set_xlim(0, PX); lax.set_ylim(0, 1); lax.axis("off")
    lax.plot([x0, x1], [0.72, 0.72], color=axisc, lw=0.7)
    for j, lab in enumerate(["×1", "×10$^{5}$", "×10$^{10}$", "×10$^{16}$", "×10$^{21}$", "×10$^{26}$"]):
        xx_ = x0 + nx * j / 5
        lax.plot([xx_, xx_], [0.62, 0.82], color=axisc, lw=0.7)
        lax.text(xx_, 0.45, lab, color=label, ha="center", va="top", fontsize=7)
    for ext, kw in [("pdf", {}), ("svg", {}), ("png", {"dpi": 400})]:
        fig.savefig(f"{OUT}/inflation-funnel{suffix}.{ext}", facecolor=page, **kw)
    plt.close(fig)


build("white", "#2b2f3a", "#5b647a", "-white")
build("#05060f", "#c9d2e3", "#5b647a", "")
print("ok")
