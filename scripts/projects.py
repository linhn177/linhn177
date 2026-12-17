"""Featured project cards (one SVG per card so each can be a real link)."""
from svgkit import svg, esc, wrap, trunc

W, H = 430, 156


def _frame(t, title, i, count):
    # Follow the two rounded corners and the straight top as one open path.
    edge = f"M2 14 A12 12 0 0 1 14 2 H{W-14} A12 12 0 0 1 {W-2} 14"
    # Align the leading ends of all dashes; shorter layers brighten the tip.
    streaks = []
    for k in range(32):
        length = 45 - k * 1.4
        color = t["accent"] if k < 14 else t["hi"] if k < 27 else "#F1FAFF"
        streaks.append(
            f'<path d="{edge}" pathLength="100" class="sweep" stroke="{color}" '
            f'stroke-opacity="{.012 + k * .004:.3f}" stroke-dasharray="{length:.2f} {100-length:.2f}" '
            f'style="--tip:{length:.2f}px"/>'
        )
    css = (
        f".sweep{{animation:sweep 5s linear {-5*i/count:g}s infinite}}"
        "@keyframes sweep{from{stroke-dashoffset:var(--tip)}to{stroke-dashoffset:calc(var(--tip) - 100px)}}"
        f".pulse{{opacity:.25;animation:pulse 5s ease-in-out {i*0.7:.1f}s infinite both}}"
        "@keyframes pulse{0%,55%,100%{opacity:.25}25%{opacity:1}}"
    )
    head = (
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13" fill="{t["panel"]}"/>'
        '<defs><filter id="bloom" x="-20%" y="-80%" width="140%" height="260%">'
        '<feGaussianBlur stdDeviation="3"/></filter></defs>'
        f'<g class="pulse" filter="url(#bloom)">'
        f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="12" fill="none" stroke="{t["glow"]}" stroke-width="4"/>'
        '<use href="#heading"/></g>'
        '<defs><filter id="softEdge" y="-100%" height="300%">'
        '<feGaussianBlur stdDeviation="2.6" result="glow"/>'
        '<feMerge><feMergeNode in="glow"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
        f'<g filter="url(#softEdge)" fill="none" stroke-width="2.5">{"".join(streaks)}</g>'
        '<g id="heading">'
        f'<g transform="translate(22,26)" fill="{t["accent"]}"><rect width="16" height="4"/><rect y="4" width="22" height="14"/></g>'
        f'<text x="52" y="42" font-size="15" class="b" fill="{t["hi"]}">{esc(trunc(title, 28))}</text>'
        "</g>"
    )
    return head, css


def card(repo, t, i, count=4):
    head, css = _frame(t, repo["name"], i, count)
    lines = wrap(repo.get("description") or "No description yet.", 50, 3)
    body = [head]
    for k, ln in enumerate(lines):
        body.append(f'<text x="24" y="{72+k*20}" font-size="13" fill="{t["text"]}">{esc(ln)}</text>')
    lang = (repo.get("primaryLanguage") or {}).get("name")
    x = 24
    if lang:
        body.append(f'<rect x="{x}" y="{H-33}" width="10" height="10" fill="{t["accent"]}"/>')
        body.append(f'<text x="{x+16}" y="{H-24}" font-size="12" fill="{t["muted"]}">{esc(lang)}</text>')
        x += 36 + len(lang) * 7.4
    body.append(f'<text x="{x}" y="{H-24}" font-size="12" fill="{t["muted"]}">★ {repo.get("stargazerCount", 0)}</text>')
    body.append(f'<text x="{x+58}" y="{H-24}" font-size="12" fill="{t["muted"]}">⑂ {repo.get("forkCount", 0)}</text>')
    return svg(W, H, "".join(body), t, css)


def placeholder(t, i, count=4):
    head, css = _frame(t, "next-project", i, count)
    css += ".ld{transform-box:fill-box;transform-origin:left center;animation:ld 4s steps(10) infinite}@keyframes ld{0%{transform:scaleX(0)}90%,100%{transform:scaleX(1)}}"
    body = [
        head,
        f'<text x="24" y="76" font-size="13" fill="{t["text"]}">$ git init</text>',
        f'<text x="24" y="98" font-size="13" fill="{t["muted"]}">building something new...</text>',
        f'<rect x="24" y="{H-34}" width="200" height="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-opacity=".6"/>',
        f'<rect class="ld" x="24" y="{H-34}" width="200" height="10" fill="{t["accent"]}"/>',
    ]
    return svg(W, H, "".join(body), t, css)
