#!/usr/bin/env python3
"""Build preview.html: one self-contained page that shows the generated profile (dark/light toggle + replay).
Run `python scripts/build.py --demo` first, then `python scripts/preview.py` and open preview.html."""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
readme = (ROOT / "README.md").read_text(encoding="utf-8")


def data_uri(rel):
    return "data:image/svg+xml;base64," + base64.b64encode((ROOT / rel).read_bytes()).decode()


# turn each <picture> block into a themed <img data-d data-l>
def repl(m):
    block = m.group(0)
    d = re.search(r'srcset="(assets/dark/[^"]+)"', block).group(1)
    l = re.search(r'srcset="(assets/light/[^"]+)"', block).group(1)
    alt = re.search(r'alt="([^"]*)"', block).group(1)
    w = re.search(r'width="([^"]+)"', block).group(1)
    return f'<img class="art" alt="{alt}" style="width:{w}" data-d="{data_uri(d)}" data-l="{data_uri(l)}">'


body = re.sub(r"<picture>.*?</picture>", repl, readme, flags=re.S)
body = body.replace("<div align=\"center\">", '<div class="c">')
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Profile README preview</title>
<style>
:root{{--bg:#0d1117;--fg:#e6edf3;--bd:#30363d;--mut:#8b949e}}
:root[data-theme=light]{{--bg:#fff;--fg:#1f2328;--bd:#d0d7de;--mut:#656d76}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px -apple-system,Segoe UI,Helvetica,Arial,sans-serif}}
.bar{{position:sticky;top:0;z-index:5;display:flex;gap:10px;align-items:center;justify-content:center;padding:10px;background:var(--bg);border-bottom:1px solid var(--bd)}}
button{{background:transparent;color:var(--fg);border:1px solid var(--bd);border-radius:6px;padding:5px 12px;cursor:pointer;font:inherit}}
button.on{{border-color:#2A6BFF;box-shadow:0 0 0 1px #2A6BFF inset}}
.note{{color:var(--mut);font-size:12px}}
main{{max-width:880px;margin:24px auto 60px;padding:0 12px}}
main>*{{margin:0 0 16px}}
.c{{text-align:center}}.art{{display:inline-block;max-width:100%;height:auto;vertical-align:top}}
</style></head><body>
<div class="bar"><button data-t="dark" class="on">Dark</button><button data-t="light">Light</button><button id="re">Replay animations</button>
<span class="note">sample numbers · your real stats come from the Action</span></div>
<main>{body}</main>
<script>
const root=document.documentElement;
function apply(t){{root.dataset.theme=t;document.querySelectorAll('.art').forEach(i=>{{i.src=t==='dark'?i.dataset.d:i.dataset.l}});
document.querySelectorAll('button[data-t]').forEach(b=>b.classList.toggle('on',b.dataset.t===t));}}
document.querySelectorAll('button[data-t]').forEach(b=>b.onclick=()=>apply(b.dataset.t));
document.getElementById('re').onclick=()=>apply(root.dataset.theme||'dark');
apply(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');
</script></body></html>"""
(ROOT / "preview.html").write_text(html, encoding="utf-8")
print("wrote preview.html", round(len(html) / 1024), "KB")
