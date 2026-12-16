"""Photo -> animated pixel-art portrait (one SVG fragment per theme)."""
import random
from PIL import Image, ImageEnhance, ImageOps


def build_levels(cfg, root):
    p = cfg["photo"]
    im = Image.open(root / p["path"]).convert("RGB")
    x, y, s = p["crop"]
    im = im.crop((x, y, x + s, y + s))
    g = p["grid"]
    im = im.resize((g, g), Image.LANCZOS).convert("L")
    im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageEnhance.Contrast(im).enhance(1.1)
    px = im.load()
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]  # ordered dithering
    levels = []
    for j in range(g):
        row = []
        for i in range(g):
            v = px[i, j] / 255 * 4 + (bayer[j % 4][i % 4] / 16 - 0.5) * 0.55
            row.append(max(0, min(4, round(v))))
        levels.append(row)
    return levels


def portrait_fragment(levels, t, x0, y0, cell):
    """Return (svg_body, css). Pixels fade in with staggered delays; a scan line sweeps down."""
    g = len(levels)
    rnd = random.Random(7)
    ramp = t["ramp"]
    rects = []
    for j, row in enumerate(levels):
        for i, lv in enumerate(row):
            d = rnd.randrange(16)
            rects.append(
                f'<rect class="p d{d}" x="{x0 + i*cell}" y="{y0 + j*cell}" width="{cell}" height="{cell}" fill="{ramp[lv]}"/>'
            )
    size = g * cell
    css = "".join(f".d{k}{{animation-delay:{k*0.14:.2f}s}}" for k in range(16))
    css += (
        ".p{animation:px 12s ease-in-out infinite both}"
        "@keyframes px{0%{opacity:0}6%{opacity:1}93%{opacity:1}100%{opacity:0}}"
        ".scan{animation:scan 4s linear infinite}"
        f"@keyframes scan{{0%{{transform:translateY(0);opacity:0}}10%{{opacity:.9}}90%{{opacity:.9}}100%{{transform:translateY({size-3}px);opacity:0}}}}"
    )
    body = (
        f'<rect x="{x0-6}" y="{y0-6}" width="{size+12}" height="{size+12}" rx="6" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
        f'<clipPath id="pc"><rect x="{x0}" y="{y0}" width="{size}" height="{size}"/></clipPath>'
        f'<g clip-path="url(#pc)">{"".join(rects)}'
        f'<rect class="scan" x="{x0}" y="{y0}" width="{size}" height="3" fill="{t["hi"]}"/></g>'
    )
    return body, css
