"""Pixel-bar GitHub stats + top languages."""
import math
from svgkit import svg, window_bar, section_header, esc, trunc

W, H = 880, 300


def _fill(v):
    return 0 if v <= 0 else min(10, 1 + int(math.log2(v + 1) * 1.2))


def build(cfg, data, t):
    css = (
        ".sq{animation:sq 8s ease-in-out infinite both}"
        "@keyframes sq{0%{opacity:0}8%,90%{opacity:1}100%{opacity:0}}"
        ".bar{transform-box:fill-box;transform-origin:left center;animation:grow 8s ease-in-out infinite both}"
        "@keyframes grow{0%{transform:scaleX(0)}25%,90%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
    )
    body = [window_bar(W, f"~/{cfg['username']}/stats", t), section_header(32, 66, "stats", "gh api graphql --user", t)]
    stats = [("commits", data["commits"]), ("PRs", data["prs"]), ("issues", data["issues"]), ("stars", data["stars"]), ("repos", data["repos"])]
    colw = 82
    for c, (label, val) in enumerate(stats):
        x = 40 + c * colw
        body.append(f'<text x="{x}" y="104" font-size="20" class="b" fill="{t["text"]}">{val}</text>')
        n = _fill(val)
        for k in range(10):
            y = 114 + (9 - k) * 15
            on = k < n
            col = t["heat"][min(4, 1 + k // 3)] if on else t["panel"]
            delay = c * 0.18 + k * 0.07
            cls = 'class="sq" ' if on else ""
            stroke = "" if on else f'stroke="{t["border"]}" stroke-opacity=".35" '
            body.append(
                f'<rect {cls}x="{x}" y="{y}" width="56" height="11" rx="1.5" fill="{col}" {stroke}'
                f'style="animation-delay:{delay:.2f}s"/>'
            )
        body.append(f'<text x="{x}" y="284" font-size="12" fill="{t["muted"]}">{esc(label)}</text>')
    # languages
    lx = 470
    body.append(f'<text x="{lx}" y="104" font-size="13" class="b" fill="{t["text"]}">languages</text>')
    langs = data["languages"]
    if not langs:
        body.append(f'<text x="{lx}" y="140" font-size="13" fill="{t["muted"]}">no code pushed yet —</text>')
        body.append(f'<text x="{lx}" y="162" font-size="13" fill="{t["muted"]}">your first repo shows up here.</text>')
    for i, (name, pct) in enumerate(langs):
        y = 126 + i * 30
        n_on = max(1, round(pct / 5))
        body.append(f'<text x="{lx}" y="{y}" font-size="12" fill="{t["text"]}">{esc(trunc(name, 12))}</text>')
        body.append(f'<text x="{lx+370}" y="{y}" font-size="12" text-anchor="end" fill="{t["muted"]}">{pct:.1f}%</text>')
        for k in range(20):
            on = k < n_on
            cls = f'class="sq" ' if on else ""
            body.append(
                f'<rect {cls}x="{lx+100+k*10}" y="{y-10}" width="8" height="11" fill="{t["accent"] if on else t["panel"]}" '
                f'style="animation-delay:{0.3+i*0.2+k*0.03:.2f}s"/>'
            )
    return svg(W, H, "".join(body), t, css)
