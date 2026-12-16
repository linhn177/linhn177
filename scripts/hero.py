"""Hero banner: pixel portrait + scattered-pixel name reveal + tagline."""
import random
from svgkit import svg, window_bar, esc, CHAR_W
from portrait import portrait_fragment

FONT5x7 = {
    "L": ["10000"] * 6 + ["11111"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "H": ["10001"] * 3 + ["11111"] + ["10001"] * 3,
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "U": ["10001"] * 6 + ["01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "T": ["11111"] + ["00100"] * 6,
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "V": ["10001"] * 5 + ["01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    " ": ["00000"] * 7,
}

W, H = 880, 280


def name_pixels(text, x0, y0, step, size, w, h):
    rnd = random.Random(21)
    out, col = [], 0
    for ch in text.upper():
        glyph = FONT5x7.get(ch, FONT5x7[" "])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    x, y = x0 + (col + c) * step, y0 + r * step
                    dx, dy = rnd.randint(-420, 380) - 0, rnd.randint(-120, 200)
                    out.append(
                        f'<rect class="n d{rnd.randrange(12)} k{rnd.randrange(3)}" x="{x}" y="{y}" width="{size}" height="{size}" '
                        f'style="--x:{dx}px;--y:{dy}px"/>'
                    )
        col += 6
    return "".join(out), col * step - (step - size)


def build(cfg, levels, t):
    p_body, p_css = portrait_fragment(levels, t, 34, 60, 3)  # 64*3 = 192px
    nx, ny, step, size = 270, 74, 7, 6
    name, name_w = name_pixels(cfg["display_name"], nx, ny, step, size, W, H)
    ty = ny + 7 * step + 38
    tag = cfg["tagline"]
    loc = cfg["location"]
    css = p_css + f"""
.n{{animation:asm 10s cubic-bezier(.2,.7,.2,1) infinite both}}
@keyframes asm{{0%{{transform:translate(var(--x),var(--y));opacity:0}}28%,86%{{transform:translate(0,0);opacity:1}}100%{{transform:translate(var(--x),var(--y));opacity:0}}}}
.k0{{fill:{t['text']}}}.k1{{fill:{t['hi']}}}.k2{{fill:{t['accent']}}}
.cur{{animation:blink 1.06s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.fade{{animation:fade 10s ease infinite both;animation-delay:1.4s}}
@keyframes fade{{0%{{opacity:0}}12%,86%{{opacity:1}}100%{{opacity:0}}}}
""" + "".join(f".n.d{k}{{animation-delay:{k*0.09:.2f}s}}" for k in range(12))
    body = (
        window_bar(W, f"{cfg['username']} / README.md", t)
        + p_body
        + name
        + f'<g class="fade">'
        f'<text x="{nx}" y="{ty}" font-size="15" fill="{t["text"]}" textLength="{len(tag)*15*CHAR_W}" lengthAdjust="spacing">{esc(tag)}</text>'
        f'<rect x="{nx}" y="{ty+14}" width="{len(tag)*15*CHAR_W}" height="2" fill="{t["accent"]}" opacity=".6"/>'
        f'<text x="{nx}" y="{ty+42}" font-size="14" fill="{t["muted"]}">'
        f'<tspan fill="{t["hi"]}">&gt;</tspan> {esc(loc)}</text>'
        f'<rect class="cur" x="{nx + (len(loc)+3)*14*CHAR_W}" y="{ty+30}" width="9" height="16" fill="{t["hi"]}"/>'
        f"</g>"
    )
    return svg(W, H, body, t, css)
