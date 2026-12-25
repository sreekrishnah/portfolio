"""Round plaza: snowy Christmas tree, three-tier fountain, two benches, two topiaries and clipped hedges round the outside."""
import json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
from gate import block, lamp, preview

TREE, BENCH, POT = (0, 0, -3.75), (3.75, 0, -1.7), (3.55, 0, 2.3)
GREEN, SNOW, ORANGE = "#23813f", "#efe9ee", "#ee8a2c"
BLUE, SLATE, SLATE2 = "#90a0ee", "#575c86", "#7e7083"
LAYOUT = os.path.join(ROOT, "app", "village", "scene", "layout.json")


def drape(profile, color, wave=0.0, lobes=9, lump=0.02, seed=1, n=44):
    """Soft bulging tier of the tree; profile = [(radius, y)...] from the hem up, wave = how far the hem dips and rises."""
    rnd = random.Random(seed); ph = [rnd.random() * math.tau for _ in range(4)]; bm = bmesh.new(); rings = []
    for k, (rad, y) in enumerate(profile):
        f = max(0, 1 - k / 2); ring = []
        for i in range(n):
            a = i / n * math.tau; w = abs(math.sin(a * lobes / 2 + ph[0])) * 0.65 + math.sin(a * 5 + ph[1]) * 0.35
            q = rad * (1 + lump * math.sin(a * lobes + ph[2]) + lump * 0.7 * math.sin(a * 4 + ph[3])) + wave * 1.15 * f * (0.5 - w)
            ring.append(bm.verts.new(xyz((math.cos(a) * q, y + wave * f * (w - 0.5), math.sin(a) * q))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring in (rings[0], rings[-1]): bm.faces.new(ring)
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, 0, 1, True, "tier")


def tree():
    drape([(1.0, 0), (1.12, 0.05), (1.12, 0.16), (0.95, 0.3), (0.7, 0.4)], SNOW, seed=3)
    # tiers: green bulge, then the snow lying on it with a dripping hem
    drape([(0.85, 0.26), (1.16, 0.24), (1.36, 0.42), (1.38, 0.64), (1.24, 0.88), (0.98, 1.1), (0.7, 1.3)], GREEN, seed=5, lump=0.026)
    drape([(1.19, 1.0), (1.18, 1.04), (1.08, 1.14), (0.92, 1.24), (0.7, 1.4)], SNOW, 0.13, 9, seed=8)
    drape([(0.7, 1.14), (0.92, 1.12), (1.06, 1.3), (1.05, 1.5), (0.91, 1.72), (0.68, 1.93), (0.5, 2.08)], GREEN, seed=12, lump=0.026)
    drape([(0.87, 1.83), (0.86, 1.87), (0.78, 1.97), (0.64, 2.06), (0.5, 2.18)], SNOW, 0.12, 8, seed=14)
    drape([(0.46, 1.95), (0.62, 1.94), (0.73, 2.08), (0.72, 2.24), (0.62, 2.44), (0.46, 2.62), (0.3, 2.76)], GREEN, seed=17, lump=0.026)
    drape([(0.59, 2.54), (0.58, 2.58), (0.49, 2.74), (0.34, 2.98), (0.2, 3.2), (0.1, 3.32), (0.02, 3.35)], SNOW, 0.17, 6, seed=21)
    # baubles sit half sunk in the bulge; a garland swings between them
    for r, y, n, ph, size in ((1.33, 0.74, 8, 90, 0.12), (1.02, 1.52, 7, 90, 0.12), (0.69, 2.26, 5, 54, 0.1)):
        at = [ph + 360 * i / n for i in range(n)]
        for i, a in enumerate(at):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); yy = y + (0.07 if i % 2 else -0.05)
            ball(size, mat(ORANGE, 0, 0.35), (c * r, yy, s * r), sub=2)
            q = [math.radians(a + 360 / n * k / 8) for k in range(9)]; y2 = y + (0.07 if (i + 1) % n % 2 else -0.05)
            tube([(math.cos(t) * (r + 0.035), yy + (y2 - yy) * k / 8 - math.sin(k / 8 * math.pi) * 0.1, math.sin(t) * (r + 0.035)) for k, t in enumerate(q)], 0.022, "#e2a13c", n=4)


def star():
    """Puffy five-pointed star, pivot at its middle."""
    bm = bmesh.new(); f, b = [bm.verts.new(xyz((0, 0, z))) for z in (0.2, -0.2)]; rim = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.6 if i % 2 == 0 else 0.31
        rim.append([bm.verts.new(xyz((math.cos(a) * r, math.sin(a) * r, z))) for z in (0.075, -0.075)])
    for p, q in zip(rim, rim[1:] + rim[:1]): bm.faces.new((f, p[0], q[0])); bm.faces.new((b, q[1], p[1])); bm.faces.new((p[0], p[1], q[1], q[0]))
    lib._obj(bm, mat("#ffac1c", 0, 0.45), (0, 0, 0), (0, 0, 0), 0, 0.035, 2, False, "star")


def fountain():
    """Stone fountain in the exact centre. The water is live on the website: surfaces at WATER (radius, height)."""
    pale, mid, deep = "#d9c4c6", "#b7a3b4", "#7d7196"
    cyl(2.12, 2.2, 0.14, mid, n=48, bevel=0.04)
    lathe([(1.62, 0.12), (1.96, 0.12), (1.96, 0.24), (1.86, 0.3), (1.86, 0.5), (1.98, 0.56), (2.0, 0.66), (1.94, 0.72), (1.6, 0.72), (1.55, 0.66), (1.55, 0.2), (0, 0.18)], pale, n=48)
    for i in range(16):  # carved panels and joints round the basin
        with placed(ry=i / 16 * math.tau): box(0.5, 0.17, 0.05, deep, (0, 0.315, 1.855), bevel=0.02); box(0.035, 0.2, 0.06, mid, (0, 0.3, 1.865), bevel=0) if i % 2 else None
    lathe([(0.52, 0.18), (0.5, 0.34), (0.34, 0.42), (0.26, 0.6), (0.24, 1.0), (0.3, 1.16), (0.44, 1.22)], mid, n=24)
    lathe([(0.2, 1.18), (0.6, 1.24), (0.9, 1.4), (1.02, 1.54), (1.0, 1.61), (0.93, 1.6), (0.84, 1.5), (0, 1.42)], pale, n=36)
    lathe([(0.24, 1.42), (0.22, 1.56), (0.14, 1.66), (0.12, 1.98), (0.17, 2.08), (0.24, 2.12)], mid, n=20)
    lathe([(0.1, 2.1), (0.3, 2.14), (0.47, 2.26), (0.52, 2.35), (0.5, 2.4), (0.45, 2.38), (0.38, 2.3), (0, 2.26)], pale, n=28)
    lathe([(0.12, 2.26), (0.1, 2.42), (0.15, 2.5), (0.1, 2.6), (0, 2.66)], mid, n=16)
    for i in range(8):  # scalloped lips
        a = (i + 0.5) / 8 * math.tau; ball(0.085, pale, (math.cos(a) * 1.0, 1.575, math.sin(a) * 1.0), (1, 0.6, 1), sub=2)
    for i in range(6): a = i / 6 * math.tau; lamp((math.cos(a) * 1.15, 0.62, math.sin(a) * 1.15), 15, 0.12, "#a9d8ff")
    lamp((0, 1.95, 0.75), 40, 0.2, "#ffd9a8"); lamp((0, 1.95, -0.75), 40, 0.2, "#ffd9a8")
    for x, z in ((0, 2.9), (2.6, 0.9), (-2.6, 0.9), (0, -2.3)): lamp((x, 1.5, z), 110, 0.35, "#ffc98a")


def slat_bench():
    """Two broad back boards and a three-board seat on dark timber legs, facing +z."""
    for i in range(3): box(2.35, 0.13, 0.25, ("#c67840", "#b76a3a", "#c67840")[i], (0, 0.5, 0.34 - i * 0.265), bevel=0.045)
    for i in range(2): box(2.35 - i * 0.05, 0.31, 0.12, ("#b76a3a", "#c67840")[i], (0, 0.72 + i * 0.345, -0.4 - i * 0.1), (-0.27, 0, 0), bevel=0.045)
    for x in (-0.92, 0.92):
        box(0.15, 0.13, 0.78, "#5b3423", (x, 0.385, 0.04), bevel=0.03)
        for z, t in ((0.32, -0.12), (-0.24, 0.16)): box(0.17, 0.44, 0.17, "#5b3423", (x, 0, z - math.sin(t) * 0.4), (t, 0, 0), bevel=0.035)
        box(0.13, 1.0, 0.1, "#5b3423", (x, 0.45, -0.39), (-0.27, 0, 0), bevel=0.03)
        for y in (0.88, 1.23): ball(0.035, "#3c2a2a", (x, y, -0.33 - (y - 0.88) * 0.29), sub=1)


def topiary(seed=1):
    """Pointed clipped bush in a six-sided stone planter."""
    cyl(0.76, 0.7, 0.4, "#857288", n=6, r=(0, math.pi / 6, 0), bevel=0.06, smooth=False); cyl(0.77, 0.77, 0.09, "#c79a8c", (0, 0.36, 0), (0, math.pi / 6, 0), n=6, bevel=0.03, smooth=False)
    cyl(0.55, 0.55, 0.05, "#6b3a26", (0, 0.42, 0), n=16, bevel=0)
    leafy(0.5, (0, 0.98, 0), (1, 0.95, 1), seed); leafy(0.41, (0, 1.5, 0), (1, 1.25, 1), seed + 1)


def leafy(r, p, s, seed):
    o = ball(r, "#4f942d", p, s, sub=4, jitter=0.04, smooth=False, seed=seed)
    speckle(o, ("#61a433", "#428627"), seed)


def speckle(o, colors, seed):
    """Gives random facets a lighter or darker leaf tone."""
    rnd = random.Random(seed)
    for c in colors: o.data.materials.append(mat(c))
    for f in o.data.polygons: f.material_index = rnd.choice((0, 0, 1, 2) if f.normal.z < 0.5 else (0, 1, 1))


def sweep(R, a0, a1, w, y0, y1, color, cut=0.1, step=0.1, jitter=0.0, seed=1):
    """Bar with chamfered top edges following a circle round the plaza; angles in radians, 90 deg = towards the viewer."""
    rnd = random.Random(seed); h = y1 - y0
    outline = [(-w / 2, y0), (-w / 2, y1 - cut), (-w / 2 + cut, y1), (w / 2 - cut, y1), (w / 2, y1 - cut), (w / 2, y0)]; prof = []
    for (x, y), (x2, y2) in zip(outline, outline[1:]):
        m = max(1, round(math.hypot(x2 - x, y2 - y) / step)) if jitter else 1
        prof += [(x + (x2 - x) * i / m, y + (y2 - y) * i / m) for i in range(m)]
    prof.append(outline[-1]); n = max(3, round((a1 - a0) * R / step)); bm = bmesh.new(); j = lambda: (rnd.random() - 0.5) * 2 * jitter
    rows = [[bm.verts.new(xyz((math.cos(a) * (R + x + j()) + j(), y + j(), math.sin(a) * (R + x + j()) + j()))) for x, y in prof] for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
    for p, q in zip(rows, rows[1:]):
        for i in range(len(prof) - 1): bm.faces.new((p[i], q[i], q[i + 1], p[i + 1]))
        bm.faces.new((p[-1], q[-1], q[0], p[0]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, 0 if jitter else 0.03, 2, False, "hedge")


def hedge_plan(layout):
    """[(radius, start, end)]: eight equal hedges, one in the middle of every gap between two roads."""
    R = layout["bed"]; return [(R, a - 1.25 / R, a + 1.25 / R) for a in layout["beds"]]


def hedges():
    for k, (R, s, e) in enumerate(hedge_plan(json.load(open(LAYOUT)))):
        sweep(R, s, e, 0.86, -0.4, 0.15, "#b3a0b4", cut=0.05, step=0.25)
        s, e = s + 0.08 / R, e - 0.08 / R; n = max(1, round((e - s) * R / 1.1)); g = 0.03 / R
        for i in range(n): speckle(sweep(R, s + (e - s) * i / n + g, s + (e - s) * (i + 1) / n - g, 0.62, 0.1, 0.84, "#4d8b2c", step=0.085, jitter=0.014, seed=k * 9 + i), ("#5f9a33", "#3f7c26"), k * 9 + i)


def build():
    with placed(TREE): tree()
    fountain()
    for s in (-1, 1):
        with placed((s * BENCH[0], 0, BENCH[2]), -s * math.radians(64)): slat_bench()
        with placed((s * POT[0], 0, POT[2])): topiary(3 + s)
    lamp((0, 4.0, TREE[2] + 0.7), 45, 0.2)  # shine of the star on the snow
    hedges()


PARTS = [dict(name="tree_star", build=star, at=(0, 3.76, TREE[2]), ry=0.0)]
WATER = [(1.56, 0.56), (0.88, 1.53), (0.42, 2.33)]
ANCHORS = {"fountain": (0, 0, 0)}

if __name__ == "__main__":
    plan = json.load(open(LAYOUT)); plan_h = hedge_plan(plan); p = plan["plaza"]
    for r in plan["roads"].values():  # every hedge corner stays 1 m off every road
        a, b = [Vector((q[0] - p["x"], q[1] - p["z"])) for q in (r["a"], r["b"])]; d = (b - a).normalized()
        for R, s, e in plan_h:
            for t in (s, e):
                for q in (R - 0.43, R + 0.43): v = Vector((math.cos(t) * q, math.sin(t) * q)); assert (v - a).dot(d) < 0 or abs((v - a).cross(d)) > r["w"] / 2 + 0.97, "hedge too close to a road"
    print("hedges", [(round(R, 2), round(math.degrees(s)), round((e - s) * R, 2)) for R, s, e in plan_h])
    def setting():  # stand-ins for ground.py
        cyl(p["r"], p["r"], 0.03, "paving", n=64, bevel=0); box(60, 0.012, 60, "lawn", bevel=0)
        for r in plan["roads"].values():
            a, b = r["a"], r["b"]; box(r["w"], 0.024, math.hypot(b[0] - a[0], b[1] - a[1]), "paving", ((a[0] + b[0]) / 2 - p["x"], 0, (a[1] + b[1]) / 2 - p["z"]), (0, math.atan2(b[0] - a[0], b[1] - a[1]), 0), bevel=0)
    preview("plaza", build, PARTS, "plaza.png", (0, 0, 0.3), 12.94, 40, [int(a) for a in sys.argv[1:]] or (90, 180, 270), refsize=(720, 613), extra=setting)
