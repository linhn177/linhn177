"""Terminal footer split into adjacent images for independent README links."""
from svgkit import svg, window_bar

W, H = 880, 150


def build(cfg, data, t):
    n = max(1, data["total_contrib"])
    css = (
        ".bar{transform-box:fill-box;transform-origin:left center;animation:push 6s steps(24) infinite both}"
        "@keyframes push{0%{transform:scaleX(0)}70%,95%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
        ".done{animation:done 6s steps(1) infinite both}@keyframes done{0%,69%{opacity:0}70%,95%{opacity:1}100%{opacity:0}}"
        ".btn{animation:glow 2.4s ease-in-out infinite}@keyframes glow{50%{opacity:.7}}"
    )
    body = [
        window_bar(W, f"~/{cfg['username']}  —  git push", t),
        f'<text x="32" y="70" font-size="14" fill="{t["hi"]}">$</text>',
        f'<text x="52" y="70" font-size="14" fill="{t["text"]}">git push origin main</text>',
        f'<text x="32" y="96" font-size="12" fill="{t["muted"]}">Writing objects: 100% ({n}/{n}), done.</text>',
        f'<rect x="32" y="108" width="216" height="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-opacity=".6"/>',
        f'<rect class="bar" x="32" y="108" width="216" height="12" fill="{t["accent"]}"/>',
        f'<text class="done" x="258" y="119" font-size="12" fill="{t["hi"]}">connected.</text>',
    ]
    slices = [("terminal", 0, 352)]
    for i, label in enumerate(("LinkedIn", "Devpost", "GitHub", "Email")):
        left = 352 + i * 132
        slices.append((f"contact-{label.lower()}", left, 132))
        x = left + 7
        body.append(
            f'<g class="btn"><rect x="{x}" y="60" width="118" height="52" rx="26" fill="{t["primary"]}"/>'
            f'<text x="{x+59}" y="92" font-size="15" class="b" text-anchor="middle" fill="#FFFFFF">{label}  →</text></g>'
        )
    # Each viewport shows a contiguous slice of the same terminal window.
    full = svg(W, H, "".join(body), t, css)
    return {
        name: full.replace(
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}"',
            f'width="{width}" height="{H}" viewBox="{left} 0 {width} {H}"', 1
        )
        for name, left, width in slices
    }
