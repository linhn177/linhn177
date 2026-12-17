"""Terminal footer split into adjacent images for independent README links."""
from svgkit import svg, window_bar

W, H = 880, 176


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
        f'<text x="32" y="66" font-size="14" fill="{t["hi"]}">$</text>',
        f'<text x="52" y="66" font-size="14" fill="{t["text"]}">git push origin main</text>',
        f'<text x="32" y="95" font-size="12" fill="{t["muted"]}">Writing objects: 100% ({n}/{n}), done.</text>',
        f'<rect x="32" y="124" width="380" height="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-opacity=".6"/>',
        f'<rect class="bar" x="32" y="124" width="380" height="12" fill="{t["accent"]}"/>',
        f'<text class="done" x="424" y="135" font-size="12" fill="{t["hi"]}">connected.</text>',
    ]
    # Split between button rows so each link has its own image.
    slices = [("push-top", 0, 0, 528, 104), ("push-bottom", 0, 104, 528, 72)]
    for i, label in enumerate(("LinkedIn", "Devpost", "GitHub", "Email")):
        row, col = divmod(i, 2)
        left = 528 + col * 176
        top, height = (104, 72) if row else (0, 104)
        slices.append((f"compact-{label.lower()}", left, top, 176, height))
        x, y = left + 22, 57 + row * 54
        body.append(
            f'<g class="btn"><rect x="{x}" y="{y}" width="132" height="40" rx="20" fill="{t["primary"]}"/>'
            f'<text x="{x+66}" y="{y+25}" font-size="15" class="b" text-anchor="middle" fill="#FFFFFF">{label}  →</text></g>'
        )
    # Each viewport shows a contiguous slice of the same terminal window.
    full = svg(W, H, "".join(body), t, css)
    return {
        name: full.replace(
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}"',
            f'width="{width}" height="{height}" viewBox="{left} {top} {width} {height}"', 1
        )
        for name, left, top, width, height in slices
    }
