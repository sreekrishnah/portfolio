"""Certifications: neoclassical academy with a rolled diploma on its roof."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from experience import *                         # toolkit plus lamp, shaded, tray, win, bush, preview

AT, RY = (0.4, 0, -0.65), math.radians(-39.5)    # building centre and turn on the pad: the steps face the road
W, D, H = 6.0, 5.3, 2.75
FRONT, SIDE, STONE, STONE_LO = "#83697c", "#5f5484", "#ecd4d2", "#d6bbbd"
PANE, COPING, FLOOR = "#dfa06e", "#fff6fb", "#eedcea"


def wide_window(p, ry):
    """Pair of two-by-two windows under one frame."""
    with placed(p, ry):
        for s in (-1, 1): win(1.12, 1.1, (s * 0.65, 0, 0), frame=PANE, t=0.09, mull=0.06, sill=None, power=14, seed=s + 2)
        box(2.75, 0.14, 0.28, PANE, (0, -0.22, 0.09), bevel=0.04)


def academy():
    f, q = D / 2, math.pi / 2
    shaded(box(W, H, D, FRONT, bevel=0.05), SIDE, (1, 0, 0))
    box(W + 0.12, 0.14, D + 0.12, "#6b5d80", bevel=0.04)
    box(1.6, 0.34, 0.55, "#dfbfb4", (-W / 2 + 0.5, 0, f + 0.22), bevel=0.07)                          # low ledge left of the steps
    # cornice: necking, moulding, fascia, coping with the snowy roof sunk inside
    box(W + 0.22, 0.14, D + 0.22, STONE_LO, (0, H - 0.12, 0), bevel=0.04)
    box(W + 0.62, 0.24, D + 0.62, STONE, (0, H + 0.01, 0), bevel=0.06)
    box(W + 0.44, 0.24, D + 0.44, STONE_LO, (0, H + 0.24, 0), bevel=0.03)
    tray(W + 0.66, 0.3, D + 0.66, 0.46, 0.2, STONE, FLOOR, (0, H + 0.46, 0), top=COPING, bevel=0.05)
    # steps and portico
    for i, (w, z) in enumerate(((3.45, 1.62), (2.95, 1.2))): box(w, 0.22, z, "#e8c7b2", (0, i * 0.215, f + z / 2 - 0.02), bevel=0.06, seg=3)
    for x in (-1.02, 1.02):
        with placed((x, 0.435, f + 0.68)):
            box(0.76, 0.17, 0.76, STONE, bevel=0.05); box(0.64, 0.1, 0.64, STONE, (0, 0.16, 0), bevel=0.04)
            box(0.5, 1.75, 0.5, "#efcdb8", (0, 0.24, 0), bevel=0.05)
            box(0.6, 0.1, 0.6, STONE, (0, 1.95, 0), bevel=0.03); box(0.72, 0.14, 0.72, STONE, (0, 2.04, 0), bevel=0.04)
        box(0.42, 2.2, 0.14, "#b79aa0", (x, 0.45, f + 0.04), bevel=0.03)
    y = 2.62
    box(2.84, 0.42, 1.1, STONE, (0, y, f + 0.55), bevel=0.05); box(2.96, 0.1, 1.18, "#f4e0de", (0, y + 0.38, f + 0.57), bevel=0.035)
    prism([(-1.3, 0), (1.3, 0), (0, 0.84)], 1.0, "#b08378", (0, y + 0.46, f + 0.6), bevel=0)
    s = math.atan2(0.92, 1.5); l = math.hypot(0.92, 1.5) - 0.06
    for k in (-1, 1): box(l, 0.15, 1.2, COPING, (k * 0.71, y + 0.86, f + 0.54), (0, 0, -k * s), bevel=0.045)
    # double door
    box(1.42, 2.16, 0.16, "#4d3236", (0, 0.42, f + 0.01), bevel=0.03)
    for k in (-1, 1):
        box(0.6, 1.98, 0.08, "#6a4139", (k * 0.31, 0.47, f + 0.08), bevel=0.025)
        for yy, h in ((0.62, 0.62), (1.42, 0.86)): box(0.4, h, 0.03, "#573530", (k * 0.31, yy, f + 0.125), bevel=0.012, seg=1)
        ball(0.06, "gold", (k * 0.09, 1.34, f + 0.17), sub=1)
    # windows
    for x in (-2.38, 2.28): win(0.88, 1.12, (x, 0.98, f), frame=PANE, sill=PANE, power=24, seed=int(x))
    wide_window((W / 2, 1.05, -0.1), q); wide_window((-W / 2, 1.05, -0.1), -q)
    with placed((0, 0, -f), math.pi):
        for x in (-2.1, 2.1): win(1.0, 1.12, (x, 1.0, 0), frame=PANE, sill=PANE, power=14, seed=int(x) + 4)
        box(1.3, 2.05, 0.14, STONE_LO, (0, 0.15, 0.01), bevel=0.03); box(1.0, 1.9, 0.08, "#84503f", (0, 0.15, 0.08), bevel=0.025); ball(0.055, "gold", (0.36, 1.05, 0.15), sub=1)
        for yy, h in ((0.32, 0.6), (1.1, 0.78)): box(0.7, h, 0.03, "#6c3f34", (0, yy, 0.125), bevel=0.012, seg=1)
        box(1.7, 0.15, 0.7, "#cbb5bd", (0, 0, 0.34), bevel=0.045); box(1.6, 0.12, 0.6, STONE, (0, 2.3, 0.28), bevel=0.04); lamp((0, 1.9, 0.6), 22)
        for x in (-1.25, 2.82): tube([(x, 0.08, 0.09), (x, H - 0.1, 0.09)], 0.06, "#8d7b98"); [box(0.2, 0.07, 0.14, "#6b5d80", (x, yy, 0.05), bevel=0.015) for yy in (0.5, 2.1)]
    lamp((0, 1.75, f + 1.5), 60, rad=0.4); lamp((0.3, 1.3, f + 3.0), 42, rad=0.7)


def diploma():
    """Rolled paper with flared ends, spiral, and a red ribbon. Axis along x, resting on y = 0."""
    paper, L = "#fff3f6", 3.9
    rad = lambda t: 0.6 + (0.95 if t < 0 else 0.9) * abs(t) ** 1.7 * 0.36                      # t = -1..1 along the roll
    turned = dict(p=(0, 0.92, 0), r=(0, 0, -math.pi / 2))                                       # lathe axis y -> x
    ts = [i / 10 - 1 for i in range(21)]
    ends = lambda s: [(rad(s) - 0.012, s * (L / 2 + 0.03)), (rad(s) - 0.06, s * (L / 2 + 0.03)), (rad(s) - 0.08, s * L / 2), (rad(s) - 0.085, s * (L / 2 - 0.16)), (0, s * (L / 2 - 0.16))]
    lathe(ends(-1)[::-1] + [(rad(t), t * L / 2) for t in ts] + ends(1), paper, n=36, **turned)
    for s in (-1, 1):                                                                           # the rolled edge, a spiral strip over a dark core
        R = rad(s) - 0.1; bm = bmesh.new(); n, turns = 48, 2.0; rows = []
        cyl(R + 0.01, R + 0.01, 0.01, "#62506a", (s * (L / 2 - 0.15), 0.92, 0), (0, 0, -s * math.pi / 2), n=28, bevel=0)
        for i in range(n + 1):
            a, r = s * i / n * turns * math.tau + 0.6, R - (R - 0.13) * i / n
            rows.append([bm.verts.new(xyz((s * x, math.sin(a) * k, math.cos(a) * k))) for x, k in ((L / 2 - 0.15, r), (L / 2 - 0.015, r), (L / 2 - 0.015, r - 0.095), (L / 2 - 0.15, r - 0.095))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        for e in (rows[0], rows[-1]): bm.faces.new(e)
        from_obj(bm, "#eddde6", (0, 0.92, 0))
    band = [i / 5 * 0.17 for i in range(-5, 6)]
    lathe([(rad(-0.17), -0.17 * L / 2)] + [(rad(t) + 0.035, t * L / 2) for t in band] + [(rad(0.17), 0.17 * L / 2)], "#dc2a30", n=36, **turned)
    # two tails: down the front of the roll, then flat on the snow
    for x0, dx, reach, up in ((-0.08, -0.56, 1.42, 0.0), (0.04, 0.02, 1.6, 0.045)):
        path = [(0.72, 0.6), (0.45, 0.69), (0.2, 0.78), (0.07, 0.95), (0.045, 1.2), (0.05, reach)]; w = 0.26; bm = bmesh.new(); rows = []
        for i, (y, z) in enumerate(path):
            x = x0 + dx * max(0, (z - 0.62) / (reach - 0.62)); last = i == len(path) - 1
            rows.append([bm.verts.new(xyz((x + k * w, y + up, z + up - (0.2 if last and k == 0 else 0)))) for k in (-1, 0, 1)])
        for a, b in zip(rows, rows[1:]):
            for j in (0, 1): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        o = from_obj(bm, "#d9282f", (0, 0, 0)); m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = 0.035; m.offset = 0


def from_obj(bm, color, p):
    """Mesh object from a hand-made bmesh in website axes."""
    me = bpy.data.meshes.new("shape"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("shape", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(color)); o.matrix_world = Matrix.Translation(xyz(p))
    for f in me.polygons: f.use_smooth = True
    return o


def little_pine(p, h=2.0, seed=0):
    """Small dark conifer in a planter, no snow."""
    with placed(p, seed * 0.7, h / 2.0):
        cyl(0.36, 0.3, 0.36, "#4f4150", n=8, bevel=0.04, smooth=False); cyl(0.3, 0.3, 0.03, "#3c2f36", (0, 0.35, 0), n=8, bevel=0); cyl(0.09, 0.11, 0.3, "wood_dark", (0, 0.34, 0), n=7, bevel=0)
        for i, (r, y, t) in enumerate(((0.62, 0.56, 0.62), (0.5, 0.93, 0.6), (0.34, 1.3, 0.7))):
            n = 9; pts = [(math.cos(a / n * math.tau) * r * (1 + 0.1 * (-1) ** a), math.sin(a / n * math.tau) * r * (1 + 0.1 * (-1) ** a)) for a in range(n)]
            bm = bmesh.new(); top = bm.verts.new(xyz((0, y + t, 0))); low = bm.verts.new(xyz((0, y + 0.1, 0))); ring = [bm.verts.new(xyz((x, y + 0.05 * (k % 2), z))) for k, (x, z) in enumerate(pts)]
            for k in range(n): bm.faces.new((ring[k], ring[(k + 1) % n], top)); bm.faces.new((ring[(k + 1) % n], ring[k], low))
            o = from_obj(bm, "#3c7450" if i % 2 else "#33664a", (0, 0, 0))
            for f in o.data.polygons: f.use_smooth = False




def pole(p, h=3.4):
    """Flag pole; the website hangs the cloth on ANCHORS['flag_cert']."""
    with placed(p):
        cyl(0.24, 0.3, 0.16, "#4a3a44", n=14, bevel=0.04); cyl(0.13, 0.2, 0.16, "#5d4a50", (0, 0.14, 0), n=12, bevel=0.03)
        cyl(0.06, 0.075, h - 0.3, "#5a4248", (0, 0.28, 0), n=10, bevel=0.01); ball(0.11, "gold", (0, h + 0.02, 0), sub=2)


POLE = (-3.9, 0, -3.6)


def build():
    with placed(AT, RY):
        academy()
        with placed((0.25, H + 0.565, -0.75), math.radians(0)): diploma()
    pole(POLE)
    rim_fence(6.44, 13.7, 1.9, 68)
    for a in (-36, 63): x, z = arc(5.6, a, a + 1)[0]; little_pine((x, 0, z), 1.9, a)   # one at each side of the footpath
    with placed(AT, RY):
        for x in (-2.4, 2.4):                                                          # planters at both sides of the steps
            with placed((x, 0, D / 2 + 1.15)): box(0.66, 0.42, 0.66, "#a9604e", bevel=0.05, taper=1.08); box(0.52, 0.04, 0.52, "#4a332f", (0, 0.41, 0), bevel=0); bush((0, 0.36, 0), 0.95, 4, "#3f9a4c")


PARTS = []
ANCHORS = dict(flag_cert=(POLE[0], 3.3, POLE[2]))


if __name__ == "__main__":
    views = [v if v == "ref" else int(v) for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else ["ref", 0, 90, 180, 270]
    preview("certifications", build, PARTS, "academy.png", (0, 1.9, 0), 13.8, (640, 420), -11.5, 36, "", views)
