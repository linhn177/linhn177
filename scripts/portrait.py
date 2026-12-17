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
    """Pixels pop into place in random order, hold, then pop out in reverse."""
    g = len(levels)
    # Spread the reveal evenly across five seconds at 60 frames per second.
    frames = 300
    order = [i % frames for i in range(g * g)]
    random.Random(7).shuffle(order)
    ramp = t["ramp"]
    # Keep a one-unit gap regardless of the grid resolution.
    inset = 0.5
    pixel = cell - 2 * inset
    rects = []
    for j, row in enumerate(levels):
        for i, lv in enumerate(row):
            rects.append(
                f'<rect class="p d{order[j*g+i]}" x="{x0 + i*cell + inset:.3f}" y="{y0 + j*cell + inset:.3f}" width="{pixel:.3f}" height="{pixel:.3f}" rx="{pixel * 1.2 / 5.8:.2f}" fill="{ramp[lv]}"/>'
            )
    size = g * cell
    # A brief overshoot stays within the gap between adjacent pixels.
    css = (
        ".p{transform-box:fill-box;transform-origin:center;"
        f"animation:px {T}s ease-out infinite both}}"
        "@keyframes px{0%{transform:scale(0)}"
        "0.85%{transform:scale(1.16)}"
        "1.55%,75.15%{transform:scale(1);animation-timing-function:ease-in}"
        "75.85%{transform:scale(1.16);animation-timing-function:ease-in}"
        "76.7%,100%{transform:scale(0)}}"
    )
    css += "".join(f".d{k}{{animation-delay:{k/60:.4f}s}}" for k in range(frames))  # after .p, or the shorthand resets the delay
    # Blur the whole portrait once and composite the sharp pixels above it.
    css += (
        ".frameGlow{opacity:.6;animation:framePulse 5s ease-in-out infinite}"
        "@keyframes framePulse{0%,100%{opacity:.35}50%{opacity:1}}"
    )
    body = (
        '<defs><filter id="frameBlur" x="-15%" y="-15%" width="130%" height="130%">'
        '<feGaussianBlur stdDeviation="4"/></filter>'
        '<filter id="photoBloom" x="-10%" y="-10%" width="120%" height="120%">'
        '<feGaussianBlur stdDeviation="2.2"/>'
        '<feColorMatrix type="matrix" values="0 0 0 0 .22  0 0 0 0 .52  0 0 0 0 1  0 .45 .25 0 0"/>'
        '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
        f'<rect class="frameGlow" x="{x0-6}" y="{y0-6}" width="{size+12}" height="{size+12}" '
        f'rx="2.5" fill="none" stroke="{t["glow"]}" stroke-width="4" filter="url(#frameBlur)"/>'

        f'<rect x="{x0-6}" y="{y0-6}" width="{size+12}" height="{size+12}" rx="2.5" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>'
        f'<clipPath id="pc"><rect x="{x0}" y="{y0}" width="{size}" height="{size}"/></clipPath>'
        f'<g filter="url(#photoBloom)"><g clip-path="url(#pc)">{"".join(rects)}</g></g>'
    )
    return body, css
