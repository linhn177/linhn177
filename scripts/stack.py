"""Technology stack tiles. Icons come from Simple Icons, downloaded at build time and inlined."""
import re
from svgkit import svg, window_bar, section_header, esc, CHAR_W

W = 880
ICON_URL = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg"
_cache = {}


def icon_path(slug, root):
    if slug in _cache:
        return _cache[slug]
    f = root / "assets" / "icons" / f"{slug}.svg"
    txt = f.read_text() if f.exists() else None
    if txt is None:
        try:
            import requests
            r = requests.get(ICON_URL.format(slug=slug), timeout=15)
            r.raise_for_status()
            txt = r.text
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(txt)
        except Exception as e:  # network problem or unknown slug
            print(f"  ! icon '{slug}' unavailable ({e}); using fallback tile")
    m = re.search(r'<path[^>]*\sd="([^"]+)"', txt or "")
    _cache[slug] = m.group(1) if m else None
    return _cache[slug]


def build(cfg, t, root):
    items = cfg["stack"]
    cols = min(8, max(1, len(items)))
    tw, gap = 90, 14
    rows = (len(items) + cols - 1) // cols
    H = 96 + rows * (tw + 24 + gap) + 8
    grid_w = cols * tw + (cols - 1) * gap
    x0 = (W - grid_w) / 2
    css = (
        ".tile{animation:rise 7s ease-in-out infinite both}"
        "@keyframes rise{0%{opacity:0;transform:translateY(14px)}10%,88%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(-6px)}}"
        ".halo{opacity:.2;animation:pulse 7s ease-in-out infinite both}"
        "@keyframes pulse{0%,18%,45%,100%{opacity:.15}30%{opacity:1}}"
        + "".join(f".s{k}{{animation-delay:{k*0.12:.2f}s}}" for k in range(32))
    )
    body = [window_bar(W, f"~/{cfg['username']}/stack", t), section_header(32, 66, "stack", f"ls ~/stack | wc -l   # {len(items)}", t)]
    body.append(
        '<defs><filter id="bloom" x="-30%" y="-30%" width="160%" height="160%">'
        '<feGaussianBlur stdDeviation="3.5"/></filter></defs>'
    )
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x, y = x0 + c * (tw + gap), 88 + r * (tw + 24 + gap)
        d = icon_path(it["slug"], root)
        if d:
            glyph = f'<g transform="translate({x+tw/2-20},{y+14}) scale(1.67)"><path d="{d}" fill="{t["hi"]}"/></g>'
        else:
            glyph = f'<text x="{x+tw/2}" y="{y+52}" text-anchor="middle" font-size="26" class="b" fill="{t["hi"]}">{esc(it["name"][:2])}</text>'
        body.append(
            f'<g class="tile s{i%32}">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{tw+22}" rx="8" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<g class="halo" style="animation-delay:{i*0.42:.2f}s">'
            f'<g filter="url(#bloom)">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{tw+22}" rx="8" fill="none" stroke="{t["glow"]}" stroke-width="4"/>'
            f'{glyph}</g>'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{tw+22}" rx="8" fill="none" stroke="{t["hi"]}"/>'
            f'</g>{glyph}'
            f'<text x="{x+tw/2}" y="{y+tw+10}" text-anchor="middle" font-size="12" fill="{t["text"]}">{esc(it["name"][:11])}</text>'
            f"</g>"
        )
    return svg(W, H, "".join(body), t, css)
