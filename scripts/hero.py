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

W, H = 880, 290


ROWS = 7


def glyph_cols(ch):
    """5x7 glyph made a little thicker: every lit cell also lights its right neighbour (6 columns wide)."""
    g = FONT5x7.get(ch, FONT5x7[" "])
    return [[(row[c] == "1") or (c > 0 and row[c - 1] == "1") for c in range(5)] + [row[4] == "1"] for row in g]


def name_cells(text):
    """Return (set of lit (col,row) cells, total columns). Letters are 6 cols wide + 2 gap."""
    lit, col = set(), 0
    for ch in text.upper():
        if ch == " ":
            col += 4
            continue
        for r, row in enumerate(glyph_cols(ch)):
            for c, on in enumerate(row):
                if on:
                    lit.add((col + c, r))
        col += 8
    return lit, max(1, col - 2)  # Exclude both spacing columns after the last letter.


def name_matrix(text, x0, y0, step, size, t, T, start=3.2, hold=0.5, fade=2.2):
    """Commit-calendar style matrix (7 rows) fades in; then column by column the name lights up and every
    other cell disappears. The outro fades each column slowly (`fade` seconds), sweeping left to right."""
    rnd = random.Random(33)
    lit, ncols = name_cells(text)
    cols, names, keyframes = [], [], []
    per = 0.075
    for c in range(ncols):
        keep, drop, over = [], [], []
        for r in range(ROWS):
            x, y = x0 + c * step, y0 + r * step
            lv = rnd.choices([0, 1, 2, 3], [55, 25, 14, 6])[0]
            cell = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="1.2" fill="{t["heat"][lv]}"/>'
            if (c, r) in lit:
                keep.append(cell)
                over.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="1.2"/>')
            else:
                drop.append(cell)
        d = c * 0.022                                   # this column's own loop start
        rel = (start + c * per) - d                     # name lights up (relative to d)
        cut = (start + c * per + hold * T) - d          # hard cut (relative to d)
        pr, pc, pe = rel / T * 100, cut / T * 100, (cut + fade) / T * 100
        keyframes.append(
            f"@keyframes of{c}{{0%,{pr:.2f}%{{opacity:1}}{(rel + 0.7) / T * 100:.2f}%,100%{{opacity:0}}}}"
            f"@keyframes cut{c}{{0%{{opacity:0}}5%,{pc:.2f}%{{opacity:1}}{pe:.2f}%,100%{{opacity:0}}}}"
        )
        cols.append(
            f'<g style="animation:cut{c} {T}s linear infinite both;animation-delay:{d:.3f}s">{"".join(keep)}'
            f'<g style="animation:of{c} {T}s ease-in infinite both;animation-delay:{d:.3f}s">{"".join(drop)}</g>'
            + "</g>"
        )
        if over:
            names.append(f'<g class="nm" style="animation-delay:{start + c*per:.2f}s">{"".join(over)}</g>')
    return "".join(cols), "".join(names), "".join(keyframes), ncols * step, ncols * per


def build(cfg, levels, t):
    T = 22  # seconds per loop: matrix appears, name + 2 lines are revealed together, hold, dissolve
    start = 3.2
    nx, ny, step, size = 270, 100, 6.8, 5.8   # ny: block of 3 lines is vertically centred next to the portrait
    portrait_size = 190.4
    half = portrait_size / 2
    p_body, p_css = portrait_fragment(levels, t, 130 - half, 158 - half, portrait_size / len(levels), T)
    hold, fade = 0.5, 2.2
    matrix, name, kf, name_w, sweep = name_matrix(cfg["display_name"], nx, ny, step, size, t, T, start, hold, fade)
    ty = int(ny + 7 * step + 38)
    tag, loc = cfg["tagline"], cfg["location"]
    tw = len(tag) * 15 * CHAR_W
    F = 90                                   # feather width of the soft edge (px)
    W_ = name_w
    speed = W_ / sweep                       # px/s: the soft front moves as fast as the name's sweep
    a = (W_ + F) / speed / T * 100           # reveal done
    b = hold * 100                           # hold until the name starts to fade away
    c = b + (W_ + 2 * F) / speed / T * 100   # erase done
    css = p_css + kf + f"""
.nm{{animation:nm {T}s ease-in-out infinite both}}
.nm rect{{fill:{t['text']}}}
@keyframes nm{{0%{{opacity:0}}3.5%{{opacity:1}}{b:.1f}%{{opacity:1}}{b + fade / T * 100:.1f}%,100%{{opacity:0}}}}
.cur{{animation:blink 1.06s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.ma,.mb{{animation-duration:{T}s;animation-timing-function:linear;animation-iteration-count:infinite;animation-fill-mode:both;animation-delay:{start}s}}
.ma{{animation-name:ma}}.mb{{animation-name:mb}}
@keyframes ma{{0%{{transform:translateX(0)}}{a:.2f}%,100%{{transform:translateX({W_+F:.0f}px)}}}}
@keyframes mb{{0%,{b}%{{transform:translateX(0)}}{c:.2f}%,100%{{transform:translateX({W_+2*F:.0f}px)}}}}
"""
    RA, RB = W_ + F, W_ + 2 * F
    my0, mh = ty - 22, 80
    defs = (
        f'<defs><filter id="halo" x="-10%" y="-40%" width="120%" height="180%">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="3.2" result="b"/>'
        f'<feColorMatrix in="b" type="matrix" values="0 0 0 0 {int(t["glow"][1:3],16)/255:.3f}  0 0 0 0 {int(t["glow"][3:5],16)/255:.3f}  0 0 0 0 {int(t["glow"][5:7],16)/255:.3f}  0 0 0 1.4 0" result="c"/>'
        f'<feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        # soft-edged reveal: white rect with a feathered right edge slides in; a black one with a feathered edge slides in to erase
        f'<linearGradient id="gA"><stop offset="0" stop-color="#fff"/><stop offset="{W_/RA:.4f}" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="gB"><stop offset="0" stop-color="#000"/><stop offset="{W_/RB:.4f}" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
        f'<mask id="lm" maskUnits="userSpaceOnUse" x="0" y="{my0}" width="{W}" height="{mh}">'
        f'<rect class="ma" x="{nx-RA}" y="{my0}" width="{RA}" height="{mh}" fill="url(#gA)"/>'
        f'<rect class="mb" x="{nx-RB-F}" y="{my0}" width="{RB}" height="{mh}" fill="url(#gB)"/></mask></defs>'
    )
    body = (
        defs
        + window_bar(W, f"{cfg['username']} / README.md", t)
        + p_body
        + matrix
        + f'<g filter="url(#halo)">{name}</g>'
        + f'<g mask="url(#lm)">'
        f'<text x="{nx}" y="{ty}" font-size="15" fill="{t["text"]}" textLength="{tw}" lengthAdjust="spacing">{esc(tag)}</text>'
        f'<text x="{nx}" y="{ty+25}" font-size="14" fill="{t["muted"]}"><tspan fill="{t["hi"]}">&gt;</tspan> {esc(loc)}</text>'
        f'<rect class="cur" x="{nx + (len(loc)+3)*14*CHAR_W}" y="{ty+13}" width="9" height="16" fill="{t["hi"]}"/></g>'
    )
    return svg(W, H, body, t, css)
