"""Retro terminal 'git log --graph' About section with typewriter reveal."""
import hashlib
from svgkit import svg, window_bar, section_header, esc, CHAR_W

W = 880
FS, LH = 14, 30
CW = FS * CHAR_W


def build(cfg, t):
    lines = cfg["about"]
    n = len(lines)
    H = 112 + n * LH + 40
    x_graph, x_hash, x_msg = 40, 70, 70 + 8 * CW + 14
    css, body = "", [window_bar(W, f"~/{cfg['username']}  —  zsh", t), section_header(32, 66, "about", "git log --graph", t)]
    y0 = 106
    body.append(f'<line x1="{x_graph}" y1="{y0-4}" x2="{x_graph}" y2="{y0+(n-1)*LH}" stroke="{t["primary"]}" stroke-width="2"/>')
    durs = [max(0.5, len(m) * 0.035) for m in lines]
    T = 0.4 + sum(d + 0.35 for d in durs) + 5.0   # full cycle: type everything, hold ~5s, restart
    end_pct = (T - 0.8) / T * 100
    delay = 0.4
    for i, msg in enumerate(lines):
        y = y0 + i * LH
        h = hashlib.sha1(f"{cfg['username']}:{i}:{msg}".encode()).hexdigest()[:7]
        head = i == 0
        label = "" if not head else " (HEAD → main)"
        wmsg = len(msg) * CW
        dur = durs[i]
        s0, s1 = delay / T * 100, (delay + dur) / T * 100
        css += (
            f".l{i}{{animation:t{i} {T:.1f}s steps(1,end) infinite both}}"
            f"@keyframes t{i}{{0%{{opacity:0}}{s0:.2f}%{{opacity:1}}{end_pct:.2f}%{{opacity:1}}100%{{opacity:0}}}}"
            f".m{i}{{transform-box:fill-box;transform-origin:left center;animation:w{i} {T:.1f}s linear infinite both}}"
            f"@keyframes w{i}{{0%{{transform:scaleX(0)}}{s0:.2f}%{{transform:scaleX(0);animation-timing-function:steps({max(1,len(msg))})}}"
            f"{s1:.2f}%,{end_pct:.2f}%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
        )
        body.append(
            f'<g class="l{i}">'
            f'<circle cx="{x_graph}" cy="{y-5}" r="5" fill="{t["accent"] if not head else t["hi"]}"/>'
            f'<text x="{x_hash}" y="{y}" font-size="{FS}" fill="{t["accent"]}" textLength="{7*CW}">{h}</text>'
            f"</g>"
        )
        xm = x_msg
        if head:
            body.append(
                f'<text class="l{i}" x="{xm}" y="{y}" font-size="{FS}" fill="{t["hi"]}" textLength="{len(label)*CW}">{esc(label)}</text>'
            )
            xm += len(label) * CW + CW
        body.append(
            f'<clipPath id="c{i}"><rect class="m{i}" x="{xm}" y="{y-FS}" height="{FS+6}" width="{wmsg+4}"/></clipPath>'
            f'<text x="{xm}" y="{y}" font-size="{FS}" fill="{t["text"]}" textLength="{wmsg}" lengthAdjust="spacing" clip-path="url(#c{i})">{esc(msg)}</text>'
        )
        delay += dur + 0.35
    yp = y0 + n * LH + 12
    body.append(
        f'<text x="32" y="{yp}" font-size="{FS}" fill="{t["hi"]}">$</text>'
        f'<rect class="cur" x="{32+CW*2}" y="{yp-13}" width="9" height="16" fill="{t["hi"]}"/>'
    )
    css += ".cur{animation:blink 1.06s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    return svg(W, H, "".join(body), t, css)
