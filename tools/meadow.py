"""Two 3D ASCII cats walking together through a meadow, as one animated SVG.

Layers, back to front: far grass and small flowers, the two cats, the grass at
their feet (drawn over their paws, and bent while they walk through it), then
the tall grass and big flowers along the bottom edge. A light breeze moves
across the meadow from left to right.
"""
import math
import random
from xml.sax.saxutils import escape

MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

PALETTE = {
    "dark": dict(
        grass_back=["#1b5e2b", "#226b33", "#2a7a3b"], grass_mid=["#238636", "#2ea043", "#3a9a4f"],
        grass_front=["#2ea043", "#3fb950", "#46b35a"], stem="#3fb950", leaf="#56d364",
        cat="#f5c896", cat2="#c9d1d9", shadow="#2d333b", heart="#ff7b9c",
        flowers=dict(
            blossom=[("#f9a8d4", "#f2cc60"), ("#f0f6fc", "#f2cc60"), ("#d2a8ff", "#f2cc60")],
            tulip=[("#ff7b72",), ("#ff9bce",), ("#f2cc60",), ("#ffa657",)],
            rose=[("#ff6b6b",), ("#f778ba",)],
            sunflower=[("#f2cc60", "#bb8009")],
            lavender=[("#bc8cff",)],
            daisy=[("#f0f6fc", "#f2cc60"), ("#ffd1e3", "#f2cc60")],
            cluster=[("#79c0ff", "#f0f6fc"), ("#a5b4fc", "#f0f6fc"), ("#d2a8ff", "#f0f6fc")],
            bud=[("#f9a8d4",), ("#f2cc60",), ("#79c0ff",), ("#f0f6fc",), ("#ffa657",)],
        )),
    "light": dict(
        grass_back=["#8fd19e", "#6fc283", "#4ac26b"], grass_mid=["#2da44e", "#1a7f37", "#3fa55a"],
        grass_front=["#1a7f37", "#116329", "#2da44e"], stem="#1a7f37", leaf="#2da44e",
        cat="#94531c", cat2="#57606a", shadow="#d0d7de", heart="#d6336c",
        flowers=dict(
            blossom=[("#bf3989", "#bf8700"), ("#8c959f", "#bf8700"), ("#8250df", "#bf8700")],
            tulip=[("#cf222e",), ("#bf3989",), ("#bf8700",), ("#bc4c00",)],
            rose=[("#cf222e",), ("#bf3989",)],
            sunflower=[("#bf8700", "#6f4400")],
            lavender=[("#8250df",)],
            daisy=[("#8c959f", "#bf8700"), ("#d16d9e", "#bf8700")],
            cluster=[("#0969da", "#8c959f"), ("#6639ba", "#8c959f"), ("#8250df", "#8c959f")],
            bud=[("#bf3989",), ("#bf8700",), ("#0969da",), ("#8c959f",), ("#bc4c00",)],
        )),
}

# art, mask. Mask letters: P petal, C centre, S stem, L leaf.
FLOWERS = {
    "blossom":   ([" _ _ ", "(_@_)", " (_) ", "  |  ", " \\|  "],
                  [" P P ", "PPCPP", " PPP ", "  S  ", " LS  "]),
    "tulip":     ([" \\V/ ", " (_) ", "  |  ", " \\|/ ", "  |  "],
                  [" PPP ", " PPP ", "  S  ", " LSL ", "  S  "]),
    "rose":      ([" @@ ", "(@@)", " \\| ", "  |/", "  | "],
                  [" PP ", "PPPP", " LS ", "  SL", "  S "]),
    "sunflower": ([" \\|/ ", "-(#)-", " /|\\ ", "  |  ", " \\|/ ", "  |  "],
                  [" PPP ", "PPCPP", " PPP ", "  S  ", " LSL ", "  S  "]),
    "lavender":  ([" ' ", " :;", ";: ", " :;", ";: ", " | ", "\\| "],
                  [" P ", " PP", "PP ", " PP", "PP ", " S ", "LS "]),
    "daisy":     ([" \|/ ", "-(o)-", " /|\ ", "  |  ", "  |/ "],
                  [" PPP ", "PPCPP", " PPP ", "  S  ", "  SL "]),
    "cluster":   ([" .o. ", "o.O.o", " 'o' ", "  |  ", " \|  "],
                  [" PPP ", "PCPCP", " PPP ", "  S  ", " LS  "]),
    "bud":       (["o", "|"], ["P", "S"]),
}


def flower_svg(kind, colours, pal, x, base_y, size):
    """Draw one flower whose bottom row sits on base_y. Returns (svg, width)."""
    art, mask = FLOWERS[kind]
    petal = colours[0]
    centre = colours[1] if len(colours) > 1 else colours[0]
    fills = {"P": petal, "C": centre, "S": pal["stem"], "L": pal["leaf"]}
    lh = size * 0.92
    rows = []
    top = base_y - (len(art) - 1) * lh
    for j, (line, m) in enumerate(zip(art, mask)):
        spans, cur, buf = [], None, ""
        for ch, mk in zip(line, m):
            f = fills.get(mk)
            if f != cur and buf:
                spans.append((cur, buf))
                buf = ""
            cur = f
            buf += ch
        if buf:
            spans.append((cur, buf))
        inner = "".join(f'<tspan fill="{f}">{escape(b)}</tspan>' if f else escape(b) for f, b in spans)
        rows.append(f'<text x="{x:.1f}" y="{top + j * lh:.1f}" font-size="{size}" xml:space="preserve" style="white-space:pre">{inner}</text>')
    return "".join(rows), len(art[0]) * size * 0.6


def tuft(rng, width, height):
    """A clump of grass blades as rows of characters, top row first."""
    cols = []
    for c in range(width):
        h = rng.randint(1, height)
        lean = "\\" if c < width / 2 - 0.5 else "/" if c > width / 2 - 0.5 else "|"
        col = [rng.choice([lean, "|", lean])]
        for _ in range(h - 1):
            col.insert(0, rng.choice(["|", lean, "|"]))
        col[0] = rng.choice(["'", ",", "`", col[0], col[0]])
        cols.append(col)
    rows = []
    for r in range(height):
        rows.append("".join(col[r - (height - len(col))] if r >= height - len(col) else " " for col in cols))
    return rows


class Pass:
    """When the walking cats cover a given x, as fractions of the loop."""

    def __init__(self, W, gw, regions, right_end=0.48, left_start=0.50):
        self.W, self.gw, self.regions = W, gw, regions
        self.r_end, self.l_start = right_end, left_start

    def windows(self, x):
        W, gw, span = self.W, self.gw, self.W + self.gw
        out = []
        for a, b in self.regions:            # walking right
            t0 = (x - b + gw) / span * self.r_end
            t1 = (x - a + gw) / span * self.r_end
            out.append((max(0.0, t0), min(self.r_end, t1), 1))
        for a, b in self.regions:            # walking left, group mirrored
            ma, mb = gw - b, gw - a
            t0 = self.l_start + (W - (x - mb)) / span * self.r_end
            t1 = self.l_start + (W - (x - ma)) / span * self.r_end
            out.append((max(self.l_start, t0), min(self.l_start + self.r_end, t1), -1))
        return sorted(w for w in out if w[1] > w[0])


def bend_keyframes(name, windows, angle):
    """Keyframes that press the grass over while the cats pass, then let it spring back."""
    pts = [(0.0, 0.0)]
    for t0, t1, d in windows:
        p0, p1 = t0 * 100, t1 * 100
        seq = [(p0 - 0.4, 0.0), (p0 + 0.6, angle * d), (p1, angle * d * 0.75),
               (p1 + 1.0, -angle * d * 0.3), (p1 + 2.0, angle * d * 0.1), (p1 + 2.8, 0.0)]
        for p, a in seq:
            if 0 < p < 100 and p > pts[-1][0] + 0.05:
                pts.append((p, a))
    pts.append((100.0, 0.0))
    body = " ".join(f"{p:.2f}% {{ transform: rotate({a:.1f}deg); }}" for p, a in pts)
    return f"@keyframes {name} {{ {body} }}"


def text_rows(lines, x, y, size, fill, line_h=None):
    line_h = line_h or size
    out = [f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" xml:space="preserve" style="white-space:pre">']
    for j, line in enumerate(lines):
        if line.strip():
            out.append(f'<tspan x="{x}" y="{y + (j + 1) * line_h:.2f}">{escape(line.rstrip())}</tspan>')
    out.append("</text>")
    return "".join(out)


def spaced(rng, count, lo, hi, gap):
    """count x positions in [lo, hi], at least gap apart (fewer if they do not fit)."""
    xs = []
    for _ in range(count * 40):
        if len(xs) == count:
            break
        x = rng.uniform(lo, hi)
        if all(abs(x - o) >= gap for o in xs):
            xs.append(x)
    return sorted(xs)


def foot_span(frames, size):
    """Leftmost and rightmost paw columns in the bottom rows, in px."""
    lo, hi = 10 ** 9, -1
    for body, _ in frames:
        for line in body[-3:]:
            s = line.rstrip()
            if s.strip():
                lo = min(lo, len(s) - len(s.lstrip()))
                hi = max(hi, len(s))
    return lo * size * 0.6, hi * size * 0.6


def meadow_svg(theme, ginger, grey, seed=7):
    """ginger / grey: (frames, feet_row) from ascii3d, both walking right."""
    pal = PALETTE[theme]
    rng = random.Random(seed)
    W, H = 900, 300
    TOP = 48
    ground = 226
    breeze = 4.2
    css = [f"text {{ font-family: {MONO}; }}",
           ".sw, .bd { transform-box: fill-box; transform-origin: 50% 100%; }",
           f".sw {{ animation: wind {breeze}s ease-in-out infinite; }}",
           f"@keyframes wind {{ 0%, 100% {{ transform: rotate(-3deg); }} 50% {{ transform: rotate(5deg); }} }}"]

    def sway(x, amp=1.0):
        delay = -(x / W) * breeze - rng.uniform(0, 0.4)
        dur = breeze * rng.uniform(0.92, 1.08)
        return f'class="sw" style="animation-delay:{delay:.2f}s;animation-duration:{dur:.2f}s"'

    # ---- the walking pair
    gsize, ysize = 6.0, 5.4
    g_frames, g_feet = ginger
    y_frames, y_feet = grey
    gcw = len(g_frames[0][0][0]) * gsize * 0.6
    ycw = len(y_frames[0][0][0]) * ysize * 0.6
    g_off = ycw * 0.60
    gw = g_off + gcw
    g_top = ground - (g_feet + 1) * gsize + 5
    y_top = ground - 8 - (y_feet + 1) * ysize + 5
    ga, gb = foot_span(g_frames, gsize)
    ya, yb = foot_span(y_frames, ysize)
    regions = [(ya, yb), (g_off + ga, g_off + gb)]
    speed = 49.0
    loop = round((W + gw) / speed / 0.48, 1)
    shift = -12.0
    n, period = len(g_frames), 0.9
    css.append(f"@keyframes fk {{ 0% {{ opacity: 1; }} {100 / n:.3f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
    css.append(f".f {{ opacity: 0; animation: fk {period}s step-end infinite; }}")
    for i in range(n):
        css.append(f".f{i} {{ animation-delay: {i * period / n - period:.3f}s; }}")
    pair = []
    for i, (body, shadow) in enumerate(y_frames):
        pair.append(f'<g class="f f{i}">' + text_rows(body, 0, y_top, ysize, pal["cat2"]) + "</g>")
    for i, (body, shadow) in enumerate(g_frames):
        pair.append(f'<g class="f f{i}">' + text_rows(body, g_off, g_top, gsize, pal["cat"]) + "</g>")
    # a small heart now and then, between the two of them
    pair.append(f'<text class="heart" x="{g_off + gcw * 0.12:.0f}" y="{g_top + 10:.0f}" font-size="15" fill="{pal["heart"]}">\u2665</text>')
    css.append("@keyframes hb { 0%, 62% { opacity: 0; transform: translateY(6px) scale(.6); } 68% { opacity: 1; transform: translateY(0) scale(1); }"
               " 86% { opacity: .9; transform: translateY(-16px) scale(1.05); } 94%, 100% { opacity: 0; transform: translateY(-26px) scale(.9); } }"
               ".heart { transform-box: fill-box; transform-origin: center; animation: hb 7s ease-out infinite; }")
    css.append(f"@keyframes roam {{ 0% {{ transform: translateX({-gw:.0f}px); }} 48% {{ transform: translateX({W}px); }} "
               f"50% {{ transform: translateX({W}px); }} 98% {{ transform: translateX({-gw:.0f}px); }} 100% {{ transform: translateX({-gw:.0f}px); }} }}"
               f".roam {{ animation: roam {loop}s linear {shift}s infinite; }}"
               "@keyframes rk { 0% { opacity: 1; } 49% { opacity: 0; } 100% { opacity: 1; } }"
               "@keyframes lk { 0% { opacity: 0; } 49% { opacity: 1; } 99.9% { opacity: 0; } }"
               f".right {{ animation: rk {loop}s step-end {shift}s infinite; }} .left {{ opacity: 0; animation: lk {loop}s step-end {shift}s infinite; }}")

    passes = Pass(W, gw, regions)

    # ---- far layer: short grass and small flowers, behind the cats
    back = []
    x = -4.0
    while x < W:
        rows = tuft(rng, rng.randint(2, 4), 2)
        back.append(f'<g {sway(x)}>' + text_rows(rows, round(x, 1), ground - 20, 8.5, rng.choice(pal["grass_back"]), 7.5) + "</g>")
        x += rng.uniform(11, 18)
    far_flowers = []
    for fx in spaced(rng, 18, 5, W - 30, 34):
        kind = rng.choice(["bud", "bud", "blossom", "tulip", "lavender", "bud", "rose"])
        svg, _ = flower_svg(kind, rng.choice(pal["flowers"][kind]), pal, fx, ground - 6 - rng.uniform(0, 6), 7.5)
        far_flowers.append(f'<g opacity=".8" {sway(fx)}>{svg}</g>')

    # ---- feet layer: grass the cats walk through, bent as they pass
    mid = []
    x, k = -6.0, 0
    while x < W:
        rows = tuft(rng, rng.randint(2, 4), 2)
        cx = x + len(rows[0]) * 11 * 0.3
        name = f"b{k}"
        css.append(bend_keyframes(name, passes.windows(cx), rng.uniform(24, 34)))
        css.append(f".{name} {{ animation: {name} {loop}s linear {shift}s infinite; }}")
        mid.append(f'<g class="bd {name}"><g {sway(x)}>'
                   + text_rows(rows, round(x, 1), ground - 15, 11, rng.choice(pal["grass_mid"]), 9.5) + "</g></g>")
        x += rng.uniform(11, 17)
        k += 1
    mid_flowers = []
    for j, fx in enumerate(spaced(rng, 14, 10, W - 40, 52)):
        kind = rng.choice(["blossom", "tulip", "daisy", "bud", "lavender", "rose", "cluster", "bud"])
        svg, fw = flower_svg(kind, rng.choice(pal["flowers"][kind]), pal, fx, ground + 8 + rng.uniform(0, 6), 10.5)
        name = f"fb{j}"
        css.append(bend_keyframes(name, passes.windows(fx + fw / 2), rng.uniform(16, 24)))
        css.append(f".{name} {{ animation: {name} {loop}s linear {shift}s infinite; }}")
        mid_flowers.append(f'<g class="bd {name}"><g {sway(fx)}>{svg}</g></g>')

    # ---- front layer: tall grass and the biggest flowers along the bottom
    front = []
    x = -8.0
    while x < W:
        rows = tuft(rng, rng.randint(3, 5), rng.randint(2, 3))
        front.append(f'<g {sway(x)}>' + text_rows(rows, round(x, 1), H - 4 - len(rows) * 11.5, 13, rng.choice(pal["grass_front"]), 11.5) + "</g>")
        x += rng.uniform(18, 34)
    big = []
    kinds = ["sunflower", "tulip", "blossom", "daisy", "rose", "lavender", "cluster", "blossom", "tulip", "daisy",
             "sunflower", "rose", "lavender", "blossom", "tulip", "cluster"]
    slots = spaced(rng, len(kinds), 8, W - 60, 50)
    rng.shuffle(kinds)
    for kind, fx in zip(kinds, slots):
        size = rng.choice([14.5, 15.5, 16.5])
        svg, _ = flower_svg(kind, rng.choice(pal["flowers"][kind]), pal, fx, H - 6 - rng.uniform(0, 7), size)
        big.append(f'<g {sway(fx)}>{svg}</g>')

    css.append("@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .f0, .right { opacity: 1 !important; }"
               " .left, .heart { opacity: 0 !important; } .roam { transform: translateX(200px); } }")
    pair_g = "".join(pair)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 {TOP} {W} {H - TOP}" width="{W}" height="{H - TOP}" role="img" aria-label="Two 3D ASCII cats, a ginger one and a grey one, walking together through a meadow of grass and flowers">
<style>
{chr(10).join(css)}
</style>
<defs><g id="pair">{pair_g}</g></defs>
<g>{''.join(back)}</g>
<g>{''.join(far_flowers)}</g>
<g class="roam">
  <use class="right" href="#pair" xlink:href="#pair"/>
  <use class="left" href="#pair" xlink:href="#pair" transform="translate({gw:.0f} 0) scale(-1 1)"/>
</g>
<g>{''.join(mid)}</g>
<g>{''.join(mid_flowers)}</g>
<g>{''.join(front)}</g>
<g>{''.join(big)}</g>
</svg>
"""
