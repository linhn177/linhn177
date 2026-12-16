"""Animated contribution heatmap + streak numbers."""
import datetime as dt
import math
from svgkit import svg, window_bar, section_header

W, H = 880, 270
CELL, GAP = 12, 3


def _pad_days(days):
    if days:
        return days
    today = dt.date.today()
    start = today - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    out, d = [], start
    while d <= today:
        out.append({"date": d.isoformat(), "count": 0, "weekday": (d.weekday() + 1) % 7})
        d += dt.timedelta(days=1)
    return out


def build(cfg, data, t):
    days = _pad_days(data["days"])
    first = dt.date.fromisoformat(days[0]["date"])
    first -= dt.timedelta(days=days[0]["weekday"])  # align to Sunday
    maxc = max(1, max(d["count"] for d in days))
    ncols = (dt.date.fromisoformat(days[-1]["date"]) - first).days // 7 + 1
    x0, y0, step = 44, 96, CELL + GAP
    css = (
        ".col{animation:wave 7s ease-in-out infinite both}"
        "@keyframes wave{0%{opacity:0}6%{opacity:1}55%{opacity:1}64%{opacity:.25}73%,92%{opacity:1}100%{opacity:0}}"
    )
    cols = {}
    for d in days:
        dd = dt.date.fromisoformat(d["date"])
        ci = (dd - first).days // 7
        lv = 0 if d["count"] == 0 else max(1, min(4, math.ceil(d["count"] / maxc * 4)))
        cols.setdefault(ci, []).append(
            f'<rect x="{x0+ci*step}" y="{y0+d["weekday"]*step}" width="{CELL}" height="{CELL}" rx="2" fill="{t["heat"][lv]}">'
            f'<title>{d["count"]} contributions on {d["date"]}</title></rect>'
        )
    body = [window_bar(W, f"~/{cfg['username']}/contributions", t), section_header(32, 66, "streak", "git log --since=1.year --oneline | wc -l", t)]
    month_seen = set()
    for ci in range(ncols):
        wk_start = first + dt.timedelta(days=ci * 7)
        key = (wk_start.year, wk_start.month)
        if key not in month_seen and wk_start.day <= 7 or (ci == 0 and key not in month_seen):
            month_seen.add(key)
            body.append(f'<text x="{x0+ci*step}" y="{y0-8}" font-size="10" fill="{t["muted"]}">{wk_start.strftime("%b")}</text>')
        body.append(f'<g class="col" style="animation-delay:{ci*0.07:.2f}s">{"".join(cols.get(ci, []))}</g>')
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body.append(f'<text x="32" y="{y0+r*step+10}" font-size="10" text-anchor="end" fill="{t["muted"]}">{name}</text>')
    # legend
    lx = x0 + ncols * step - 5 * (CELL + 4) - 70
    body.append(f'<text x="{lx}" y="{y0+7*step+14}" font-size="10" fill="{t["muted"]}">less</text>')
    for i in range(5):
        body.append(f'<rect x="{lx+30+i*(CELL+4)}" y="{y0+7*step+5}" width="{CELL}" height="{CELL}" rx="2" fill="{t["heat"][i]}"/>')
    body.append(f'<text x="{lx+30+5*(CELL+4)+4}" y="{y0+7*step+14}" font-size="10" fill="{t["muted"]}">more</text>')
    # numbers
    ny = y0 + 7 * step + 44
    for i, (val, label) in enumerate(((data["streak"], "current streak (days)"), (data["longest"], "longest streak (days)"), (data["total_contrib"], "contributions, last 12 months"))):
        x = 44 + i * 270
        body.append(f'<text x="{x}" y="{ny}" font-size="22" class="b" fill="{t["hi"]}">{val}</text>')
        body.append(f'<text x="{x}" y="{ny+18}" font-size="11" fill="{t["muted"]}">{label}</text>')
    return svg(W, H, "".join(body), t, css)
