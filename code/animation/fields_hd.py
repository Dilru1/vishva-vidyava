"""Precompute toy fields (one shared random seed so the story is continuous):
inflationary fluctuations -> CMB anisotropies -> cosmic web (Zel'dovich) -> first sources -> ionized bubbles.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
import matplotlib
import os

N = 1024
F = N / 512
SEED = 7
OUT = os.path.join(os.path.dirname(__file__), "frames_hd")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(SEED)
noise_k = np.fft.fft2(rng.normal(size=(N, N)))
kx = np.fft.fftfreq(N) * N
KX, KY = np.meshgrid(kx, kx, indexing="ij")
K = np.sqrt(KX**2 + KY**2)
K[0, 0] = 1.0


def filtered(power_index, kcut, kmin=0.0):
    amp = K ** (power_index / 2.0) * np.exp(-(K / kcut) ** 2)
    amp[0, 0] = 0.0
    if kmin:
        amp *= 1 - np.exp(-(K / kmin) ** 2)
    f = np.fft.ifft2(noise_k * amp).real
    return (f - f.mean()) / f.std()


def to_rgb(arr, cmap, vmin, vmax):
    x = np.clip((arr - vmin) / (vmax - vmin), 0, 1)
    return (matplotlib.colormaps[cmap](x)[..., :3] * 255).astype(np.uint8)


# --- inflation: small-scale quantum noise (white-ish) -----------------------
infl = filtered(-0.5, 200 * F)
np.save(f"{OUT}/inflation.npy", to_rgb(infl, "inferno", -2.5, 2.5))

# --- CMB map (Mollweide ellipse, RGBA) --------------------------------------
W, H = 2048, 1024
rngc = np.random.default_rng(SEED + 1)
nk = np.fft.fft2(rngc.normal(size=(H, W)))
fy = np.fft.fftfreq(H) * H
fx = np.fft.fftfreq(W) * W
FY, FX = np.meshgrid(fy, fx, indexing="ij")
KK = np.sqrt(FX**2 + FY**2)
KK[0, 0] = 1
amp = KK**-1.0 * np.exp(-(KK / 180) ** 2)
amp[0, 0] = 0
cmbf = np.fft.ifft2(nk * amp).real
cmbf = (cmbf - cmbf.mean()) / cmbf.std()
yy, xx = np.mgrid[0:H, 0:W]
ell = ((xx - W / 2 + 0.5) / (W / 2)) ** 2 + ((yy - H / 2 + 0.5) / (H / 2)) ** 2 <= 1
rgba = np.zeros((H, W, 4), np.uint8)
rgba[..., :3] = to_rgb(cmbf, "RdYlBu_r", -2.8, 2.8)
rgba[..., 3] = np.where(ell, 255, 0)
np.save(f"{OUT}/cmb.npy", rgba)

# --- cosmic web via 2D Zel'dovich approximation -----------------------------
phi_k = noise_k * K**-2.2 * np.exp(-(K / 45) ** 2)
phi_k[0, 0] = 0
psix = np.fft.ifft2(-1j * KX * phi_k).real
psiy = np.fft.ifft2(-1j * KY * phi_k).real
div = np.fft.ifft2(-(KX**2 + KY**2) * phi_k).real
s = 1.0 / div.std()  # shell crossing begins around D ~ 0.4-0.5
psix *= s * N / (2 * np.pi)
psiy *= s * N / (2 * np.pi)
qx, qy = np.meshgrid(np.arange(N) + 0.5, np.arange(N) + 0.5, indexing="ij")


def density(D):
    x = (qx + D * psix) % N
    y = (qy + D * psiy) % N
    h, _, _ = np.histogram2d(x.ravel(), y.ravel(), bins=N, range=[[0, N], [0, N]])
    return gaussian_filter(h, 1.0 * F, mode="wrap")  # mean = 1


D_final = 1.3
n_dark = 120
web_frames = []
for i, D in enumerate(np.linspace(0.02, D_final, n_dark) ** 1.0):
    rho = density(D)
    web_frames.append(to_rgb(np.log10(rho + 0.05), "magma", -0.9, 1.0))
np.save(f"{OUT}/web.npy", np.array(web_frames))

rho_f = density(D_final)
lr = np.log10(rho_f + 0.05)

# --- first sources: peaks of the smoothed density ---------------------------
sm = gaussian_filter(rho_f, 3 * F, mode="wrap")
pk = (sm == maximum_filter(sm, size=int(25 * F), mode="wrap")) & (sm > np.quantile(sm, 0.97))
ix, iy = np.nonzero(pk)
order = np.argsort(-sm[ix, iy])
ix, iy, w = ix[order], iy[order], sm[ix, iy][order]
ix, iy, w = ix[:70], iy[:70], w[:70]
np.save(f"{OUT}/sources.npy", np.stack([ix / N, iy / N, w / w.max()], axis=1))

# --- reionization: inside-out bubbles ----------------------------------------
src = np.zeros((N, N))
src[ix, iy] = w
I = (gaussian_filter(src, 10 * F, mode="wrap") / gaussian_filter(src, 10 * F, mode="wrap").max()
     + 0.35 * gaussian_filter(src, 26 * F, mode="wrap") / gaussian_filter(src, 26 * F, mode="wrap").max()
     + 0.06 * gaussian_filter(lr, 4 * F, mode="wrap"))


def xi_of_z(z, zre=7.7, dz=1.4):
    y = (1 + z) ** 1.5
    yre = (1 + zre) ** 1.5
    dy = 1.5 * (1 + zre) ** 0.5 * dz
    return 0.5 * (1 + np.tanh((yre - y) / dy))


zs = np.linspace(14, 5.6, 180)
eor = []
xHI = []
for z in zs:
    xi = xi_of_z(z)
    thr = np.quantile(I, 1 - xi) if xi > 1e-4 else np.inf
    ion = I >= thr
    dTb = 27 * (1 + (rho_f - 1) * 0.6).clip(0.1, 4) * np.sqrt((1 + z) / 10) * (~ion)
    eor.append(to_rgb(dTb, "viridis", 0, 60))
    xHI.append(1 - ion.mean())
np.save(f"{OUT}/eor.npy", np.array(eor))
np.save(f"{OUT}/eor_meta.npy", np.stack([zs, np.array(xHI)], axis=1))

# colorbar strip
cb = np.linspace(0, 1, 256)[::-1][:, None] * np.ones((1, 16))
np.save(f"{OUT}/cbar.npy", (matplotlib.colormaps["viridis"](cb)[..., :3] * 255).astype(np.uint8))
print("done", np.array(xHI)[[0, 60, 120, -1]])
np.save(f"{OUT}/rho.npy", rho_f.astype(np.float32))
