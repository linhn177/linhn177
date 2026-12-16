"""Tiny helpers shared by all SVG generators (no external deps)."""
from xml.sax.saxutils import escape

FONT = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
CHAR_W = 0.6  # monospace advance width in em, used with textLength so alignment never drifts


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def svg(w, h, body, t, css=""):
    """Wrap body in an <svg>. Static (final) state is the base style, so
    prefers-reduced-motion viewers and non-animating renderers see a finished image."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<style>
text{{font-family:{FONT}}}
.b{{font-weight:700}}
{css}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect width="{w}" height="{h}" rx="14" fill="{t['bg']}"/>
<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="13.25" stroke="{t['border']}" stroke-width="1.5" opacity=".55"/>
{body}
</svg>
"""


def window_bar(w, title, t):
    return (
        f'<rect x="1" y="1" width="{w-2}" height="30" rx="13" fill="{t["panel"]}"/>'
        f'<rect x="1" y="16" width="{w-2}" height="15" fill="{t["panel"]}"/>'
        f'<circle cx="20" cy="16" r="4.5" fill="{t["primary"]}"/>'
        f'<circle cx="36" cy="16" r="4.5" fill="{t["accent"]}"/>'
        f'<circle cx="52" cy="16" r="4.5" fill="{t["hi"]}"/>'
        f'<text x="72" y="20" font-size="12" fill="{t["muted"]}">{esc(title)}</text>'
    )


def section_header(x, y, label, cmd, t):
    lw = len(label) * 13 * CHAR_W
    return (
        f'<rect x="{x}" y="{y-10}" width="10" height="10" fill="{t["accent"]}"/>'
        f'<text x="{x+18}" y="{y}" font-size="13" class="b" fill="{t["text"]}">{esc(label)}</text>'
        f'<text x="{x+18+lw+12}" y="{y}" font-size="12" fill="{t["muted"]}">{esc(cmd)}</text>'
    )


def wrap(text, width, max_lines):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + (1 if cur else 0) <= width:
            cur = f"{cur} {wd}".strip()
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max(0, width - 1)].rstrip() + "…"
    return lines


def trunc(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"
