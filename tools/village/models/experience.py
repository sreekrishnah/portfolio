"""Experience: violet office tower with wing, entrance pavilion, generator, crate and box truck."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
from props import arc, rim_fence

AT, RY = (0.1, 0, -1.7), math.radians(39)       # tower centre and turn on the pad
W, D, H = 4.1, 3.8, 8.55                        # tower body
FRONT, SIDE, BAND, BAND_HI = "#81739f", "#43467f", "#6d67ab", "#9391cc"
FRAME, LEDGE, DARK = "#8a6f8c", "#756ba6", "#2b2a4c"


def lamp(p, power, color="#ffa650", rad=0.25):
    """lib.light() with its matrix set at once, so an enclosing placed() moves it correctly."""
    o = light(p, power, color, rad); o.matrix_world = Matrix.Translation(xyz(p)); return o


def shaded(o, color, side=(-1, 0, 0)):
    """Second wall colour on the faces that look towards `side`."""
    o.data.materials.append(mat(color)); n = xyz(side)
    for f in o.data.polygons:
        if f.normal.dot(n) > 0.7: f.material_index = 1
    return o


def tray(w, h, d, rim, deep, color, floor, p=(0, 0, 0), r=(0, 0, 0), top=None, bevel=0.06, seg=2):
    """Roof slab with a raised rim round a sunken floor."""
    o = box(w, h, d, color, p, r, bevel=bevel, seg=seg, name="roof"); bm = bmesh.new(); bm.from_mesh(o.data)
    f = max(bm.faces, key=lambda f: f.calc_center_median().z)
    ring = bmesh.ops.inset_region(bm, faces=[f], thickness=rim)["faces"]
    wall = bmesh.ops.inset_region(bm, faces=[f], thickness=0.03)["faces"]
    for v in f.verts: v.co.z -= deep
    for g in ring: g.material_index = 1
    for g in wall: g.material_index = 0
    f.material_index = 2
    for g in bm.faces: g.smooth = True
    bm.to_mesh(o.data); bm.free()
    for c in (top or color, floor): o.data.materials.append(mat(c))
    return o


def win(w, h, p, ry=0.0, cols=2, rows=2, frame=FRAME, t=0.1, mull=0.06, sill=LEDGE, power=45, split=0.5, seed=0, ly=0.35):
    """Lit window: warm panes with soft streaks behind a chunky frame. p = middle of the glass' bottom edge on the wall."""
    with placed(p, ry):
        for sx in (-1, 1): box(t, h + 2 * t, 0.16, frame, (sx * (w + t) / 2, -t, 0.02), bevel=0.025, seg=1)
        for y in (-t, h): box(w, t, 0.15, frame, (0, y, 0.02), bevel=0.025, seg=1)
        cw = w / cols; ys = [0, h] if rows == 1 else [0, h * split, h] if rows == 2 else [h * i / rows for i in range(rows + 1)]
        for r in range(rows):
            low = r == 0 and rows > 1; y, rh = ys[r], ys[r + 1] - ys[r]
            for c in range(cols):
                x = -w / 2 + cw * (c + 0.5); k = (seed + c * 3 + r * 5) % 7 / 7
                box(cw, rh, 0.02, "#f5a63c" if low else "#fbc655", (x, y, 0.0), bevel=0, glow=1.0)
                box(cw * 0.78, rh * 0.82, 0.008, "#fdb748" if low else "#ffd970", (x, y + rh * 0.09, 0.014), bevel=0, glow=1.0)
                for q, l in ((0.3 * k - 0.28, 0.12 + 0.08 * k), (0.1 + 0.2 * k, 0.07)): box(cw * l, rh * 0.76, 0.006, "#ffc261" if low else "#ffe594", (x + cw * q, y + rh * 0.12, 0.022), bevel=0, glow=1.0)
        for i in range(1, cols): box(mull, h, 0.07, frame, (-w / 2 + cw * i, 0, 0.04), bevel=0)
        for y in ys[1:-1]: box(w, mull, 0.066, frame, (0, y - mull / 2, 0.04), bevel=0)
        if sill: box(w + 2 * t + 0.18, 0.13, 0.26, sill, (0, -t - 0.13, 0.09), bevel=0.04)
        if power: lamp((0, h * ly, 0.55), power)


def bush(p, s=1.0, seed=1, color="leaf"):
    """Lumpy little shrub."""
    for i, (x, y, z, r) in enumerate(((0, .3, 0, .34), (.27, .22, .1, .24), (-.25, .24, .08, .26), (.03, .56, -.03, .24), (-.08, .24, .25, .22))):
        ball(r * s, color if i % 2 else "#3f8a4a", (p[0] + x * s, p[1] + y * s, p[2] + z * s), (1, .9, 1), sub=1, jitter=0.1, smooth=False, seed=seed + i)


def tower():
    a = -W / 2
    shaded(box(W, H, D, FRONT, bevel=0.07), SIDE)
    shaded(box(W + 0.16, 0.24, D + 0.16, "#665c8e", bevel=0.05), "#3a3b70")
    for x in (-1, 1):                                                           # corner strips framing the window bay
        box(0.44, H - 0.3, 0.07, "#8a7ba8", (x * (W / 2 - 0.27), 0.25, D / 2 + 0.02), bevel=0.025)
    # roof: stepped cornice, rim and sunken pale floor
    box(W + 0.2, 0.18, D + 0.2, "#5a5592", (0, H - 0.16, 0), bevel=0.05)
    shaded(tray(W + 0.5, 0.72, D + 0.5, 0.36, 0.3, BAND, "#cdc6ee", (0, H, 0), top=BAND_HI, bevel=0.07), "#5c60b0")
    y = H + 0.42
    shaded(box(1.75, 0.2, 1.5, "#3f4a7e", (0.05, y, 0), bevel=0.05), "#35406f")
    box(1.3, 0.12, 1.05, "#33406c", (0.05, y + 0.2, 0), bevel=0.04)
    box(0.5, 0.3, 0.6, "#8f8cc0", (1.45, y, -1.2), bevel=0.05); cyl(0.09, 0.09, 0.5, "#5b5a92", (-1.4, y, -1.3), n=10)
    # ribbon windows with deep ledges on the entrance face
    for i, y in enumerate((3.3, 5.05, 6.8)):
        for k in range(3): win(0.84, 0.98, (a + 1.03 + k * 0.98, y, D / 2), cols=1, rows=1, t=0.07, frame="#97705f", sill=None, power=16, seed=i * 3 + k)
        box(3.16, 0.2, 0.32, LEDGE, (a + 2.01, y - 0.28, D / 2 + 0.14), bevel=0.06)
        box(3.0, 0.1, 0.2, "#6b619a", (a + 2.01, y - 0.37, D / 2 + 0.07), bevel=0.03)
        box(3.1, 0.08, 0.2, LEDGE, (a + 2.01, y + 1.06, D / 2 + 0.08), bevel=0.03)
    # left face: small windows, service door
    q = -math.pi / 2
    for i, y in enumerate((3.2, 5.0, 6.75)): win(0.86, 0.98, (a, y, 0.72), q, cols=2, rows=1, frame="#8c6f86", sill="#6a68a8", power=8, seed=i)
    for i, y in enumerate((5.0, 6.75)): win(0.86, 0.98, (a, y, -0.95), q, cols=2, rows=1, frame="#8c6f86", sill="#6a68a8", power=8, seed=i + 4)
    with placed((a, 0, 0.78), q):
        box(1.0, 2.02, 0.12, "#4c4a80", (0, 0.05, 0), bevel=0.03); box(0.8, 1.86, 0.06, "#2a2745", (0, 0.05, 0.05), bevel=0.02)
        for i in range(5): box(0.62, 0.05, 0.03, "#48456e", (0, 1.25 + i * 0.11, 0.085), bevel=0)
        ball(0.045, "gold", (0.28, 0.95, 0.1), sub=1)
    # far sides, seen when orbiting
    for i, y in enumerate((3.3, 5.05, 6.8, 1.35)):
        for x in (-1.15, 1.15): win(1.05, 0.98, (x, y, -D / 2), math.pi, cols=2, rows=1, sill=LEDGE, power=10, seed=i)
        if i < 3: win(2.1, 0.98, (W / 2, y, 0.35), -q, cols=3, rows=1, sill=LEDGE, power=12, seed=i + 2)
    with placed((0, 0, -D / 2), math.pi):
        box(0.95, 2.1, 0.12, "#5d5990", (0, 0.05, 0), bevel=0.03); box(0.74, 1.94, 0.06, "#6f3f2b", (0, 0.05, 0.05), bevel=0.02)
        box(1.3, 0.12, 0.6, BAND, (0, 2.3, 0.28), bevel=0.04); box(1.2, 0.12, 0.6, "stone_light", (0, 0, 0.3), bevel=0.04); lamp((0, 1.9, 0.5), 40)
        tube([(1.98, 0.1, 0.1), (1.98, H - 0.2, 0.1)], 0.07, "#6a66a0")
        for y in (1, 3, 5, 7): box(0.24, 0.08, 0.16, "#4a477c", (1.98, y, 0.06), bevel=0.02)
    win(1.3, 0.98, (W / 2, 1.35, 0.75), -q, cols=2, rows=1, sill=LEDGE, power=10, seed=5)
    with placed((W / 2, 0, -0.9), -q):
        box(1.0, 0.95, 0.5, "#a9a3c8", (0, 0.1, 0.3), bevel=0.06); cyl(0.33, 0.33, 0.05, DARK, (0, 0.57, 0.55), (math.pi / 2, 0, 0), n=16, bevel=0)
        for i in range(3): box(0.62, 0.035, 0.03, "#8883b0", (0, 0.4 + i * 0.17, 0.6), bevel=0)


def wing():
    """Lower block on the left with the tall window."""
    w, d, h = 0.95, 3.2, 3.6
    with placed((-W / 2 - w / 2 + 0.06, 0, -1.72)):
        shaded(box(w, h, d, FRONT, bevel=0.06), "#5a5084")
        shaded(tray(w + 0.36, 0.5, d + 0.36, 0.2, 0.07, BAND, "#7f7dc2", (-0.06, h, 0), top="#8785ca"), "#5f5da6")
        with placed((-w / 2, 0, 0.12), -math.pi / 2):
            box(2.16, 3.3, 0.1, "#a88292", (0, 0.2, 0.0), bevel=0.03)
            win(1.62, 2.6, (0, 0.5, 0.05), cols=2, rows=2, frame="#a87a78", sill=None, split=0.5, ly=0.7, power=26)
        win(0.8, 0.95, (0, 1.4, -d / 2), math.pi, power=10)


def pavilion():
    """Glazed entrance at the right front."""
    w, d, h = 3.45, 1.75, 2.15
    with placed((0.3, 0, D / 2 + d / 2 - 0.05)):
        shaded(box(w, h, d, "#85709a", bevel=0.05), "#3f3a66")
        shaded(box(w + 0.12, 0.16, d + 0.1, "#6f6598", bevel=0.04), "#3f3b66")
        shaded(tray(w + 0.34, 0.42, d + 0.26, 0.24, 0.05, BAND, "#dccad6", (0, h + 0.02, 0.05), (0.07, 0, 0), top="#7d79c4"), "#5551a0")
        for x, l in ((-0.93, 0.82), (0.0, 0.8), (0.93, 0.82)): box(l, 0.05, 1.05, "#c3b0c6", (x, h + 0.38, 0.05), (0.07, 0, 0), bevel=0.02)
        win(2.2, 1.6, (-0.3, 0.2, d / 2), cols=3, rows=2, frame="#a5776c", mull=0.09, sill=None, split=0.48, power=30)
        box(2.5, 0.1, 0.4, "stone_light", (-0.3, 0, d / 2 + 0.2), bevel=0.03)
        with placed((1.3, 0, d / 2)):
            box(0.62, 1.86, 0.1, "#6a5f96", (0, 0.05, 0), bevel=0.025); box(0.46, 1.74, 0.06, "#51497c", (0, 0.05, 0.04), bevel=0.02)
            box(0.11, 0.17, 0.03, "#ffc65a", (0, 1.02, 0.075), bevel=0, glow=1.0)
        win(0.42, 0.66, (-w / 2, 0.85, 0.05), -math.pi / 2, cols=2, rows=1, t=0.07, mull=0.04, frame="#7d5a5e", sill=None, power=6)
        win(0.6, 0.8, (w / 2, 0.85, 0), math.pi / 2, cols=2, rows=1, sill=LEDGE, power=10)
        lamp((-0.3, 0.7, d / 2 + 1.1), 45, rad=0.6); lamp((-2.4, 1.3, 1.3), 18, rad=0.5)


def generator():
    w, d, h = 0.95, 2.9, 1.0
    with placed((-3.52, 0, -1.45)):
        shaded(box(w, h, d, "#837aa6", bevel=0.05), "#565289")
        box(w + 0.14, 0.13, d + 0.14, "#e6b7ab", (0, h, 0), bevel=0.05)
        with placed((-w / 2, 0, 0), -math.pi / 2):
            for x in (-0.44, 0.44): box(0.05, h - 0.1, 0.04, "#413d6b", (x, 0.04, 0.0), bevel=0)
            box(0.56, 0.5, 0.05, "#35325c", (-0.86, 0.36, 0), bevel=0.015)
            for i in range(3): box(0.46, 0.05, 0.03, "#5d598f", (-0.86, 0.46 + i * 0.12, 0.03), bevel=0)
            box(0.07, 0.2, 0.05, "#35325c", (0.3, 0.5, 0.01), bevel=0)
        box(0.5, 0.4, 0.04, "#35325c", (0, 0.32, d / 2), bevel=0.01)


def crate_box():
    w, d, h = 1.5, 1.7, 0.98
    with placed((-3.15, 0, 1.5)):
        shaded(box(w, h, d, "#d5853f", bevel=0.05), "#9a6650")
        box(w + 0.08, 0.13, d + 0.08, "#f0a552", (0, h - 0.03, 0), bevel=0.045)
        box(w * 0.6, 0.025, d * 0.55, "#dc9145", (0, h + 0.1, 0), bevel=0.01)
        for sx in (-1, 1):
            for sz in (-1, 1): box(0.13, h, 0.13, "#d98a42", (sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05)), bevel=0.03)
        for ry, l, off in ((0, w, d / 2), (math.pi, w, d / 2), (-math.pi / 2, d, w / 2), (math.pi / 2, d, w / 2)):
            with placed((math.sin(ry) * off, 0, math.cos(ry) * off), ry):
                box(l - 0.2, 0.1, 0.06, "#d98a42", (0, 0.02, 0), bevel=0.02)
                for x, k in ((-0.32, 0.2), (0.0, 0.24), (0.32, 0.2)): box(k, 0.44, 0.03, "#6b5470", (x, 0.24, 0.005), bevel=0)
                for x in (-0.32, 0.32): box(0.2, 0.05, 0.03, "#d98a42", (x, 0.43, 0.016), bevel=0)


def truck():
    """Box truck, nose to +x, 3.3 m long."""
    ch, body, green = "#3b3858", "#aea3c6", "#5f8a5c"
    box(3.1, 0.24, 1.34, ch, (0, 0.34, 0), bevel=0.04)
    box(2.12, 0.22, 1.5, "#45415f", (-0.56, 0.5, 0), bevel=0.03)
    box(2.16, 1.3, 1.6, body, (-0.56, 0.7, 0), bevel=0.07)
    for s in (-1, 1):                                                           # side panels, vent, belt
        box(2.18, 0.16, 0.05, "#a298bb", (-0.56, 0.76, s * 0.8), bevel=0.02)
        box(0.05, 1.1, 0.05, "#9a90b4", (0.18, 0.84, s * 0.8), bevel=0.015); box(0.16, 0.5, 0.04, "#4a4668", (-1.3, 1.12, s * 0.795), bevel=0.01)
        box(0.2, 0.62, 0.03, "#8e84ab", (0.0, 1.02, s * 0.795), bevel=0.01)
    box(2.2, 0.1, 1.64, "#e2d4de", (-0.56, 1.96, 0), bevel=0.045)
    box(0.8, 0.07, 0.9, "#b7acca", (-1.0, 2.03, 0.02), bevel=0.025); box(0.74, 0.09, 1.0, "#d5c8d8", (-0.12, 2.03, 0), bevel=0.03); box(0.09, 0.1, 0.3, "#6f6890", (-0.52, 2.04, 0.3), bevel=0.02)
    box(0.04, 1.06, 1.3, "#9d93b6", (-1.64, 0.78, 0), bevel=0.01); box(0.05, 1.06, 0.04, "#5b567a", (-1.66, 0.78, 0), bevel=0)
    # cab: green bottom, glowing glass band, navy top
    x0 = 0.58
    prism([(x0, 0.4), (1.6, 0.4), (1.62, 0.92), (1.57, 1.0), (x0, 1.0)], 1.52, green, bevel=0.05); box(0.03, 0.5, 1.36, "#8f9a52", (1.605, 0.44, 0), bevel=0.01)
    prism([(x0 + 0.02, 0.96), (1.55, 0.96), (1.42, 1.76), (x0 + 0.02, 1.76)], 1.38, "#6f7a55", bevel=0.03)
    prism([(x0 - 0.02, 1.72), (1.45, 1.72), (1.4, 1.87), (x0 - 0.02, 1.92)], 1.56, "#6f74b8", bevel=0.05)
    slant = math.atan2(0.13, 0.8)
    box(0.02, 0.66, 1.22, "#ffc545", (1.548, 1.03, 0), (0, 0, slant), bevel=0, glow=1.0); box(0.01, 0.4, 1.04, "#ffe07c", (1.535, 1.2, 0), (0, 0, slant), bevel=0, glow=1.0)
    for s in (-1, 1):
        prism([(0.72, 1.06), (1.4, 1.06), (1.31, 1.66), (0.72, 1.66)], 0.02, "#f7a23a", (0, 0, s * 0.695), bevel=0, glow=1.0)
        prism([(0.8, 1.16), (0.98, 1.16), (0.98, 1.34), (0.89, 1.46), (0.8, 1.34)], 0.02, "#7a4b2e", (0.08, 0, s * 0.71), bevel=0)
        box(0.03, 0.62, 0.05, "#4f744f", (0.7, 0.44, s * 0.755), bevel=0); box(0.14, 0.04, 0.05, "#d7cfd8", (0.86, 0.92, s * 0.765), bevel=0)
        cyl(0.13, 0.13, 0.06, "#ffd45a", (1.6, 0.76, s * 0.54), (0, 0, -math.pi / 2), n=12, bevel=0.015, glow=1.0)
        for x in (-1.12, 1.02):
            box(0.86, 0.16, 0.1, ch, (x, 0.62, s * 0.74), bevel=0.04)
            cyl(0.33, 0.33, 0.26, "#26233a", (x, 0.33, s * 0.7 - 0.13), (math.pi / 2, 0, 0), n=18, bevel=0.05)
            cyl(0.19, 0.19, 0.29, "#ef8b34", (x, 0.33, s * 0.7 - 0.145), (math.pi / 2, 0, 0), n=14, bevel=0.03); cyl(0.08, 0.08, 0.32, "#8a4a2c", (x, 0.33, s * 0.7 - 0.16), (math.pi / 2, 0, 0), n=8, bevel=0)
    box(0.05, 0.14, 0.66, "#3c4a4c", (1.61, 0.72, 0), bevel=0.02); box(0.14, 0.2, 1.56, "#75708f", (1.6, 0.36, 0), bevel=0.04)
    box(0.12, 0.16, 1.5, ch, (-1.62, 0.38, 0), bevel=0.03)
    for s in (-1, 1): box(0.04, 0.12, 0.12, "red", (-1.69, 0.42, s * 0.6), bevel=0)
    lamp((2.1, 0.7, 0), 14)


def build():
    with placed(AT, RY): tower(); wing(); pavilion(); generator(); crate_box()
    with placed((0.8, 0, 4.25), math.radians(-30)): truck()
    rim_fence(6.28, 180, 1.9, 74)
    for s in (-1, 1):  # clipped bushes in the shelter of the fence, the same on both sides of the footpath
        for i, d in enumerate((26, 37, 48)): x, z = arc(5.6, 180 + s * d, 180 + s * d + 1)[0]; bush((x, 0, z), 0.8, i * 7)


def dish_tower():
    """Roof dish facing +z; the pivot is the foot of its pedestal."""
    cyl(0.27, 0.33, 0.14, "#2c365f", n=16); cyl(0.13, 0.18, 0.3, "#3b4675", (0, 0.12, 0), n=12); box(0.3, 0.22, 0.34, "#2c365f", (0, 0.36, -0.12), bevel=0.05)
    R, a = 0.78, 1.12; dy, dz = math.cos(a), math.sin(a); c = (0, 0.98, -0.02)
    bowl = [(0.0, 0.0), (0.3, 0.035), (0.56, 0.12), (0.72, 0.215), (R, 0.27)]
    lathe([(0.0, -0.06)] + [(r + 0.015, y - 0.06) for r, y in bowl[1:]] + [(R + 0.03, 0.25), (R, 0.285), (0.74, 0.27), (0.7, 0.23)] + [(r, y) for r, y in bowl[2::-1]], "#f1e4ef", c, (a, 0, 0), n=32)
    tip = (0, c[1] + dy * 0.52, c[2] + dz * 0.52)
    tube([(0, c[1] - dz * 0.62, c[2] + dy * 0.62 + 0.02), (0, tip[1] - 0.03, tip[2])], 0.022, "#4a5078", n=6); ball(0.085, "#2a2f4c", tip, sub=2)


PARTS = [dict(name="dish_tower", build=dish_tower, at=(round(AT[0] + 0.05 * math.cos(RY), 3), H + 0.74, round(AT[2] - 0.05 * math.sin(RY), 3)), ry=0.12)]
ANCHORS = {}


def preview(name, build, parts, crop, target, width, size, yaw, pitch, tag, views=(0, 90, 180, 270), samples=24, cols=2):
    """Comparison sheets: crop next to the picture's own view of the pad, and the four sides."""
    reset(); build(); n = tris()
    for p in parts:
        with placed(p["at"], p.get("ry", 0.0)): p["build"]()
    print(name, "tris", n, "+ parts", tris() - n, "lights", sum(o.type == "LIGHT" for o in bpy.data.objects))
    lay = json.load(open(os.path.join(ROOT, "app", "village", "scene", "layout.json"))); pad, road = lay["pads"][name], lay["roads"][name]
    far = max(math.hypot(q.x, q.y) for o in bpy.data.objects if o.type == "MESH" for q in (o.matrix_world @ Vector(c) for c in o.bound_box)); print("reach %.2f of %.2f" % (far, pad["r"]))
    lathe([(pad["r"] - 0.4, 0), (pad["r"] - 0.4, 0.06), (pad["r"], 0.06), (pad["r"], 0)], "paving_light", n=64)      # stand-ins for ground.py
    a, b = [(q[0] - pad["x"], q[1] - pad["z"]) for q in (road["a"], road["b"])]; l = math.hypot(a[0] - b[0], a[1] - b[1])
    box(l, 0.03, road["w"], "paving_light", ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (0, -math.atan2(a[1] - b[1], a[0] - b[0]), 0), bevel=0)
    # same 108 m distance as the website's camera, so the perspective matches: render only the middle of a wide frame
    k = 108 * math.tan(math.radians(12)) * 2 / width; rd = bpy.context.scene.render; rd.use_border = rd.use_crop_to_border = True
    rd.border_min_x = rd.border_min_y = 0.5 - 0.5 / k; rd.border_max_x = rd.border_max_y = 0.5 + 0.5 / k; width *= k; size = tuple(round(s * k) for s in size)
    crops = os.path.join(os.path.dirname(WORK), "crops", crop); f = lambda s: os.path.join(WORK, f"{name}_{s}.png")
    out = []
    if "ref" in views: sheet(crops, [shoot(f("ref"), target, width, yaw, pitch, size, samples)], f("sheet" + tag), 760); out.append(f("sheet" + tag))
    turn = [shoot(f(f"y{v}"), target, width, v, 40, size, samples) for v in views if v != "ref"]
    if turn: sheet(turn[0], turn[1:], f("turn" + tag), 480); out.append(f("turn" + tag))
    print(*out, sep="\n")


if __name__ == "__main__":
    views = [v if v == "ref" else int(v) for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else ["ref", 0, 90, 180, 270]
    preview("experience", build, PARTS, "tower.png", (0, 4.5, 0), 13.75, (640, 660), 6.3, 36, "", views)
