"""Footer: fake `git push` + LinkedIn button (whole image is wrapped in a link in the README)."""
from svgkit import svg, window_bar, esc, CHAR_W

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
        f'<rect x="32" y="108" width="400" height="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-opacity=".6"/>',
        f'<rect class="bar" x="32" y="108" width="400" height="12" fill="{t["accent"]}"/>',
        f'<text class="done" x="444" y="119" font-size="12" fill="{t["hi"]}">connected.</text>',
        f'<g class="btn"><rect x="600" y="58" width="244" height="56" rx="28" fill="{t["primary"]}"/>'
        f'<text x="722" y="92" font-size="16" class="b" text-anchor="middle" fill="#E5FFF5">in/{esc(cfg["username"])}  →  LinkedIn</text></g>',
    ]
    return svg(W, H, "".join(body), t, css)
