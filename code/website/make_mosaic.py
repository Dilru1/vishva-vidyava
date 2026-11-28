"""Tile all clip posters (chapter order) into a banner (13x3) and a portrait page (5x8); export SVG, PDF, PNG."""
import os, io, base64
from PIL import Image
import cairosvg

BG = "#05060f"
TILE, GAP, PAD, R = 540, 18, 36, 22  # px in SVG user units
names = sorted(f[:-4] for f in os.listdir("posters") if f.endswith(".jpg"))


def data_uri(name, px=TILE):
    im = Image.open(f"posters/{name}.jpg").convert("RGB").resize((px, px), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


uris = {n: data_uri(n) for n in names}


def layout(cols, rows):
    W = 2 * PAD + cols * TILE + (cols - 1) * GAP
    H = 2 * PAD + rows * TILE + (rows - 1) * GAP
    cells = []
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        nlast = len(names) - (rows - 1) * cols
        off = (cols - nlast) * (TILE + GAP) / 2 if r == rows - 1 and nlast < cols else 0
        cells.append((n, PAD + off + c * (TILE + GAP), PAD + r * (TILE + GAP)))
    defs = [f'<clipPath id="r"><rect width="{TILE}" height="{TILE}" rx="{R}" ry="{R}"/></clipPath>']
    body = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    for n, x, y in cells:
        body.append(f'<g transform="translate({x:.1f},{y:.1f})"><title>{n}</title>'
                    f'<image width="{TILE}" height="{TILE}" href="{uris[n]}" clip-path="url(#r)" preserveAspectRatio="xMidYMid slice"/>'
                    f'<rect width="{TILE}" height="{TILE}" rx="{R}" ry="{R}" fill="none" stroke="#1d2336" stroke-width="2"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>'), W, H


os.makedirs("mosaic", exist_ok=True)
for tag, cols, rows in [("banner_13x3", 13, 3), ("portrait_5x8", 5, 8)]:
    svg, W, H = layout(cols, rows)
    base = f"mosaic/cosmology_animations_{tag}"
    open(base + ".svg", "w").write(svg)
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=base + ".pdf")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=base + ".png", output_width=min(W, 3600))
    print(tag, W, H, f"{os.path.getsize(base + '.svg') / 1e6:.1f} MB svg, {os.path.getsize(base + '.pdf') / 1e6:.1f} MB pdf")
