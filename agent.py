#!/usr/bin/env python3
"""Grandma's Revenge — an ugly-sweater knitting agent on a Fly.io Sprite.

Every visit it knits a procedurally generated, aggressively ugly Christmas
sweater (SVG, blinking lights, clashing patterns, a verdict). Before knitting
it asks Context7 — through a Sprites connector, key never on the Sprite — for
current docs on the animation library it uses for the blinking lights.
Zero dependencies, Python 3 stdlib only.
"""
import argparse, html, json, os, random, subprocess, urllib.parse, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

PALETTES = [["#ff00aa","#00ffcc","#ffee00","#7b00ff"],["#ff6600","#00ccff","#ccff00","#ff0066"],
 ["#00ff00","#ff0000","#0000ff","#ffff00"],["#ff99cc","#99ff99","#9999ff","#ffcc99"]]
MOTIFS = ["🦌","🎄","⛄","🎅","🔔","⭐","🍬","🧦","🦙","🍕"]
VERDICTS = ["Grandma is proud. HR has been notified.","This sweater has its own weather system.",
 "Fashion called. It hung up.","Certified retina hazard, festive division.",
 "Your enemies will see you coming. From space.","It jingles when you blink. Somehow."]

def connector_docs():
    """One live Context7 call via the Sprites connector gateway."""
    base = os.environ.get("CONTEXT7_GATEWAY")
    if not base:
        try:
            out = subprocess.run(["sprite-env","connectors","find","context7"],
                                 capture_output=True, text=True, timeout=20).stdout
            for tok in out.replace('"',' ').split():
                if "gateway/context7" in tok: base = tok.rstrip("/,"); break
        except Exception: pass
    q = urllib.parse.urlencode({"query":"animate.css"})
    urls = ([f"{base}/api/v2/libs/search?{q}"] if base else []) + \
           [f"https://context7.com/api/v2/libs/search?{q}"]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"Accept":"application/json"})
            with urllib.request.urlopen(req, timeout=25) as r:
                data = json.load(r)
            libs = data.get("results") or data.get("libraries") or []
            if libs:
                lib = libs[0]
                src = "Sprites connector gateway (Context7), key stays off the Sprite" if base and url.startswith(base) else "direct context7.com"
                return src, f"{lib.get('title','animate.css')} ({lib.get('id','')}, trust score {lib.get('trustScore','?')})"
        except Exception:
            continue
    return "offline sample", "animate.css (/animate-css/animate.css)"

def sweater_svg(rng):
    pal = rng.choice(PALETTES); motif = rng.choice(MOTIFS)
    rows = ""
    for r in range(9):
        y = 120 + r*36; c = pal[r % len(pal)]
        pat = rng.choice(["zig","dots","diamonds","stripes"])
        if pat == "zig":
            pts = " ".join(f"{150+i*25},{y + (14 if i%2 else -6)}" for i in range(13))
            rows += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="7"/>'
        elif pat == "dots":
            rows += "".join(f'<circle cx="{165+i*30}" cy="{y}" r="8" fill="{c}"/>' for i in range(11))
        elif pat == "diamonds":
            rows += "".join(f'<rect x="{158+i*30}" y="{y-9}" width="16" height="16" fill="{c}" transform="rotate(45 {166+i*30} {y})"/>' for i in range(11))
        else:
            rows += f'<rect x="150" y="{y-8}" width="300" height="13" fill="{c}"/>'
    lights = "".join(
        f'<circle cx="{170+i*32}" cy="{105+(i%3)*8}" r="7" fill="{pal[i%len(pal)]}">'
        f'<animate attributeName="opacity" values="1;.15;1" dur="{0.7+i*0.13:.2f}s" repeatCount="indefinite"/></circle>'
        for i in range(9))
    return f'''<svg viewBox="0 0 600 560" width="min(92vw,520px)" role="img" aria-label="ugly sweater">
<path d="M210 60 L120 95 L60 230 L140 260 L150 500 L450 500 L460 260 L540 230 L480 95 L390 60
 Q300 115 210 60Z" fill="{pal[3]}" stroke="#111" stroke-width="5"/>
{rows}{lights}
<text x="300" y="300" font-size="110" text-anchor="middle">{motif}</text>
<text x="300" y="545" font-size="21" text-anchor="middle" fill="#e2e8f0" font-family="monospace">100% acrylic · 0% shame</text>
</svg>'''

def page(seed=None):
    rng = random.Random(seed)
    src, lib = connector_docs()
    verdict = rng.choice(VERDICTS); score = rng.randint(87,100)
    return f"""<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Grandma's Revenge — Ugly Sweater Agent</title><style>
body{{font-family:system-ui,sans-serif;background:#1a0533;color:#f5f3ff;margin:0;padding:22px;text-align:center}}
h1{{margin:0 0 2px;font-size:30px}}.sub{{color:#c4b5fd;margin-bottom:8px}}
.verdict{{font-size:20px;font-weight:700;margin:10px 0 2px}}
.score{{color:#fbbf24;font-weight:800}}
button{{background:#ff00aa;color:#fff;border:0;border-radius:99px;padding:12px 26px;font-size:17px;cursor:pointer}}
.foot{{color:#a78bfa;font-size:13px;margin-top:22px}}a{{color:#f9a8d4}}
</style></head><body>
<h1>🧶 Grandma's Revenge</h1>
<div class=sub>An ugly-sweater knitting agent living on a Fly.io Sprite · Hack-mas Ugliest Sweater entry</div>
{sweater_svg(rng)}
<div class=verdict>“{html.escape(verdict)}”</div>
<div>Ugliness score: <span class=score>{score}/100</span></div>
<p><button onclick="location.reload()">Knit me another one</button></p>
<p class=foot>Before knitting, the agent fetched current animation docs via a Context7 Sprites connector
({html.escape(src)}): {html.escape(lib)}. Zero cost, no card.
Code: <a href="https://github.com/muse-binzhao/ugly-sweater-agent">github.com/muse-binzhao/ugly-sweater-agent</a></p>
</body></html>"""

def serve(port):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body = page().encode()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(body)
        def log_message(self,*a): pass
    print(f"serving on :{port}"); HTTPServer(("0.0.0.0",port),H).serve_forever()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--serve",type=int)
    a = ap.parse_args()
    if a.serve: serve(a.serve)
    else: print(page(seed=42)[:400])
