"""Featured project cards (one SVG per card so each can be a real link)."""
import random
from svgkit import svg, esc, wrap, trunc

W, H = 430, 156


def _sweep(i, count, travel):
    # Each standalone SVG needs the same shuffled timeline. Leave 0.5s for load skew.
    rng = random.Random(177)
    slots = []
    for _ in range(8):
        order = rng.sample(range(count), count)
        if slots and order[0] == slots[-1]:
            order.reverse()
        slots.extend(order)
    if slots[-1] == slots[0]:
        slots[-2], slots[-1] = slots[-1], slots[-2]
    duration = len(slots) * 5.5
    frames = []
    for slot, card_id in enumerate(slots):
        if card_id != i:
            continue
        for offset, x, opacity in [(0, 0, 0), (.75, .05, 1), (4.25, .95, 1), (5, 1, 0)]:
            pct = (slot * 5.5 + offset) * 100 / duration
            frames.append(f"{pct:.5f}%{{transform:translateX({travel*x:g}px);opacity:{opacity}}}")
    return (f".sweep{{opacity:0;animation:sweep {duration:g}s linear infinite}}"
            + "@keyframes sweep{" + "".join(frames) + "}")


def _frame(t, title, i, count):
    trail = 200
    start = 80 - trail  # Keep the original leading edge travel from 80 to W.
    css = _sweep(i, count, W - 80) + (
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
        '<defs><linearGradient id="trail">'
        f'<stop stop-color="{t["glow"]}" stop-opacity="0"/>'
        f'<stop offset=".55" stop-color="{t["hi"]}" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#F1FAFF"/>'
        '</linearGradient><filter id="softEdge" x="0%" width="100%" y="-300%" height="700%">'
        '<feGaussianBlur stdDeviation="2.6"/></filter>'
        f'<clipPath id="topEdge"><rect x="14" width="{W-28}" height="16"/></clipPath></defs>'
        '<g clip-path="url(#topEdge)"><g class="sweep" fill="url(#trail)">'
        f'<rect x="{start}" y="1" width="{trail}" height="4" filter="url(#softEdge)"/>'
        f'<rect x="{start}" y="1.5" width="{trail}" height="2.5"/></g></g>'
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
