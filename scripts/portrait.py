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


def portrait_fragment(levels, t, x0, y0, cell, T=22):
    """Pixels switch on over 5s, hold, then switch off over the last 5s."""
    g = len(levels)
    rnd = random.Random(7)
    ramp = t["ramp"]
    # Match the name matrix: 5.8 units of color per 6.8-unit step.
    pixel = cell * 5.8 / 6.8
    inset = (cell - pixel) / 2
    rects = []
    for j, row in enumerate(levels):
        for i, lv in enumerate(row):
            rects.append(
                f'<rect class="p d{rnd.randrange(36)}" x="{x0 + i*cell + inset:.3f}" y="{y0 + j*cell + inset:.3f}" width="{pixel:.3f}" height="{pixel:.3f}" rx="{pixel * 1.2 / 5.8:.2f}" fill="{ramp[lv]}"/>'
            )
    size = g * cell
    css = (
        f".p{{animation:px {T}s steps(1, end) infinite both}}"
        "@keyframes px{0%{opacity:0}0.1%{opacity:1}76%,100%{opacity:0}}"
    )
    css += "".join(f".d{k}{{animation-delay:{k*0.14:.2f}s}}" for k in range(36))  # after .p, or the shorthand resets the delay
    body = (
        f'<rect x="{x0-6}" y="{y0-6}" width="{size+12}" height="{size+12}" rx="6" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
        f'<clipPath id="pc"><rect x="{x0}" y="{y0}" width="{size}" height="{size}"/></clipPath>'
        f'<g clip-path="url(#pc)">{"".join(rects)}</g>'
    )
    return body, css
