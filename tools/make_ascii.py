"""Build the animated ASCII banners for the profile README, in dark and light.

Usage: python tools/make_ascii.py assets   (or add: walk tank nap)

All motion is CSS inside the SVG, which GitHub plays when it shows the image.
Backgrounds are transparent so the art sits straight on the GitHub page.
"""
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
from ascii3d import Cat, Fish, render, to_text  # noqa: E402

MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": dict(fg="#e6edf3", mut="#9198a1", dim="#3d444d", cat="#f5c896", shadow="#30363d",
                 petal="#f9a8d4", petal2="#fcd34d", gold="#ffb454", leaf="#56d364", water="#79c0ff", sand="#8b7355",
                 win="#161b22", border="#30363d", prompt="#f9a8d4", ok="#7ee787"),
    "light": dict(fg="#1f2328", mut="#59636e", dim="#d1d9e0", cat="#94531c", shadow="#c8ced6",
                  petal="#d6409f", petal2="#d4a72c", gold="#b35900", leaf="#1a7f37", water="#0969da", sand="#9a6700",
                  win="#f6f8fa", border="#d1d9e0", prompt="#bf3989", ok="#1a7f37"),
}

REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .alt { opacity: 0 !important; } }"


def text_block(lines, x, y, size, fill, cls="", line_h=None):
    """One <text> with a tspan per line. Leading spaces are kept; empty lines are skipped."""
    line_h = line_h or size
    out = [f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" xml:space="preserve" style="white-space:pre"'
           + (f' class="{cls}"' if cls else "") + ">"]
    for j, line in enumerate(lines):
        line = line.rstrip()
        if line:
            out.append(f'<tspan x="{x}" y="{y + (j + 1) * line_h:.2f}">{escape(line)}</tspan>')
    out.append("</text>")
    return "".join(out)


def frame_css(n, period, prefix="f"):
    """CSS that shows frame i of n for 1/n of each period."""
    pct = 100 / n
    css = [f"@keyframes {prefix}k {{ 0% {{ opacity: 1; }} {pct:.3f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}",
           f".{prefix} {{ opacity: 0; animation: {prefix}k {period}s step-end infinite; }}"]
    for i in range(n):
        css.append(f".{prefix}{i} {{ animation-delay: {i * period / n - period:.3f}s; }}")
    return "\n".join(css)


def cat_frames(pose, n, cols, rows, world_w, center, theme):
    """Render n frames and crop all of them to the same band of non-empty rows."""
    frames = []
    for i in range(n):
        g = render(Cat(pose, i / n), cols, rows, world_w, center)
        frames.append(to_text(g, theme))
    used = [j for j in range(rows) if any((f[0][j] + f[1][j]).strip() for f in frames)]
    top, bottom = used[0], used[-1] + 1
    feet = max(j for j in range(rows) if any(f[0][j].strip() for f in frames)) - top
    return [(b[top:bottom], s[top:bottom]) for b, s in frames], feet


# ---------------------------------------------------------------- A: walk

def walk_svg(t, theme, frames, feet):
    W, H = 900, 215
    size, cols = 6, len(frames[0][0][0])
    cat_w = cols * size * 0.6
    n, period = len(frames), 0.9
    loop = 64
    ground_y = 200
    parts = []
    for i, (body, shadow) in enumerate(frames):
        parts.append(f'<g class="f f{i}">'
                     + text_block(shadow, 0, 0, size, t["shadow"])
                     + text_block(body, 0, 0, size, t["cat"]) + "</g>")
    # ground: sparse dots plus a few flowers and tufts
    ground = []
    for k in range(0, W, 11):
        ch = ".,.'.,.."[k // 11 % 8]
        ground.append(f'<text x="{k + (k * 7) % 5}" y="{ground_y + (k * 13) % 3}" font-size="9" fill="{t["dim"]}">{ch}</text>')
    plants = []
    for k, x in enumerate((70, 205, 390, 560, 700, 835)):
        if k % 2 == 0:
            petal = t["petal"] if k % 4 == 0 else t["petal2"]
            plants.append(f'<g class="sway s{k % 3}" style="transform-origin:{x + 4}px {ground_y}px">'
                          f'<text x="{x}" y="{ground_y - 13}" font-size="11" fill="{petal}">@</text>'
                          f'<text x="{x + 1}" y="{ground_y - 2}" font-size="11" fill="{t["leaf"]}">|</text></g>')
        else:
            plants.append(f'<text x="{x}" y="{ground_y - 1}" font-size="10" fill="{t["leaf"]}">\\|/</text>')
    css = f"""
  text {{ font-family: {MONO}; }}
  {frame_css(n, period)}
  .roam {{ animation: roam {loop}s linear -9s infinite; }}
  @keyframes roam {{ 0% {{ transform: translateX({-cat_w:.0f}px); }} 48% {{ transform: translateX({W:.0f}px); }}
                     50% {{ transform: translateX({W:.0f}px); }} 98% {{ transform: translateX({-cat_w:.0f}px); }}
                     100% {{ transform: translateX({-cat_w:.0f}px); }} }}
  .right {{ animation: rk {loop}s step-end -9s infinite; }}
  .left  {{ animation: lk {loop}s step-end -9s infinite; opacity: 0; }}
  @keyframes rk {{ 0% {{ opacity: 1; }} 49% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
  @keyframes lk {{ 0% {{ opacity: 0; }} 49% {{ opacity: 1; }} 99.9% {{ opacity: 0; }} }}
  .sway {{ animation: sway 3.2s ease-in-out infinite alternate; }}
  .s1 {{ animation-delay: -1.1s; }} .s2 {{ animation-delay: -2.3s; }}
  @keyframes sway {{ from {{ transform: rotate(-6deg); }} to {{ transform: rotate(6deg); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .f0, .right {{ opacity: 1 !important; }} .left {{ opacity: 0 !important; }}
    .roam {{ transform: translateX(300px); }} }}
"""
    cat_top = ground_y - (feet + 1) * size - 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A 3D ASCII cat walking back and forth across a little garden">
<style>{css}</style>
<defs><g id="cat">{''.join(parts)}</g></defs>
{''.join(ground)}
{''.join(plants)}
<g class="roam"><g transform="translate(0 {cat_top:.0f})">
  <use class="right" href="#cat" xlink:href="#cat"/>
  <use class="left" href="#cat" xlink:href="#cat" transform="translate({cat_w:.0f} 0) scale(-1 1)"/>
</g></g>
</svg>
"""


# ---------------------------------------------------------------- B: tank

def mirror(lines):
    swap = str.maketrans("<>()/\\[]{}", "><)(\\/][}{")
    w = max(len(l) for l in lines)
    return [l.ljust(w)[::-1].translate(swap) for l in lines]


FISH = [
    ["    __", " \\/ o\\", " /\\__/"],
    ["  _", "><_'>"],
    ["><(((('>"],
    ["><>"],
]


def tank_svg(t, theme):
    W, H = 900, 230
    css = [f"text {{ font-family: {MONO}; }}"]
    els = []
    # water surface: two rows of waves drifting
    wave = "~-~" * 120
    css.append("@keyframes wv { to { transform: translateX(-28.8px); } } .wv { animation: wv 3s linear infinite; }")
    els.append(f'<g class="wv"><text x="0" y="16" font-size="16" fill="{t["water"]}" opacity=".55">{wave}</text></g>')
    els.append(f'<text x="0" y="214" font-size="12" fill="{t["dim"]}">{escape("_.,-~^`-._.,,-~^`-.." * 20)}</text>')
    # seaweed: columns of parentheses that swap to sway
    css.append(frame_css(2, 2.4, prefix="w"))
    for k, (x, h) in enumerate(((95, 7), (118, 5), (610, 8), (634, 6), (820, 6))):
        for f in range(2):
            rows_ = []
            for r in range(h):
                lean = (r + f + k) % 2
                rows_.append(f'<text x="{x + lean * 5}" y="{206 - (h - r) * 13 + 13}" font-size="15" fill="{t["leaf"]}">{"(" if lean else ")"}</text>')
            els.append(f'<g class="w w{f}">' + "".join(rows_) + "</g>")
    # rocks
    for rx, rock in ((300, "_/^^\\_"), (470, "_/^\\__")):
        els.append(f'<text x="{rx}" y="207" font-size="13" fill="{t["mut"]}">' + escape(rock) + "</text>")
    # fish: (art, y, size, seconds per crossing, start offset, going right?, colour)
    school = [(1, 172, 14, 21, -7.0, False, t["water"]), (2, 58, 12, 33, -15.0, True, t["petal"]),
              (3, 44, 13, 15, -4.0, False, t["mut"]), (3, 188, 11, 18, -11.0, True, t["mut"])]
    for k, (idx, y, size, dur, delay, right, colour) in enumerate(school):
        art = FISH[idx] if right else mirror(FISH[idx])
        w = max(len(l) for l in art) * size * 0.6
        a, b = (-w - 10, W + 10) if right else (W + 10, -w - 10)
        css.append(f"@keyframes sw{k} {{ from {{ transform: translateX({a:.0f}px); }} to {{ transform: translateX({b:.0f}px); }} }}"
                   f".sw{k} {{ animation: sw{k} {dur}s linear {delay}s infinite; }}"
                   f"@keyframes bo{k} {{ from {{ transform: translateY(-4px); }} to {{ transform: translateY(4px); }} }}"
                   f".bo{k} {{ animation: bo{k} {1.6 + k * 0.3:.1f}s ease-in-out infinite alternate; }}")
        els.append(f'<g class="sw{k}"><g class="bo{k}">' + text_block(art, 0, y - size * len(art), size, colour, line_h=size * 1.05) + "</g></g>")
    # the goldfish: 3D, wagging, swims across and back
    gf, gsize = GOLDFISH[theme], 4.4
    gw = len(gf[0][0][0]) * gsize * 0.6
    css.append(frame_css(len(gf), 0.8, prefix="g"))
    loop = 40
    css.append(f"@keyframes gr {{ 0% {{ transform: translate({-gw:.0f}px, 0); }} 47% {{ transform: translate({W:.0f}px, -14px); }} "
               f"50% {{ transform: translate({W:.0f}px, -14px); }} 97% {{ transform: translate({-gw:.0f}px, 6px); }} 100% {{ transform: translate({-gw:.0f}px, 0); }} }}"
               f".groam {{ animation: gr {loop}s ease-in-out -7s infinite; }}"
               f".gright {{ animation: rk {loop}s step-end -7s infinite; }} .gleft {{ animation: lk {loop}s step-end -7s infinite; opacity: 0; }}"
               "@keyframes rk { 0% { opacity: 1; } 48.5% { opacity: 0; } 100% { opacity: 1; } } @keyframes lk { 0% { opacity: 0; } 48.5% { opacity: 1; } 99.5% { opacity: 0; } }")
    gparts = "".join(f'<g class="g g{i}">' + text_block(b, 0, 0, gsize, t["gold"]) + "</g>" for i, (b, _) in enumerate(gf))
    els.insert(0, f'<defs><g id="gold">{gparts}</g></defs>')
    els.append(f'<g class="groam"><g transform="translate(0 70)"><use class="gright" href="#gold" xlink:href="#gold"/>'
               f'<use class="gleft" href="#gold" xlink:href="#gold" transform="translate({gw:.0f} 0) scale(-1 1)"/></g></g>')
    # bubbles
    for k, (x, dur, delay, ch) in enumerate(((112, 5.5, 0, "o"), (120, 6.5, -2.2, "."), (628, 6.0, -1.0, "o"),
                                             (640, 7.0, -3.8, "O"), (316, 6.8, -4.6, "."), (830, 5.8, -0.6, "o"))):
        css.append(f".bu{k} {{ animation: bu {dur}s ease-in {delay}s infinite; }}")
        els.append(f'<text class="bu{k}" x="{x}" y="196" font-size="11" fill="{t["water"]}">{ch}</text>')
    css.append("@keyframes bu { 0% { transform: translateY(0); opacity: 0; } 10% { opacity: .9; } 85% { opacity: .7; } 100% { transform: translateY(-175px); opacity: 0; } }")
    # a crab pacing on the sand
    crab = escape("(\\/)(°,,°)(\\/)")
    css.append("@keyframes cr { 0%, 100% { transform: translateX(380px); } 50% { transform: translateX(700px); } }"
               ".cr { animation: cr 22s ease-in-out infinite; }"
               "@keyframes st { 50% { transform: translateY(-2px); } } .st { animation: st .5s steps(1) infinite; }")
    els.append(f'<g class="cr"><g class="st"><text x="0" y="205" font-size="13" fill="{t["petal"]}">{crab}</text></g></g>')
    css.append(REDUCED)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="An ASCII aquarium: fish swimming, seaweed swaying, bubbles rising, a crab on the sand">'
            f'<style>{chr(10).join(css)}</style>{"".join(els)}</svg>')


# ---------------------------------------------------------------- C: nap

TERMINAL = [
    ("whoami", "ahraz · software + ai engineer · toronto"),
    ("ls projects/", "miniserve  triagebench  aegis  transinet  4sight"),
    ("cat now.txt", "building smart glasses for blind & low-vision users"),
]


def nap_svg(t, theme, frames, feet):
    W, H = 900, 400
    wx, wy, ww, wh = 40, 132, 820, 252
    css = [f"text {{ font-family: {MONO}; }}"]
    els = [f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="12" fill="{t["win"]}" stroke="{t["border"]}"/>',
           f'<line x1="{wx}" y1="{wy + 36}" x2="{wx + ww}" y2="{wy + 36}" stroke="{t["border"]}"/>']
    for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        els.append(f'<circle cx="{wx + 22 + k * 20}" cy="{wy + 18}" r="6" fill="{c}"/>')
    els.append(f'<text x="{wx + ww / 2}" y="{wy + 23}" text-anchor="middle" font-size="13" fill="{t["mut"]}">ahraz@toronto: ~</text>')
    size, cw, lh = 16, 9.6, 27
    tt, y = 0.6, wy + 68
    for cmd, out in TERMINAL:
        x0 = wx + 24
        els.append(f'<text x="{x0}" y="{y}" font-size="{size}" fill="{t["prompt"]}">$</text>')
        els.append(f'<text x="{x0 + 2 * cw}" y="{y}" font-size="{size}" fill="{t["fg"]}" xml:space="preserve">{escape(cmd)}</text>')
        n = len(cmd)
        k = len(css)
        css.append(f"@keyframes ty{k} {{ from {{ transform: translateX(0); }} to {{ transform: translateX({n * cw:.1f}px); }} }}"
                   f".ty{k} {{ animation: ty{k} {n * 0.07:.2f}s steps({n}, end) {tt:.2f}s both; }}")
        els.append(f'<rect class="ty{k}" x="{x0 + 2 * cw - 1}" y="{y - 15}" width="{n * cw + 2:.1f}" height="21" fill="{t["win"]}"/>')
        tt += n * 0.07 + 0.35
        css.append(f".op{k} {{ animation: op 0.01s linear {tt:.2f}s both; }}")
        els.append(f'<text class="op{k}" x="{x0}" y="{y + lh - 4}" font-size="{size - 1}" fill="{t["mut"]}" xml:space="preserve">{escape(out)}</text>')
        tt += 0.5
        y += lh * 2 - 2
    css.append("@keyframes op { from { opacity: 0; } to { opacity: 1; } }")
    css.append(f"@keyframes bl {{ 50% {{ opacity: 0; }} }} .cur {{ animation: op .01s linear {tt:.2f}s both, bl 1.1s steps(1) {tt:.2f}s infinite; }}")
    els.append(f'<text x="{wx + 24}" y="{y}" font-size="{size}" fill="{t["prompt"]}">$</text>'
               f'<rect class="cur" x="{wx + 24 + 2 * cw}" y="{y - 14}" width="9" height="18" fill="{t["fg"]}"/>')
    # the cat naps on the window's top edge and breathes
    fsize = 5.6
    n = len(frames)
    css.append(frame_css(n, 3.6))
    cat_w = len(frames[0][0][0]) * fsize * 0.6
    cx = wx + ww - cat_w - 30
    cy = wy - (feet + 1) * fsize + 7
    for i, (body, shadow) in enumerate(frames):
        els.append(f'<g class="f f{i}">' + text_block(body, cx, cy, fsize, t["cat"]) + "</g>")
    # z z z
    for k in range(3):
        css.append(f".z{k} {{ animation: zz 4.2s ease-out {k * 1.4:.1f}s infinite; opacity: 0; }}")
        els.append(f'<text class="z{k}" x="{cx + cat_w * 0.72:.0f}" y="{cy + 22:.0f}" font-size="{13 + k * 2}" fill="{t["mut"]}">z</text>')
    css.append("@keyframes zz { 0% { transform: translate(0, 0); opacity: 0; } 15% { opacity: .9; } 100% { transform: translate(34px, -46px); opacity: 0; } }")
    css.append("@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .f0 { opacity: 1 !important; } [class^=ty] { transform: translateX(400px); } }")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="A terminal window introducing Ahraz, with a 3D ASCII cat asleep on top of it">'
            f'<style>{chr(10).join(css)}</style>{"".join(els)}</svg>')


GOLDFISH = {}
BUILDERS = {"tank": tank_svg}


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
    which = sys.argv[2:] or ["walk"]
    out.mkdir(parents=True, exist_ok=True)
    if "walk" in which:
        for theme, t in THEMES.items():
            frames, feet = cat_frames("walk", 12, 92, 44, 3.2, (0.0, 0.70, 0.0), theme)
            (out / f"walk-{theme}.svg").write_text(walk_svg(t, theme, frames, feet), encoding="utf-8")
            # a still of frame 0 for checking the drawing
            still = "\n".join(frames[0][0])
            (out.parent / f"_still-{theme}.txt").write_text(still, encoding="utf-8")
            body, shadow = frames[0]
            (out.parent / f"_still-{theme}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(body[0]) * 3.6:.0f} {len(body) * 6 + 4}">'
                f'<style>text {{ font-family: {MONO}; }}</style>'
                + text_block(shadow, 0, 0, 6, t["shadow"]) + text_block(body, 0, 0, 6, t["cat"]) + "</svg>", encoding="utf-8")
            print("wrote walk", theme)
    if "tank" in which:
        for theme in THEMES:
            frames = [to_text(render(Fish(i / 8), 64, 30, 2.7, (-0.15, 0.0, 0.0), yaw_deg=-18, pitch_deg=8), theme) for i in range(8)]
            used = [j for j in range(30) if any(f[0][j].strip() for f in frames)]
            GOLDFISH[theme] = [(b[used[0]:used[-1] + 1], s_[used[0]:used[-1] + 1]) for b, s_ in frames]
            (out.parent / f"_still-fish-{theme}.txt").write_text("\n".join(GOLDFISH[theme][0][0]), encoding="utf-8")
    if "nap" in which:
        for theme, t in THEMES.items():
            frames, feet = cat_frames("loaf", 8, 80, 40, 2.6, (0.05, 0.42, 0.0), theme)
            (out / f"nap-{theme}.svg").write_text(nap_svg(t, theme, frames, feet), encoding="utf-8")
            (out.parent / f"_still-nap-{theme}.txt").write_text("\n".join(frames[0][0]), encoding="utf-8")
            print("wrote nap", theme)
    for name in which:
        if name in BUILDERS:
            for theme, t in THEMES.items():
                (out / f"{name}-{theme}.svg").write_text(BUILDERS[name](t, theme), encoding="utf-8")
                print("wrote", name, theme)


if __name__ == "__main__":
    main()
