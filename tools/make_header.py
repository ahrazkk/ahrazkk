"""Generate the AK-OS 'ground station' GitHub profile header in light and dark variants.

Usage: python tools/make_header.py assets
"""
import sys
from pathlib import Path

W, H = 1200, 452
INSET = 16

THEMES = {
    "light": dict(
        bg="#E8E8E3", panel="#F3F3EF", ink="#0F1012", mut="#55564F", faint="#8A8B84",
        line="#B9BAB2", soft="#D3D3CC", grid_op=".06", sig="#D7362A",
        metal=[("0", "#2E2F33"), (".48", "#0F1012"), (".5", "#3A3B40"), ("1", "#0F1012")],
        sheen="#FFFFFF", sheen_op=".55",
    ),
    "dark": dict(
        bg="#060709", panel="#0C0E11", ink="#E9E7E1", mut="#9D9C96", faint="#66665F",
        line="#2C3035", soft="#1A1D21", grid_op=".045", sig="#FF5146",
        metal=[("0", "#F6F5F1"), (".46", "#C9C8C2"), (".54", "#8F8E89"), ("1", "#E9E7E1")],
        sheen="#FFFFFF", sheen_op=".7",
    ),
}

NAME = "AHRAZ KIBRIA"

CELLS = [
    ("MINISERVE · LLM INFERENCE", "566 tok/s", "20× a Hugging Face baseline", "on a 6 GB laptop GPU", False),
    ("AEGIS · CLINICAL MLOPS", "0.90 F1", "PubMedBERT drug-interaction", "model, scale-to-zero on GKE", False),
    ("TRIAGEBENCH · AI AGENTS", "CI triage", "agent for failing Actions jobs", "scored by its own eval harness", False),
    ("4SIGHT V2 · ASSISTIVE TECH", "In build", "smart glasses for blind and", "low-vision users", True),
]


def ticks(t):
    """Ruler ticks along the inside of the top and bottom frame edges."""
    out = []
    for x in range(INSET + 24, W - INSET, 24):
        long = (x - INSET) % 96 == 0
        h = 8 if long else 4
        out.append(f'<line x1="{x}" y1="{INSET}" x2="{x}" y2="{INSET + h}"/>')
        out.append(f'<line x1="{x}" y1="{H - INSET}" x2="{x}" y2="{H - INSET - h}"/>')
    return f'<g stroke="{t["line"]}" stroke-width="1">' + "".join(out) + "</g>"


def crosshairs(t):
    pts = [(INSET, INSET), (W - INSET, INSET), (INSET, H - INSET), (W - INSET, H - INSET)]
    out = []
    for x, y in pts:
        out.append(f'<line x1="{x - 7}" y1="{y}" x2="{x + 7}" y2="{y}"/><line x1="{x}" y1="{y - 7}" x2="{x}" y2="{y + 7}"/>')
    return f'<g stroke="{t["ink"]}" stroke-width="1.2">' + "".join(out) + "</g>"


def cells(t):
    top, bottom = 268, 400
    left, right = INSET, W - INSET
    width = (right - left) / len(CELLS)
    out = [f'<line x1="{left}" y1="{top}" x2="{right}" y2="{top}" stroke="{t["line"]}"/>']
    for i, (label, value, sub1, sub2, live) in enumerate(CELLS):
        x = left + i * width
        if i:
            out.append(f'<line x1="{x:.0f}" y1="{top}" x2="{x:.0f}" y2="{bottom}" stroke="{t["line"]}"/>')
        cx = x + 26
        out.append(f'<text x="{cx:.0f}" y="{top + 30}" class="mono lbl" fill="{t["faint"]}">{label}</text>')
        vx = cx
        if live:
            out.append(
                f'<circle cx="{cx + 6:.0f}" cy="{top + 60}" r="6" fill="{t["sig"]}" class="pulse"/>'
                f'<circle cx="{cx + 6:.0f}" cy="{top + 60}" r="5" fill="{t["sig"]}"/>'
            )
            vx = cx + 22
        out.append(f'<text x="{vx:.0f}" y="{top + 70}" class="disp val" fill="{t["ink"]}">{value}</text>')
        out.append(f'<text x="{cx:.0f}" y="{top + 94}" class="mono sub" fill="{t["mut"]}">{sub1}</text>')
        out.append(f'<text x="{cx:.0f}" y="{top + 111}" class="mono sub" fill="{t["mut"]}">{sub2}</text>')
    return "".join(out)


def svg(t):
    metal_stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["metal"])
    name_attrs = 'x="54" y="176" textLength="840" lengthAdjust="spacing" class="disp name"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
<title id="title">Ahraz Kibria, software and AI engineer in Toronto</title>
<desc id="desc">MiniServe: 566 tokens per second, 20 times a Hugging Face baseline. Aegis: 0.90 F1. TriageBench: an agent that triages failing CI jobs. 4Sight v2: smart glasses for blind and low-vision users, in build.</desc>
<style>
  .mono {{ font-family: 'Geist Mono', 'JetBrains Mono', 'SFMono-Regular', Consolas, Menlo, monospace; }}
  .disp {{ font-family: Michroma, Eurostile, 'Arial Black', 'Helvetica Neue', Arial, sans-serif; font-weight: 900; }}
  .body {{ font-family: Geist, 'Helvetica Neue', Arial, sans-serif; }}
  .name {{ font-size: 82px; }}
  .val  {{ font-size: 27px; }}
  .lbl  {{ font-size: 11px; letter-spacing: 1.6px; }}
  .sub  {{ font-size: 12.5px; }}
  .tag  {{ font-size: 12px; letter-spacing: 2px; }}
  .blink {{ animation: blink 1.6s steps(1, end) infinite; }}
  @keyframes blink {{ 50% {{ opacity: .15; }} }}
  .sheen {{ animation: sheen 8s cubic-bezier(.55, 0, .25, 1) 1s infinite; transform: translateX(-260px); }}
  @keyframes sheen {{ 0% {{ transform: translateX(-260px); }} 40% {{ transform: translateX(1000px); }} 100% {{ transform: translateX(1000px); }} }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-out infinite; }}
  @keyframes pulse {{ 0% {{ opacity: .55; transform: scale(1); }} 100% {{ opacity: 0; transform: scale(3.2); }} }}
  @media (prefers-reduced-motion: reduce) {{ .blink, .pulse {{ animation: none; }} .sheen {{ animation: none; opacity: 0; }} }}
</style>
<defs>
  <pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse" x="{INSET}" y="{INSET}">
    <path d="M48 0H0V48" fill="none" stroke="{t["ink"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1"/>
  </pattern>
  <linearGradient id="metal" x1="0" y1="0" x2="0" y2="1">{metal_stops}</linearGradient>
  <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t["sheen"]}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{t["sheen"]}" stop-opacity="{t["sheen_op"]}"/>
    <stop offset="1" stop-color="{t["sheen"]}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="nameClip"><text {name_attrs}>{NAME}</text></clipPath>
</defs>

<rect width="{W}" height="{H}" rx="6" fill="{t["bg"]}"/>
<rect x="{INSET}" y="{INSET}" width="{W - 2 * INSET}" height="{H - 2 * INSET}" fill="url(#grid)"/>
<rect x="{INSET}" y="{INSET}" width="{W - 2 * INSET}" height="{H - 2 * INSET}" fill="none" stroke="{t["line"]}"/>
{ticks(t)}
{crosshairs(t)}

<!-- top band -->
<line x1="{INSET}" y1="60" x2="{W - INSET}" y2="60" stroke="{t["line"]}"/>
<circle cx="44" cy="39" r="4.5" fill="{t["sig"]}" class="blink"/>
<text x="58" y="43" class="mono tag" fill="{t["ink"]}">AK-OS · GROUND STATION</text>
<text x="290" y="43" class="mono tag" fill="{t["faint"]}">/ GITHUB.COM/AHRAZKK</text>
<text x="{W - 42}" y="43" text-anchor="end" class="mono tag" fill="{t["mut"]}">TORONTO, ON · 43.65°N 79.38°W</text>

<!-- name, filled with brushed metal and swept by a specular highlight -->
<text {name_attrs} fill="url(#metal)">{NAME}</text>
<g clip-path="url(#nameClip)">
  <rect class="sheen" x="0" y="96" width="150" height="100" fill="url(#sheenGrad)" transform="skewX(-18)"/>
</g>

<!-- dimension line under the name -->
<g stroke="{t["faint"]}" stroke-width="1" fill="{t["faint"]}">
  <line x1="56" y1="196" x2="56" y2="212"/><line x1="894" y1="196" x2="894" y2="212"/>
  <line x1="62" y1="204" x2="888" y2="204"/>
  <path d="M56 204l8-3.5v7z M894 204l-8-3.5v7z" stroke="none"/>
</g>
<rect x="388" y="196" width="162" height="16" fill="{t["bg"]}"/>
<text x="469" y="208" text-anchor="middle" class="mono lbl" fill="{t["sig"]}">SOFTWARE + AI ENGINEER</text>

<text x="56" y="240" class="body" font-size="17" fill="{t["mut"]}">I build the layer underneath: inference servers, agents with real evals, and real-time systems.</text>

<!-- fig. callout on the right of the name -->
<g class="mono" font-size="11" fill="{t["faint"]}">
  <text x="{W - 42}" y="104" text-anchor="end">FIG. 1</text>
  <text x="{W - 42}" y="122" text-anchor="end">OPERATOR</text>
  <text x="{W - 42}" y="160" text-anchor="end" fill="{t["mut"]}">STATUS</text>
  <text x="{W - 42}" y="178" text-anchor="end" fill="{t["ink"]}">SHIPPING</text>
</g>
<line x1="{W - 150}" y1="118" x2="908" y2="118" stroke="{t["faint"]}" stroke-dasharray="2 4"/>

<!-- telemetry -->
{cells(t)}

<!-- title block -->
<line x1="{INSET}" y1="400" x2="{W - INSET}" y2="400" stroke="{t["line"]}"/>
<text x="44" y="425" class="mono lbl" fill="{t["faint"]}">DWG AK-OS/GH-01 · SHEET 1 OF 1 · REV 2026.12</text>
<text x="{W / 2:.0f}" y="425" text-anchor="middle" class="mono lbl" fill="{t["ink"]}">HIREAHRAZ.DEV</text>
<text x="{W - 42}" y="425" text-anchor="end" class="mono lbl" fill="{t["faint"]}">SCALE 1:1 · UNITS TOK/S</text>
</svg>
"""


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"header-{name}.svg").write_text(svg(theme), encoding="utf-8")
        print("wrote", out / f"header-{name}.svg")


if __name__ == "__main__":
    main()
