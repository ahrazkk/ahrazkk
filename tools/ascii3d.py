"""A tiny ray-marcher that draws a cat as shaded ASCII, frame by frame.

Pure Python, no dependencies. Each frame is a grid of cells; each cell is one of
  None              background
  ("body", v)       cat surface, v = brightness 0..1
  ("eye",)          open eye or nose (drawn darkest)
  ("shut",)         closed eye (drawn as a short line)
  ("shadow", s)     ground shadow, s = darkness 0..1
"""
import math

# ---------------------------------------------------------------- vector helpers

def norm(x, y, z):
    l = math.sqrt(x * x + y * y + z * z) or 1.0
    return x / l, y / l, z / l


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def sd_sphere(px, py, pz, cx, cy, cz, r):
    dx, dy, dz = px - cx, py - cy, pz - cz
    return math.sqrt(dx * dx + dy * dy + dz * dz) - r


def sd_ellipsoid(px, py, pz, cx, cy, cz, rx, ry, rz):
    x, y, z = (px - cx) / rx, (py - cy) / ry, (pz - cz) / rz
    k0 = math.sqrt(x * x + y * y + z * z)
    x2, y2, z2 = x / rx, y / ry, z / rz
    k1 = math.sqrt(x2 * x2 + y2 * y2 + z2 * z2) or 1e-9
    return k0 * (k0 - 1.0) / k1


def sd_limb(px, py, pz, seg):
    """Capsule whose radius tapers from r1 at a to r2 at b."""
    ax, ay, az, bx, by, bz, r1, r2 = seg
    pax, pay, paz = px - ax, py - ay, pz - az
    bax, bay, baz = bx - ax, by - ay, bz - az
    h = (pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz)
    h = 0.0 if h < 0 else 1.0 if h > 1 else h
    dx, dy, dz = pax - bax * h, pay - bay * h, paz - baz * h
    return math.sqrt(dx * dx + dy * dy + dz * dz) - (r1 + (r2 - r1) * h)


# ---------------------------------------------------------------- the cat

class Cat:
    """pose='walk' (phase 0..1 through one stride) or pose='loaf' (sleeping, phase = breath)."""

    def __init__(self, pose="walk", phase=0.0, head_turn=48, stride=0.11):
        self.pose = pose
        a = 2 * math.pi * phase
        if pose == "walk":
            bob = 0.022 * math.cos(2 * a)
            self.body = (0.0, 0.56 + bob, 0.0, 0.60, 0.33, 0.35)
            hx, hy = 0.66, 0.97 + bob
            self.head = (hx, hy, 0.0, 0.38)
            self.cheek = (hx + 0.05, hy - 0.11, 0.0, 0.33, 0.26, 0.36)
            self.limbs = []
            for lx, lz, off in ((0.33, 0.17, 0.0), (0.33, -0.17, math.pi), (-0.36, 0.17, math.pi), (-0.36, -0.17, 0.0)):
                s = math.sin(a + off)
                lift = 0.08 * max(0.0, math.cos(a + off))
                self.limbs.append((lx, 0.46 + bob, lz, lx + stride * s, 0.08 + lift, lz, 0.12, 0.095))
            sway = 0.10 * math.sin(a)
            self.tail = [(-0.50, 0.64 + bob, 0.0, -0.84, 0.70 + bob, sway * 0.4, 0.085, 0.078),
                         (-0.84, 0.70 + bob, sway * 0.4, -1.06, 0.86 + bob, sway * 0.8, 0.078, 0.072),
                         (-1.06, 0.86 + bob, sway * 0.8, -1.08, 1.06 + bob, sway, 0.072, 0.066)]
            self.paws = []
        else:
            br = 1.0 + 0.035 * math.sin(a)
            self.body = (0.0, 0.36 * br, 0.0, 0.66, 0.36 * br, 0.43)
            hx, hy = 0.60, 0.60 + 0.02 * math.sin(a)
            self.head = (hx, hy, 0.0, 0.33)
            self.cheek = (hx + 0.05, hy - 0.09, 0.0, 0.30, 0.24, 0.32)
            self.limbs = []
            self.paws = [(0.70, 0.09, 0.17, 0.16, 0.09, 0.11), (0.70, 0.09, -0.17, 0.16, 0.09, 0.11)]
            self.tail = [(-0.62, 0.14, 0.18, -0.25, 0.08, 0.48, 0.085, 0.08),
                         (-0.25, 0.08, 0.48, 0.35, 0.07, 0.50, 0.08, 0.07)]
        hx, hy, hz, hr = self.head
        # the head turns toward the viewer while the body keeps going sideways
        turn = math.radians(head_turn)
        fx, fz = math.cos(turn), math.sin(turn)      # face direction
        lx_, lz_ = -math.sin(turn), math.cos(turn)   # head's sideways direction
        cx_, cy_, cz_, crx, cry, crz = self.cheek
        self.cheek = (hx + 0.05 * fx, cy_, 0.05 * fz, crx, cry, crz)
        self.ears = [(hx - 0.06 * fx + s * 0.17 * lx_, hy + 0.22, -0.06 * fz + s * 0.17 * lz_,
                      hx - 0.09 * fx + s * 0.25 * lx_, hy + 0.53, -0.09 * fz + s * 0.25 * lz_, 0.13, 0.03) for s in (1, -1)]
        self.eyes = []
        for s in (1, -1):
            ex, ey, ez = norm(0.80 * fx + s * 0.50 * lx_, 0.10, 0.80 * fz + s * 0.50 * lz_)
            self.eyes.append((hx + hr * ex, hy + hr * ey, hr * ez))
        nx, ny, nz = norm(fx, -0.24, fz)
        self.nose = (hx + (hr + 0.03) * nx, hy - 0.06 + hr * ny, (hr + 0.03) * nz)
        self.center = (0.0, 0.75 if pose == "walk" else 0.45, 0.0)
        self.radius = 1.75

    def sdf(self, x, y, z):
        d = sd_ellipsoid(x, y, z, *self.body)
        d = smin(d, sd_sphere(x, y, z, *self.head), 0.12)
        d = smin(d, sd_ellipsoid(x, y, z, *self.cheek), 0.06)
        for e in self.ears:
            d = smin(d, sd_limb(x, y, z, e), 0.04)
        for l in self.limbs:
            d = smin(d, sd_limb(x, y, z, l), 0.10)
        for p in self.paws:
            d = smin(d, sd_ellipsoid(x, y, z, *p), 0.06)
        for t in self.tail:
            d = smin(d, sd_limb(x, y, z, t), 0.06)
        return d

    def feature(self, x, y, z):
        for ex, ey, ez in self.eyes:
            dx, dy, dz = x - ex, y - ey, z - ez
            if self.pose == "walk":
                if dx * dx + dy * dy * 0.45 + dz * dz < 0.085 ** 2:
                    return ("eye",)
            else:
                if abs(dy + 0.01) < 0.025 and dx * dx + dz * dz < 0.085 ** 2:
                    return ("shut",)
        nx, ny, nz = self.nose
        if (x - nx) ** 2 + (y - ny) ** 2 + (z - nz) ** 2 < 0.05 ** 2:
            return ("eye",)
        return None



class Fish:
    """A round little goldfish seen side-on. phase 0..1 wags the tail once."""
    ground = False

    def __init__(self, phase=0.0):
        a = 2 * math.pi * phase
        w = 0.16 * math.sin(a)
        self.body = (0.0, 0.0, 0.0, 0.70, 0.50, 0.26)
        self.belly = (0.12, -0.10, 0.0, 0.50, 0.38, 0.27)
        self.tail = [(-0.60, 0.0, w * 0.3, -1.02, 0.30, w, 0.10, 0.05), (-0.60, 0.0, w * 0.3, -1.02, -0.30, w, 0.10, 0.05)]
        self.fan = (-0.95, 0.0, w, 0.20, 0.36, 0.05)
        self.dorsal = (-0.05, 0.46, 0.0, 0.34, 0.16, 0.05)
        self.fin = (0.10, -0.22, 0.20 + 0.03 * math.sin(a * 2), 0.18, 0.08, 0.06)
        self.eyes = [(0.46, 0.12, s * 0.21) for s in (1, -1)]
        self.center = (-0.15, 0.0, 0.0)
        self.radius = 1.35

    def sdf(self, x, y, z):
        d = sd_ellipsoid(x, y, z, *self.body)
        d = smin(d, sd_ellipsoid(x, y, z, *self.belly), 0.10)
        d = smin(d, sd_ellipsoid(x, y, z, *self.dorsal), 0.06)
        d = smin(d, sd_ellipsoid(x, y, z, *self.fin), 0.04)
        d = smin(d, sd_ellipsoid(x, y, z, *self.fan), 0.08)
        for t in self.tail:
            d = smin(d, sd_limb(x, y, z, t), 0.08)
        return d

    def feature(self, x, y, z):
        for ex, ey, ez in self.eyes:
            if (x - ex) ** 2 + (y - ey) ** 2 + (z - ez) ** 2 < 0.085 ** 2:
                return ("eye",)
        return None


# ---------------------------------------------------------------- renderer

LIGHT = norm(0.45, 1.0, 0.6)


def render(cat, cols, rows, world_w, center, yaw_deg=-36, pitch_deg=16, cell_aspect=0.6):
    """Orthographic render. cell_aspect = char width / line height."""
    yaw = math.radians(yaw_deg)
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    p = math.radians(pitch_deg)
    dx, dy, dz = 0.0, -math.sin(p), -math.cos(p)        # view direction
    ux, uy, uz = 0.0, math.cos(p), -math.sin(p)         # screen up
    sw = world_w / cols
    sh = sw / cell_aspect
    ccx, ccy, ccz = center
    bcx, bcy, bcz = cat.center
    # light in model space
    lx = LIGHT[0] * cy_ - LIGHT[2] * sy_
    lz = LIGHT[0] * sy_ + LIGHT[2] * cy_
    ly = LIGHT[1]

    def to_model(x, y, z):
        return x * cy_ - z * sy_, y, x * sy_ + z * cy_

    grid = []
    for j in range(rows):
        row = []
        v = (rows / 2 - j - 0.5) * sh
        for i in range(cols):
            u = (i - cols / 2 + 0.5) * sw
            ox = ccx + u - dx * 6
            oy = ccy + v * uy - dy * 6
            oz = ccz + v * uz - dz * 6
            cell = None
            # does the ray pass near the cat at all?
            mx, my, mz = to_model(ox, oy, oz)
            mdx, mdy, mdz = to_model(dx, dy, dz)
            px, py, pz = mx - bcx, my - bcy, mz - bcz
            b = px * mdx + py * mdy + pz * mdz
            c = px * px + py * py + pz * pz - cat.radius ** 2
            if b * b - c > 0:
                t = max(0.0, -b - math.sqrt(b * b - c))
                for _ in range(90):
                    x, y, z = mx + mdx * t, my + mdy * t, mz + mdz * t
                    d = cat.sdf(x, y, z)
                    if d < 0.002:
                        f = cat.feature(x, y, z)
                        if f:
                            cell = f
                        else:
                            e = 0.003
                            nx_ = cat.sdf(x + e, y, z) - cat.sdf(x - e, y, z)
                            ny_ = cat.sdf(x, y + e, z) - cat.sdf(x, y - e, z)
                            nz_ = cat.sdf(x, y, z + e) - cat.sdf(x, y, z - e)
                            nx_, ny_, nz_ = norm(nx_, ny_, nz_)
                            lam = max(0.0, nx_ * lx + ny_ * ly + nz_ * lz)
                            hx_, hy_, hz_ = norm(lx - mdx, ly - mdy, lz - mdz)
                            spec = max(0.0, nx_ * hx_ + ny_ * hy_ + nz_ * hz_) ** 24
                            rim = (1 - max(0.0, -(nx_ * mdx + ny_ * mdy + nz_ * mdz))) ** 3
                            val = 0.12 + 0.72 * lam + 0.35 * spec + 0.12 * rim
                            cell = ("body", min(1.0, val))
                        break
                    t += d * 0.85
                    if t > 14:
                        break
            if cell is None and dy < 0 and getattr(cat, "ground", True):
                # ground plane y = 0: soft shadow from the light
                t = -oy / dy
                gx, gz = ox + dx * t, oz + dz * t
                gx, gy, gz = to_model(gx, 0.0, gz)
                res, s = 1.0, 0.02
                for _ in range(40):
                    h = cat.sdf(gx + lx * s, gy + ly * s, gz + lz * s)
                    res = min(res, 6.0 * h / s)
                    if res < 0.02:
                        break
                    s += max(0.02, h)
                    if s > 3.0:
                        break
                dark = 1.0 - max(0.0, res)
                if dark > 0.25:
                    cell = ("shadow", dark)
            row.append(cell)
        grid.append(row)
    return grid


# ---------------------------------------------------------------- characters

RAMP = " .,:;~=+*#%@"


def to_text(grid, theme):
    """Return (body_lines, shadow_lines) for 'dark' (bright = dense) or 'light' (dark = dense)."""
    body, shadow = [], []
    n = len(RAMP) - 1
    for row in grid:
        b, s = [], []
        for cell in row:
            bc, sc = " ", " "
            if cell is None:
                pass
            elif cell[0] == "body":
                v = cell[1] if theme == "dark" else 1.0 - cell[1] * 0.78
                bc = RAMP[max(1, min(n, round(v * n)))]
            elif cell[0] == "eye":
                bc = " " if theme == "dark" else "@"
            elif cell[0] == "shut":
                bc = "-" if theme == "dark" else "="
            elif cell[0] == "shadow":
                sc = "." if cell[1] < 0.6 else ":"
            b.append(bc)
            s.append(sc)
        body.append("".join(b))
        shadow.append("".join(s))
    return body, shadow


if __name__ == "__main__":
    import sys
    pose = sys.argv[1] if len(sys.argv) > 1 else "walk"
    theme = sys.argv[2] if len(sys.argv) > 2 else "dark"
    cat = Cat(pose, 0.1)
    g = render(cat, 66, 26, 3.7, (0.05, 0.78 if pose == "walk" else 0.5, 0.0))
    b, s = to_text(g, theme)
    for lb, ls in zip(b, s):
        print("".join(cb if cb != " " else cs for cb, cs in zip(lb, ls)))
