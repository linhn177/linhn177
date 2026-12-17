"""Terminal footer split into adjacent images for independent README links."""
from pathlib import Path
import xml.etree.ElementTree as ET
from svgkit import svg, window_bar, CHAR_W

W, H = 880, 176


def button_icon(label, x, y):
    if label == "Email":
        path = "M1 4h22v16H1z M3 6l9 7 9-7H3z M3 8.5V18h18V8.5l-9 7z"
    else:
        # Use the local Simple Icons paths so GitHub needs no external resources.
        source = Path(__file__).resolve().parents[1] / "assets" / "icons" / f"{label.lower()}.svg"
        path = ET.parse(source).find("{http://www.w3.org/2000/svg}path").attrib["d"]
    return f'<path transform="translate({x} {y}) scale(0.666667)" fill="white" fill-rule="evenodd" d="{path}"/>'


def build(cfg, data, t):
    n = max(1, data["total_contrib"])
    css = (
        ".bar{transform-box:fill-box;transform-origin:left center;animation:push 6s steps(24) infinite both}"
        "@keyframes push{0%{transform:scaleX(0)}70%,95%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
        ".done{animation:done 6s steps(1) infinite both}@keyframes done{0%,69%{opacity:0}70%,95%{opacity:1}100%{opacity:0}}"
        ".btn{animation:glow 2.4s ease-in-out infinite}@keyframes glow{50%{opacity:.7}}"
    )
    body = [
        '<defs><filter id="labelGlow" x="-25%" y="-75%" width="150%" height="250%">'
        '<feGaussianBlur stdDeviation="1.8"/>'
        '<feComponentTransfer><feFuncA type="linear" slope="0.55"/></feComponentTransfer>'
        '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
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
        slices.append((f"glow-{label.lower()}", left, top, 176, height))
        x, y = left + 22, 57 + row * 54
        label_width = len(label) * 15 * CHAR_W
        icon_x = x + (132 - 16 - 6 - label_width) / 2
        body.append(
            f'<g class="btn"><rect x="{x}" y="{y}" width="132" height="40" rx="5" fill="{t["primary"]}"/>'
            + button_icon(label, icon_x, y + 12)
            + f'<text x="{icon_x+22}" y="{y+25}" font-size="15" class="b" fill="#FFFFFF" filter="url(#labelGlow)" textLength="{label_width}">{label}</text></g>'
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
