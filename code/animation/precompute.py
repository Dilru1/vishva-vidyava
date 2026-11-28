"""Numpy-rendered frame stacks for the data-driven book clips (saved to frames_b/)."""
import os
import numpy as np, os, sys
import matplotlib
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

OUT = "frames_b"
os.makedirs(OUT, exist_ok=True)
rho = np.load("frames_hd/rho.npy")
N = rho.shape[0]
cm = matplotlib.colormaps
rng = np.random.default_rng(11)
which = sys.argv[1:] or ["mosaic", "universe", "shell", "lens", "nbody", "bias", "wedge", "lightcone", "galaxies"]


def cmap(a, name, lo, hi):
    return (cm[name](np.clip((a - lo) / (hi - lo), 0, 1))[..., :3] * 255).astype(np.uint8)


def splat(xs, ys, n, w=None, sigma=1.2):
    """Point sprites into an n x n float image; xs, ys in pixel coords (x=col, y=row)."""
    img = np.zeros((n, n))
    ok = (xs >= 0) & (xs < n) & (ys >= 0) & (ys < n)
    np.add.at(img, (ys[ok].astype(int), xs[ok].astype(int)), 1.0 if w is None else w[ok])
    return gaussian_filter(img, sigma)


def save_u8(name, arr):
    np.save(f"{OUT}/{name}.npy", np.clip(arr, 0, 255).astype(np.uint8))


# ---- homogeneity: block-averaged mosaics -----------------------------------
if "mosaic" in which:
    lr = lambda m: cmap(np.log10(m + 0.05), "magma", -0.9, 1.0)
    out = [lr(rho)]
    for L in [8, 16, 32, 64, 128, 256]:
        b = rho.reshape(N // L, L, N // L, L).mean(axis=(1, 3))
        out.append(lr(np.kron(b, np.ones((L, L)))))
    save_u8("mosaic", np.array(out))

# ---- observable-universe disc texture (powers-of-ten) ---------------------
if "universe" in which:
    t = np.tile(rho, (4, 4))
    t = t.reshape(1024, 4, 1024, 4).mean(axis=(1, 3))
    rgb = cmap(np.log10(t + 0.05), "magma", -0.6, 0.6).astype(float)
    yy, xx = np.mgrid[0:1024, 0:1024]
    r = np.hypot(xx - 511.5, yy - 511.5) / 512
    rim = np.exp(-0.5 * ((r - 0.97) / 0.025) ** 2)
    rgb = rgb * (r < 0.95)[..., None] + rim[..., None] * np.array([255, 150, 60])
    a = np.where(r < 1.0, 255, 0)
    save_u8("universe", np.dstack([rgb, a]))

# ---- acoustic sound shell (Eisenstein-style), additive colours -------------
if "shell" in which:
    n = 540
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) / (n / 2) * 4.0  # scene units
    DM, BA, PH = np.array([155, 107, 255]), np.array([255, 159, 67]), np.array([255, 224, 102])
    g = lambda r0, s: np.exp(-0.5 * ((r - r0) / s) ** 2)
    frames = []
    T = np.linspace(0, 3.0, 180)
    rs = 1.9
    for t in T:
        dm = g(0, 0.18) * 1.0
        if t <= 1:
            R = rs * t
            ba = g(R, 0.12) * (0.9 / (1 + 2.5 * R)) + g(0, 0.18) * (1 - t) * 0.9
            ph = ba.copy()
        elif t <= 1.6:
            s = (t - 1) / 0.6
            ba = g(rs, 0.12) * (0.9 / (1 + 2.5 * rs))
            Rp = rs + 3.0 * s
            ph = g(Rp, 0.12 + 0.2 * s) * (0.9 / (1 + 2.5 * rs)) * (1 - s)
        else:
            s = min((t - 1.6) / 1.2, 1)
            ss = s * s * (3 - 2 * s)
            ring = g(rs, 0.12 + 0.05 * ss)
            ba = ring * (0.9 / (1 + 2.5 * rs)) * (1 - 0.3 * ss) + g(0, 0.18) * 0.7 * ss
            dm = g(0, 0.18) * (1 - 0.25 * ss) + ring * 0.35 * ss
            ph = 0 * r
        img = dm[..., None] * DM * 0.9 + ba[..., None] * BA * 1.6 + ph[..., None] * PH * 1.6
        img += np.array([5, 6, 15])
        frames.append(img)
    save_u8("shell", np.array(frames))

# ---- strong + weak lensing by a moving SIS cluster -------------------------
if "lens" in which:
    n, ns = 720, 2048
    src = np.zeros((ns, ns, 3))
    yy, xx = np.mgrid[0:ns, 0:ns] / ns
    for _ in range(260):
        cx, cy = rng.uniform(0, 1, 2)
        a, b = rng.uniform(0.004, 0.012), 0
        b = a * rng.uniform(0.4, 0.9)
        th = rng.uniform(0, np.pi)
        col = np.array([170, 200, 255]) * rng.uniform(0.6, 1.0) if rng.random() < 0.7 else np.array([255, 210, 170]) * rng.uniform(0.6, 1)
        dx, dy = xx - cx, yy - cy
        sl = slice(None)
        u = dx * np.cos(th) + dy * np.sin(th)
        v = -dx * np.sin(th) + dy * np.cos(th)
        m = np.exp(-0.5 * ((u / a) ** 2 + (v / b) ** 2))
        src += m[..., None] * col
    src = np.clip(src, 0, 255)
    gy, gx = np.mgrid[0:n, 0:n] / n
    frames = []
    thE = 0.11
    for k in range(180):
        lx, ly = -0.15 + 1.3 * k / 179, 0.5 + 0.06 * np.sin(k / 30)
        dx, dy = gx - lx, gy - ly
        rr = np.hypot(dx, dy) + 1e-6
        rc = np.sqrt(rr ** 2 + 0.012 ** 2)
        bx, by = gx - thE * dx / rc, gy - thE * dy / rc
        img = np.dstack([map_coordinates(src[..., c], [by * ns, bx * ns], order=1, mode="wrap") for c in range(3)])
        cl = (np.exp(-0.5 * (rr / 0.03) ** 2) + 0.35 * np.exp(-0.5 * (rr / 0.07) ** 2))[..., None] * np.array([255, 215, 140])
        img = img + cl + np.array([5, 6, 15])
        frames.append(np.clip(img, 0, 255).astype(np.uint8))
    save_u8("lens", np.array(frames))

# ---- 2D N-body: hierarchical clustering ------------------------------------
if "nbody" in which:
    Np = 1600
    side = 40
    q = (np.stack(np.meshgrid(np.arange(side), np.arange(side)), -1).reshape(-1, 2) + 0.5) / side
    x = (q + rng.normal(0, 0.004, q.shape)) % 1.0
    v = np.zeros_like(x)
    G, eps, dt = 1.0 / Np, 0.006, 0.0025
    frames = []
    n = 720
    for step in range(900):
        d = x[None, :, :] - x[:, None, :]
        d -= np.round(d)
        r2 = (d ** 2).sum(-1) + eps ** 2
        acc = 8 * G * (d / r2[..., None]).sum(1)
        v = v * 0.998 + acc * dt
        x = (x + v * dt) % 1.0
        if step % 5 == 0:
            im = splat(x[:, 0] * n, x[:, 1] * n, n, sigma=1.3)
            im = np.log10(1 + im * 40) / np.log10(1 + 40 * 6)
            frames.append(cmap(im, "magma", 0.0, 1.0))
    save_u8("nbody", np.array(frames))

# ---- bias: galaxies above a falling threshold ------------------------------
if "bias" in which:
    n = 720
    k = np.fft.fftfreq(n) * n
    K = np.hypot(*np.meshgrid(k, k))
    K[0, 0] = 1
    f = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * K ** -1.2 * np.exp(-(K / 25) ** 2)).real
    f /= f.std()
    base = cmap(f, "magma", -3.0, 3.5).astype(float) * 0.55
    px, py = rng.uniform(0, n, 9000), rng.uniform(0, n, 9000)
    fv = f[py.astype(int), px.astype(int)]
    frames = []
    for nu in np.linspace(2.6, 0.0, 140):
        sel = fv > nu
        g = splat(px[sel], py[sel], n, sigma=1.4)
        g = np.clip(g / 0.08, 0, 1)[..., None]
        frames.append(base * (1 - g) + g * np.array([235, 245, 255]))
    save_u8("bias", np.array(frames))

# ---- survey wedge filling with galaxies -----------------------------------
if "wedge" in which:
    n = 720
    ox, oy = n / 2, n - 25
    Rmax, half = n - 50, np.radians(32)
    M = 160000
    rr = Rmax * np.sqrt(rng.uniform(0, 1, M))
    th = rng.uniform(-half, half, M)
    gx, gy = ox + rr * np.sin(th), oy - rr * np.cos(th)
    dens = rho[(gy / n * N * 0.999).astype(int), (gx / n * N * 0.999).astype(int)]
    p = (dens / dens.max()) ** 1.3 * 6 / (1 + (rr / (0.55 * Rmax)) ** 2)
    keep = rng.uniform(0, 1, M) < p
    gx, gy, rr = gx[keep], gy[keep], rr[keep]
    print("wedge galaxies", keep.sum())
    frames = []
    for R in np.linspace(0, Rmax, 150):
        sel = rr < R
        g = np.clip(splat(gx[sel], gy[sel], n, sigma=0.9) / 0.12, 0, 1)[..., None]
        frames.append(np.array([5, 6, 15]) * (1 - g) + g * np.array([220, 235, 255]))
    save_u8("wedge", np.array(frames))
    np.save(f"{OUT}/wedge_meta.npy", np.array([ox / n, oy / n, Rmax / n, half]))

# ---- 21-cm lightcone strip -------------------------------------------------
if "lightcone" in which:
    eor = np.load("frames_hd/eor.npy", mmap_mode="r")
    nf = eor.shape[0]
    cols = (np.arange(nf) * (N - 1) / (nf - 1)).astype(int)
    strip = np.stack([eor[i][:, cols[i]] for i in range(nf)], axis=1)  # N x nf x 3
    save_u8("lightcone", strip)

# ---- galaxies tracing today's web (overlay, RGBA) --------------------------
if "galaxies" in which:
    M = 400000
    gx, gy = rng.uniform(0, N, M), rng.uniform(0, N, M)
    d = rho[gy.astype(int), gx.astype(int)]
    keep = rng.uniform(0, 1, M) < (d / np.quantile(d, 0.999)) ** 1.6 * 2.5
    print("galaxies", keep.sum())
    w = rng.lognormal(0, 0.6, keep.sum())
    g = splat(gx[keep], gy[keep], N, w=w, sigma=1.1)
    g = np.clip(g / 0.15, 0, 1)
    rgba = np.dstack([np.full((N, N), 230), np.full((N, N), 240), np.full((N, N), 255), g * 255])
    save_u8("galaxies", rgba)
print("ok", which)
