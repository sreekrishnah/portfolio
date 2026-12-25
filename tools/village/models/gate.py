"""Welcome arch: two stepped stone piers carrying a curved navy sign, iron lanterns in front, swallow-tail banners inside."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

STONE, CAP, TRIM, NECK, NAVY, CREAM, CORAL, IRON = "#d2b092", "#efe7ec", "#c8a89c", "#9c8182", "#1c2a4c", "#f4dcc2", "#ef9f84", "#463b44"
BX, BY, BZ = 2.55, 4.48, 0.2                                   # banner pivot
top = lambda x: 8.65 - 0.9 * (x / 3.5) ** 2           # upper edge of the sign
low = lambda x: 5.3 - 0.75 * (x / 3.3) ** 2          # lower edge


def lamp(p, power, rad=0.2, color="#ffa650"):
    """light() that keeps its place inside placed()."""
    o = light(p, power, color, rad); o.matrix_world = Matrix.Translation(o.location)


def block(w, h, d, color, p, tw=None, td=None, bevel=0.06, seg=2):
    """Box whose top may have its own width and depth (flared masonry)."""
    bm = bmesh.new(); tw = tw or w; td = td or d
    v = [bm.verts.new(xyz((sx * a / 2, y, sz * b / 2))) for y, a, b in ((0, w, d), (h, tw, td)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    return lib._obj(bm, color, p, (0, 0, 0), 0, bevel, seg, False, "block")


def bar(hi, lo, x, depth, color, bevel=0.05, n=20):
    """Curved beam between two height functions, from -x to x."""
    xs = [-x + 2 * x * i / n for i in range(n + 1)]
    return prism([(q, lo(q)) for q in xs] + [(q, hi(q)) for q in reversed(xs)], depth, color, bevel=bevel)


def arched_text(s, size, y, color, z, ry, spacing, R=7.6):
    """Lettering bent along the sign; y = height of its middle at the centre."""
    with placed((0, y, z), ry):
        o = text(s, size, color, depth=0.05, spacing=spacing, glow=0.85)
        for v in o.data.vertices:
            a, r = v.co.x / R, R + v.co.y
            v.co.x, v.co.y = math.sin(a) * r, math.cos(a) * r - R


def panes(rb, rt, y, h, n=6):
    """Six-sided glass, wider at the top, with a hotter middle on every pane and slim bars on the corners."""
    pt = lambda i, k, t, out=0.0: xyz((sum(w * (math.cos(j / n * math.tau)) for j, w in ((i, 1 - k), (i + 1, k))) * (rb + (rt - rb) * t + out), y + h * t,
                                      sum(w * (math.sin(j / n * math.tau)) for j, w in ((i, 1 - k), (i + 1, k))) * (rb + (rt - rb) * t + out)))
    for inset, out, c in ((0, 0, "#ffab33"), (0.2, 0.014, "#fff2b8")):
        bm = bmesh.new()
        for i in range(n): bm.faces.new([bm.verts.new(pt(i, k, t, out)) for k, t in ((inset, inset * 0.6), (inset, 1 - inset * 0.6), (1 - inset, 1 - inset * 0.6), (1 - inset, inset * 0.6))])
        lib._obj(bm, c, (0, 0, 0), (0, 0, 0), 1.0, 0, 1, False, "glass")
    for i in range(n): a = i / n * math.tau; c, s = math.cos(a), math.sin(a); tube([(c * rb, y, s * rb), (c * rt, y + h, s * rt)], 0.026, "#7a4a30", n=4)


def lantern(s):
    """Stout street lantern, 4.7 m, standing on its plinth."""
    block(0.8, 0.5, 0.72, IRON, (0, 0, 0), 0.74, 0.66, bevel=0.1, seg=3)
    cyl(0.27, 0.31, 0.16, IRON, (0, 0.48, 0), n=14, bevel=0.05); cyl(0.17, 0.235, 1.85, IRON, (0, 0.6, 0), n=14)
    lathe([(0, 2.4), (0.2, 2.4), (0.22, 2.5), (0.16, 2.56), (0.2, 2.64), (0.38, 2.75), (0.42, 2.84), (0.39, 2.92), (0, 2.92)], IRON, n=16)
    panes(0.33, 0.42, 2.9, 1.06)
    cyl(0.18, 0.55, 0.42, "#6b5049", (0, 3.98, 0), n=8, bevel=0.03); cyl(0.53, 0.47, 0.06, IRON, (0, 3.93, 0), n=8, bevel=0.02)
    cyl(0.12, 0.17, 0.16, IRON, (0, 4.39, 0), n=12, bevel=0.03); ball(0.17, IRON, (0, 4.68, 0), sub=2)
    lamp((0, 3.3, 0.75), 330); lamp((-s * 0.52, 3.2, 0.08), 85, color="#ffb45c"); lamp((s * 0.4, 2.7, 0.3), 26)  # soft pools on the wall behind


def pier(s):
    """One support; s = -1 left, 1 right."""
    x = s * 4.06
    # outer lower shoulder: slab, step, battered shaft, neck, cap
    ox = s * 5.38
    block(1.62, 0.32, 2.1, STONE, (ox, 0, 0), 1.58, 2.04); block(1.52, 0.66, 1.9, STONE, (ox, 0.3, 0), 1.48, 1.8)
    block(1.42, 2.72, 1.66, STONE, (ox, 0.93, 0), 1.12, 0.96); block(1.1, 0.5, 0.9, NECK, (ox, 3.6, 0)); block(1.36, 0.52, 1.16, CAP, (ox, 4.08, 0), bevel=0.08, seg=3)
    # inner pier
    block(1.76, 0.95, 1.3, STONE, (x, 0, 0), 1.68, 1.2); block(1.56, 4.0, 1.04, STONE, (x, 0.9, 0), 1.5, 0.98)
    block(1.68, 0.42, 1.14, TRIM, (x, 4.84, 0)); block(1.14, 1.05, 0.88, STONE, (x - s * -0.24, 5.2, 0)); block(1.4, 0.54, 1.12, CAP, (x + s * 0.24, 6.2, 0), bevel=0.08, seg=3)
    # shoulder that takes the sign
    block(0.72, 1.12, 0.74, STONE, (s * 3.46, 5.2, 0)); block(0.86, 0.3, 0.86, TRIM, (s * 3.38, 6.28, 0)); block(0.7, 0.07, 0.72, CAP, (s * 3.42, 6.56, 0), bevel=0.03)
    # lantern on its plinth
    block(1.58, 0.9, 0.86, STONE, (x, 0, 0.98), 1.54, 0.82, bevel=0.07)
    with placed((x, 0.9, 0.98)): lantern(s)
    # back: framed niche with a wall lamp
    for w, h, y, dx in ((1.0, 0.12, 1.3, 0), (1.0, 0.12, 4.2, 0), (0.12, 2.8, 1.41, -0.44), (0.12, 2.8, 1.41, 0.44)): box(w, h, 0.12, TRIM, (x + dx, y, -0.52), bevel=0.03)
    box(0.24, 0.4, 0.1, IRON, (x, 2.75, -0.54), bevel=0.03); tube([(x, 2.95, -0.56), (x, 2.98, -0.8), (x, 3.1, -0.86)], 0.035, IRON, n=6)
    cyl(0.17, 0.11, 0.4, "#ffc65a", (x, 3.12, -0.86), n=6, bevel=0, glow=1.0, smooth=False); cyl(0.03, 0.24, 0.2, IRON, (x, 3.52, -0.86), n=6, bevel=0, smooth=False); cyl(0.13, 0.08, 0.08, IRON, (x, 3.06, -0.86), n=6, bevel=0)
    lamp((x, 3.25, -1.25), 130)
    # banner rod
    tube([(s * 3.4, BY, BZ), (s * 1.86, BY, BZ)], 0.045, IRON, n=8); ball(0.095, "#7a4a30", (s * 1.83, BY, BZ), sub=2); cyl(0.09, 0.09, 0.05, IRON, (s * 3.24, BY, BZ), (0, 0, math.pi / 2), n=10, bevel=0)


def build():
    for s in (-1, 1): pier(s)
    bar(lambda x: top(x) - 0.1, lambda x: low(x) + 0.1, 3.3, 0.36, NAVY, bevel=0)
    bar(top, lambda x: top(x) - 0.2, 3.5, 0.6, CAP, bevel=0.07)
    bar(lambda x: top(x) - 0.18, lambda x: top(x) - 0.42, 3.44, 0.54, STONE, bevel=0.03)
    bar(lambda x: low(x) + 0.5, low, 3.36, 0.56, TRIM, bevel=0.06)
    for s in (-1, 1): block(0.3, 0.98, 0.5, STONE, (s * 3.29, 6.5, 0))
    for z, ry, small, big, size in ((0.18, 0, "WELCOME TO THE", "VILLAGE", 1.2), (-0.18, math.pi, "THANKS FOR", "VISITING", 1.12)):
        arched_text(small, 0.6, 7.6, CREAM, z, ry, 1.0); arched_text(big, size, 6.65, CORAL, z, ry, 1.08)
        k = 1 if z > 0 else -1
        for i in range(5): x = -2.4 + i * 1.2; ball(0.05, NECK, (x, low(x) + 0.25, k * 0.28), (1, 1, 0.6), sub=1)


def banner():
    """Swallow-tail cloth hanging from the origin, 1.2 x 4.1 m, gold hem and laurel on both sides."""
    W, L, cut, hem = 0.6, 4.1, 0.8, 0.09; gold = "#f3b04a"
    xs = [-W, -W + hem, *[(-W + hem) * (1 - i / 4) for i in range(1, 8)], W - hem, W]; N = 14
    bm = bmesh.new(); grids = []
    def y(x, j):  # rows bend gradually into the notch; the last one is the hem
        t = (j / (N - 1)) if j < N else 1; full = L - cut * (1 - abs(x) / W)
        return -(full - 0.13) * t if j < N else -full
    for z in (0.012, -0.012): grids.append([[bm.verts.new(xyz((x, y(x, j), z))) for x in xs] for j in range(N + 1)])
    f, b = grids; n = len(xs) - 1
    for g in grids:
        for j in range(N):
            for i in range(n): bm.faces.new((g[j][i], g[j + 1][i], g[j + 1][i + 1], g[j][i + 1])).material_index = int(i in (0, n - 1) or j == N - 1)
    rim = [(0, i) for i in range(n)] + [(j, n) for j in range(N)] + [(N, i) for i in range(n, 0, -1)] + [(j, 0) for j in range(N, 0, -1)]
    for (j, i), (q, p) in zip(rim, rim[1:] + rim[:1]): bm.faces.new((f[j][i], b[j][i], b[q][p], f[q][p])).material_index = 1
    lib._obj(bm, "#c62f2b", (0, 0, 0), (0, 0, 0), 0, 0, 1, False, "cloth").data.materials.append(mat(gold))
    leaf = [(0, -0.15), (0.045, -0.06), (0.058, 0.03), (0.035, 0.1), (0, 0.15), (-0.035, 0.1), (-0.058, 0.03), (-0.045, -0.06)]
    for z in (0.022, -0.022):
        prism([(q * 1.2, w * 1.15) for q, w in leaf], 0.024, gold, (0, -1.08, z), bevel=0)
        for s in (-1, 1):
            for a, k in ((40, 0.8), (10, 0.95), (-21, 1.05), (-54, 1.15)):  # leaves up each side of the wreath
                r = math.radians(a); prism([(q * 1.3, w * k) for q, w in leaf], 0.024, gold, (s * math.cos(r) * 0.3, -1.68 + math.sin(r) * 0.42, z), (0, 0, s * (r - 0.4)), bevel=0)
        prism([(-0.1, -0.1), (0, -0.05), (0.1, -0.1), (0.035, 0.05), (-0.035, 0.05)], 0.024, gold, (0, -2.12, z), bevel=0)


PARTS = [dict(name="banner_left", build=banner, at=(-BX, BY - 0.03, BZ), ry=0.0), dict(name="banner_right", build=banner, at=(BX, BY - 0.03, BZ), ry=0.0)]
ANCHORS = {"gate_lantern_left": (-4.06, 4.3, 0.98), "gate_lantern_right": (4.06, 4.3, 0.98)}


def preview(name, build, parts, crop, target, width, pitch=40, yaws=(90, 180, 270), size=(640, 480), extra=None, refsize=None):
    """Renders the model beside its reference crop, then the other sides."""
    reset(); build()
    for q in parts:
        with placed(q["at"], q["ry"]): q["build"]()
    print(name, "tris", tris()); 
    if extra: extra()
    crops = os.path.join(WORK, "..", "crops")
    r = bpy.context.scene.render; r.use_border = r.use_crop_to_border = True; K = 5  # the site's lens is far away: shoot wide, keep the middle
    r.border_min_x = r.border_min_y = 0.5 - 0.5 / K; r.border_max_x = r.border_max_y = 0.5 + 0.5 / K
    f = lambda y: os.path.join(WORK, f"{name}_{y}.png")
    shoot(f(0), target, width * K, 0, pitch, [K * i for i in refsize or size]); print(sheet(os.path.join(crops, crop), [f(0)], os.path.join(WORK, f"{name}_sheet.png"), 700))
    if yaws:
        for y in yaws: shoot(f(y), target, width * 1.1 * K, y, 30, [K * i for i in size])
        print(sheet(f(yaws[0]), [f(y) for y in yaws[1:]], os.path.join(WORK, f"{name}_sides.png"), 420))


if __name__ == "__main__":
    def setting(): box(70, 0.02, 60, "lawn", bevel=0); box(5.2, 0.04, 50, "paving", bevel=0)
    # the gate sits low in the picture, so its line of sight there is about 48 degrees
    if sys.argv[1:] == ["close"]:  # details
        reset(); build(); setting()
        for q in PARTS:
            with placed(q["at"]): q["build"]()
        shoot(os.path.join(WORK, "gate_close.png"), (-3.7, 3.2, 0.5), 5.2, 0, 40, (640, 640)); sys.exit()
    preview("gate", build, PARTS, "gate.png", (0, 3.55, 0), 12.95, 48, [int(a) for a in sys.argv[1:]] or (90, 180, 270), refsize=(720, 486), extra=setting)
