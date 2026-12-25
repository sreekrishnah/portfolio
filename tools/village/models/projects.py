"""Projects district: violet lab, crate shed, jeep and the industrial robot arm. Pad radius 5.56, road enters from -x."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _obj
from props import arc, rim_fence, crate

WALL, ROOF, FRAME, SILL = "#74648f", "#9797e2", "#b87a5c", "#d8a48c"
PEACH, PEACH_TOP, DARK = "#dba592", "#fbdcd2", "#2b2438"
ORANGE, ORANGE_DARK, INK, INK_LIGHT = "#ffab30", "#ea7a2a", "#34304f", "#4a4569"
RIGHT = math.pi / 2

LAB_AT, LAB_RY, LAB_W, LAB_D, LAB_H = (0.25, 0, -1.95), -0.74, 4.0, 3.44, 3.1
ARM_XZ, ARM_RY, ARM_L = (3.1, 1.9), -0.76, 2.6
SHOULDER = (ARM_XZ[0], 4.2, ARM_XZ[1])
ARM_REST = (math.radians(-36), math.radians(75))     # z-rotations (shoulder, elbow). Animate the elbow downwards from 75 deg only: more would push the gripper into the roof
FORE_L, STRUT_L = 3.35, 2.62


# ── shared with contact.py ───────────────────────────────────────────────────
def lit(color, e=0.2):
    """Painted surface with a touch of its own light, for the picture's sunny ambers and reds that plain paint cannot reach at dusk."""
    m = mat(color, 0, 0.8); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(color), 1); b.inputs["Emission Strength"].default_value = e
    return m


def cut_wall(l, h, holes, color, p=(0, 0, 0), ry=0.0, t=0.14, bevel=0.018):
    """Wall slab facing +z with real openings. holes = [(x0, y0, x1, y1)] measured from its lower left corner."""
    xs = sorted({0, l, *(k for q in holes for k in (q[0], q[2]))}); ys = sorted({0, h, *(k for q in holes for k in (q[1], q[3]))})
    bm = bmesh.new(); v = {(x, y): bm.verts.new(xyz((x - l / 2, y, 0))) for x in xs for y in ys}
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            if not any(q[0] < mx < q[2] and q[1] < my < q[3] for q in holes): bm.faces.new([v[k] for k in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for k in [k for k in v.values() if not k.link_faces]: bm.verts.remove(k)
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))["geom"]
    bmesh.ops.translate(bm, verts=[g for g in ext if isinstance(g, bmesh.types.BMVert)], vec=xyz((0, 0, -t)))
    return _obj(bm, color, p, (0, ry, 0), 0, bevel, 1, False, "wall")


def shed(w, d, h, slats=1):
    """Pale open-front crate shed: thick frames, dark insides, a plank across every opening. Front = +z."""
    t = 0.13; y0, y1 = h * 0.17, h * 0.76
    faces = (((0, 0, d / 2), 0, w, ((0.10, 0.36), (0.46, 0.87))), ((w / 2, 0, 0), RIGHT, d, ((0.15, 0.45), (0.55, 0.85))),
             ((0, 0, -d / 2), 2 * RIGHT, w, ((0.10, 0.45), (0.55, 0.90))), ((-w / 2, 0, 0), -RIGHT, d, ((0.15, 0.45), (0.55, 0.85))))
    for p, ry, l, cuts in faces:
        ln = l if l == w else l - 2 * t
        k = [(max(0.08, a * l - (l - ln) / 2), y0, min(ln - 0.08, b * l - (l - ln) / 2), y1) for a, b in cuts]
        cut_wall(ln, h, k, PEACH, p, ry, t)
        with placed(p, ry):
            for a, _, b, _ in k: box(b - a + 0.04, 0.07, 0.07, SILL, ((a + b) / 2 - ln / 2, h * 0.42, -0.07), bevel=0.015, seg=1)
    box(w - 2 * t - 0.02, h * 0.95, d - 2 * t - 0.02, DARK, (0, 0.02, 0), bevel=0)
    for i in range(slats): box((w + 0.03) / slats - 0.012, 0.09, d + 0.03, PEACH_TOP, (((i + 0.5) / slats - 0.5) * (w + 0.03), h, 0), bevel=0.03)


def grass(r0, r1, a0, a1):
    """Low turf crescent along the kerb. Angles as in props.arc."""
    outer = arc(r1, a0, a1, 0.3); n = len(outer) - 1
    inner = [(x * k, z * k) for i, (x, z) in enumerate(outer) if 0 < i < n for k in [1 - (r1 - r0) / r1 * math.sin(i / n * math.pi) ** 0.6]]
    bm = bmesh.new(); pts = [*outer, *reversed(inner)]
    top = [bm.verts.new(xyz((x, 0.045, z))) for x, z in pts]; low = [bm.verts.new(xyz((x, -0.02, z))) for x, z in pts]
    bm.faces.new(top); bm.faces.new(low[::-1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((top[i], low[i], low[j], top[j]))
    _obj(bm, "#4c6b45", (0, 0, 0), (0, 0, 0), 0, 0.02, 1, False, "grass")


def glass_door(w, h, p, ry, cols=2, rows=3, low=0.36, power=130):
    """Tall lit door: pale frame, yellow panes, amber lower panes, stone step."""
    with placed(p, ry):
        t = 0.13
        for s in (-1, 1): box(t, h + t, 0.18, SILL, (s * (w + t) / 2, 0, 0.05), bevel=0.03)
        box(w, t, 0.18, SILL, (0, h, 0.05), bevel=0.03)
        box(w, h * (1 - low), 0.03, "#ffc850", (0, h * low, 0.01), bevel=0, glow=1.0); box(w, h * low, 0.03, "#f79a2c", (0, 0, 0.01), bevel=0, glow=0.95)
        for c in range(cols): box(w / cols * 0.62, h * (1 - low) * 0.8, 0.01, "#ffe28a", ((c + 0.5) / cols * w - w / 2, h * (low + (1 - low) * 0.1), 0.031), bevel=0, glow=1.05)
        for i in range(1, cols): box(0.07, h, 0.06, FRAME, (-w / 2 + w * i / cols, 0, 0.05), bevel=0.01, seg=1)
        for i in range(1, rows): box(w, 0.06, 0.06, FRAME, (0, h * low + h * (1 - low) * (i - 1) / (rows - 1) - 0.03, 0.055), bevel=0.01, seg=1)
        box(w + 0.3, 0.08, 0.26, "#b98f8f", (0, 0, 0.17), bevel=0.03)
        light((0, h * 0.42, 0.85), power, rad=0.3)


def back_door(p, ry, w=0.85, h=1.75):
    """Planked service door with a small canopy and lantern for the far sides."""
    with placed(p, ry):
        box(w + 0.24, h + 0.12, 0.1, FRAME, bevel=0.03)
        for i in range(3): box(w / 3 - 0.015, h, 0.08, "wood_dark", ((i - 1) * w / 3, 0.02, 0.04), bevel=0.015, seg=1)
        ball(0.05, "gold", (w * 0.33, h * 0.48, 0.12), sub=1)
        box(w + 0.55, 0.1, 0.5, "#544c78", (0, h + 0.2, 0.2), (0.14, 0, 0), bevel=0.03); box(w + 0.4, 0.1, 0.45, PEACH_TOP, (0, 0, 0.24), bevel=0.03)
        with placed((w * 0.5 + 0.38, h * 0.82, 0.07)):
            box(0.12, 0.3, 0.05, "iron", bevel=0.01, seg=1); box(0.13, 0.19, 0.13, "glow", (0, 0.05, 0.1), bevel=0.02, seg=1, glow=1.05); box(0.18, 0.05, 0.18, "iron", (0, 0.24, 0.1), bevel=0.015, seg=1)
        light((0, h * 0.75, 0.7), 70, rad=0.2)


def drainpipe(p, ry, h):
    with placed(p, ry):
        tube([(0, h, 0.02), (0, h - 0.12, 0.12), (0, 0.22, 0.12), (0, 0.1, 0.26)], 0.055, INK_LIGHT)
        for y in (0.6, h - 0.55): box(0.18, 0.07, 0.17, INK, (0, y, 0.08), bevel=0.015, seg=1)


def vent_unit(p, ry):
    """Outdoor air unit: box with a round fan grille."""
    with placed(p, ry):
        box(0.85, 0.65, 0.42, "#8b83a8", (0, 0.08, 0), bevel=0.05); cyl(0.24, 0.24, 0.03, INK, (-0.12, 0.41, 0.2), (RIGHT, 0, 0), n=16, bevel=0)
        for i in range(3): box(0.46, 0.03, 0.03, "#a9a1c4", (-0.12, 0.395, 0.24), (0, 0, i * math.pi / 3), bevel=0)
        for x in (-0.3, 0.3): box(0.1, 0.1, 0.4, INK, (x, 0, 0), bevel=0)


# ── lab ──────────────────────────────────────────────────────────────────────
def lab():
    w, d, h = LAB_W, LAB_D, LAB_H
    box(w, h - 0.2, d, WALL, bevel=0.05); box(w + 0.12, 0.2, d + 0.12, "#7f719b", bevel=0.04)
    box(w + 0.28, 0.32, d + 0.28, ROOF, (0, h - 0.32, 0), bevel=0.045); box(w + 0.14, 0.1, d + 0.14, "#4d4474", (0, h - 0.4, 0), bevel=0.02, seg=1)
    for x in (-0.95, 0.62): window(0.76, 0.66, (x, 1.75, d / 2), 0, 2, 1, SILL, power=6)
    with placed((1.18, 0, d / 2)):  # hatch
        box(0.86, 0.82, 0.13, "#4f3a55", bevel=0.02)
        box(0.72, 0.72, 0.05, "#7a4436", (0, 0.03, 0.055), bevel=0.015, seg=1); box(0.03, 0.16, 0.04, SILL, (0.27, 0.34, 0.09), bevel=0.01, seg=1)
    # right-hand side: window over a stone panel, tall lit door
    window(0.66, 1.05, (w / 2, 1.12, 0.78), RIGHT, 1, 2, SILL, power=35)
    box(0.84, 0.86, 0.14, "#a98591", (w / 2, 0, 0.78), (0, RIGHT, 0), bevel=0.03)
    glass_door(1.12, 2.2, (w / 2 + 0.09, 0, -0.6), RIGHT, 2, 3, 0.42)
    # sides the picture hides
    back_door((-w / 2, 0, -0.75), -RIGHT); window(0.8, 0.85, (-w / 2, 1.3, 0.75), -RIGHT, 2, 2, SILL, power=60)
    for x in (-0.95, 0.75): window(0.85, 0.85, (x, 1.35, -d / 2), 2 * RIGHT, 2, 2, SILL, power=60)
    drainpipe((-1.7, 0, -d / 2), 2 * RIGHT, h - 0.4); vent_unit((0.75, 0, -d / 2 - 0.4), 2 * RIGHT)


# ── jeep ─────────────────────────────────────────────────────────────────────
def jeep():
    """Boxy off-roader, 2.1 m long, nose towards +z."""
    blue, deep = "#4473dc", "#2b479c"; side = (0, -RIGHT, 0)
    prism([(-0.95, 0.34), (0.95, 0.34), (0.97, 0.78), (0.88, 0.88), (0.36, 0.98), (-0.95, 0.98)], 1.24, blue, r=side, bevel=0.05)
    prism([(-0.93, 0.93), (0.40, 0.93), (0.17, 1.5), (-0.90, 1.5)], 1.14, blue, r=side, bevel=0.04)
    box(1.24, 0.11, 1.2, lit("#ffc044"), (0, 1.49, -0.35), bevel=0.05)
    tilt = -math.atan2(0.23, 0.57)
    box(1.0, 0.47, 0.03, "#ffb347", (0, 1.0, 0.385), (tilt, 0, 0), bevel=0.01, seg=1, glow=0.92); box(0.8, 0.26, 0.02, "#ffd078", (-0.05, 1.12, 0.35), (tilt, 0, 0), bevel=0, glow=1.0)
    for s in (-1, 1):
        prism([(-0.16, 1.02), (0.24, 1.02), (0.07, 1.42), (-0.16, 1.42)], 0.03, mat("#f2994a", 0.8), (s * 0.575, 0, 0), side, bevel=0)
        box(0.03, 0.38, 0.52, "#7d6f8f", (s * 0.575, 1.03, -0.56), bevel=0.01, seg=1)
        for z in (-0.23, 0.36): box(0.02, 0.5, 0.025, deep, (s * 0.622, 0.44, z), bevel=0)
        box(0.05, 0.05, 0.14, INK, (s * 0.63, 0.84, -0.12), bevel=0.015, seg=1); box(0.12, 0.15, 0.06, deep, (s * 0.66, 1.0, 0.36), bevel=0.02, seg=1)
        box(0.1, 0.09, 0.62, deep, (s * 0.63, 0.32, 0), bevel=0.02, seg=1)
        for z in (-0.58, 0.58):
            cyl(0.37, 0.37, 0.1, deep, (s * 0.575, 0.34, z), (0, 0, -s * RIGHT), n=18, bevel=0.02, seg=1)
            cyl(0.3, 0.3, 0.26, "#1e1a2b", (s * 0.5, 0.3, z), (0, 0, -s * RIGHT), n=18, bevel=0.06)
            cyl(0.15, 0.17, 0.05, "#f08a35", (s * 0.745, 0.3, z), (0, 0, -s * RIGHT), n=12, bevel=0.015, seg=1); cyl(0.06, 0.06, 0.03, "#7d3b22", (s * 0.785, 0.3, z), (0, 0, -s * RIGHT), n=8, bevel=0)
        cyl(0.12, 0.12, 0.07, "#ffcb5c", (s * 0.46, 0.68, 0.94), (RIGHT, 0, 0), n=14, bevel=0.02, glow=1.0)
        box(0.14, 0.18, 0.05, "#d9432f", (s * 0.5, 0.66, -0.96), bevel=0.02, seg=1)
    box(0.62, 0.24, 0.05, "#2a2a4d", (0, 0.56, 0.955), bevel=0.02, seg=1)
    for i in range(3): box(0.56, 0.022, 0.02, "#4a4a78", (0, 0.61 + i * 0.06, 0.982), bevel=0)
    box(1.32, 0.18, 0.18, deep, (0, 0.27, 1.0), bevel=0.05); box(1.32, 0.18, 0.16, deep, (0, 0.27, -0.99), bevel=0.05)
    box(0.8, 0.34, 0.03, "#7d6f8f", (0, 1.05, -0.925), bevel=0.01, seg=1)
    cyl(0.27, 0.27, 0.17, "#1e1a2b", (0, 0.74, -0.95), (-RIGHT, 0, 0), n=18, bevel=0.05); cyl(0.13, 0.13, 0.03, "#f08a35", (0, 0.74, -1.12), (-RIGHT, 0, 0), n=12, bevel=0.01, seg=1)


# ── robot arm ────────────────────────────────────────────────────────────────
def crane_base():
    """Two-step slate plinth and the dark eight-sided pillar with its amber flank."""
    with placed((ARM_XZ[0], 0, ARM_XZ[1]), ARM_RY):
        box(1.75, 0.74, 1.75, "#8781ad", bevel=0.06); box(1.1, 0.66, 1.1, INK_LIGHT, (0, 0.73, 0), bevel=0.05)
        for s in (-1, 1):
            for q in (-1, 1): cyl(0.06, 0.06, 0.05, INK, (s * 0.7, 0.73, q * 0.7), n=6, bevel=0)
        box(0.3, 0.14, 0.02, "#d9cfe4", (-0.25, 0.42, 0.88), bevel=0.005, seg=1)
        cyl(0.44, 0.46, 0.1, INK, (0, 1.38, 0), (0, math.pi / 8, 0), n=8, smooth=False)
        cyl(0.27, 0.37, 2.42, INK, (0, 1.45, 0), (0, math.pi / 8, 0), n=8, bevel=0.03, smooth=False)
        lean = math.atan2(0.1 * math.cos(math.pi / 8), 2.42)
        for a in (0, math.pi):   # amber strip on two opposite faces
            with placed((0, 1.52, 0), a): box(0.13, 2.24, 0.03, lit(ORANGE), (-0.06, 0, 0.342), (-lean, 0, 0), bevel=0.01, seg=1, taper=0.8)
        cyl(0.33, 0.33, 0.14, INK_LIGHT, (0, 3.8, 0), n=16); cyl(0.17, 0.17, 0.3, INK, (0, 3.9, 0), n=12, bevel=0)


def _pin(p, r=0.13):
    """Bolt heads on both sides of a joint."""
    for s in (-1, 1):
        cyl(r, r, 0.05, "#5d5a78", (p[0], p[1], s * p[2]), (s * RIGHT, 0, 0), n=14, bevel=0.015, seg=1); cyl(r * 0.5, r * 0.5, 0.03, "#a9a6c4", (p[0], p[1], s * (p[2] + 0.045)), (s * RIGHT, 0, 0), n=6, bevel=0)


def crane_arm():
    """Upper arm along -x, turning round z at the shoulder."""
    L = ARM_L
    cyl(0.37, 0.37, 0.56, lit(ORANGE), (0, 0, -0.28), (RIGHT, 0, 0), n=24, bevel=0.05); box(0.5, 0.5, 0.52, lit(ORANGE), (-0.2, -0.2, 0), bevel=0.06)
    prism([(-0.1, -0.2), (-0.1, 0.23), (-L + 0.32, 0.18), (-L + 0.32, -0.15)], 0.34, lit(ORANGE), bevel=0.045)
    box(0.36, 0.03, 0.12, INK, (-1.45, 0.19, 0), (0, 0, 0.026), bevel=0.01, seg=1)
    for s in (-1, 1):       # twin plates hugging the elbow
        prism([(-L + 0.75, -0.17), (-L + 0.75, 0.2), (-L, 0.3), (-L, -0.28)], 0.12, lit(ORANGE), (0, 0, s * 0.25), bevel=0.03); cyl(0.35, 0.35, 0.14, lit(ORANGE), (-L, 0, s * 0.25 - 0.07), (RIGHT, 0, 0), n=24, bevel=0.035)
    box(0.72, 0.3, 0.42, lit(ORANGE), (-L + 0.32, 0.2, 0), (0, 0, 0.05), bevel=0.06); box(0.2, 0.16, 0.44, lit(ORANGE_DARK), (-L + 0.72, 0.17, 0), bevel=0.04)
    _pin((0, 0, 0.27)); _pin((-L, 0, 0.31))


def crane_fore():
    """Dark forearm along -x with its clamp, and the amber stay whose foot stands on the lab roof."""
    L = FORE_L; world = -(ARM_REST[0] + ARM_REST[1])
    cyl(0.27, 0.27, 0.34, INK, (0, 0, -0.17), (RIGHT, 0, 0), n=20, bevel=0.02)
    cyl(0.165, 0.2, L - 0.35, INK, (-0.1, 0, 0), (0, 0, RIGHT), n=16, bevel=0.03); cyl(0.215, 0.215, 0.1, INK_LIGHT, (-0.45, 0, 0), (0, 0, RIGHT), n=16)
    cyl(0.23, 0.23, 0.2, lit(ORANGE_DARK), (-L + 0.42, 0, 0), (0, 0, RIGHT), n=16, bevel=0.04); cyl(0.13, 0.13, 0.2, INK_LIGHT, (-L + 0.26, 0, 0), (0, 0, RIGHT), n=12)
    with placed((-L + 0.1, 0, 0)):
        for s in (-1, 1): prism([(0.18, -0.12), (0.18, 0.14), (-0.1, 0.2), (-0.34, 0.02), (-0.3, -0.1), (-0.12, 0.0)], 0.12, lit(ORANGE), (0, 0, s * 0.17), bevel=0.025, seg=1)
        box(0.16, 0.22, 0.44, lit(ORANGE_DARK), (0.14, -0.11, 0), bevel=0.03)
    a = math.radians(28); f = (-math.cos(a) * STRUT_L, -math.sin(a) * STRUT_L)
    with placed():
        for s in (-1, 1): box(STRUT_L, 0.2, 0.09, lit(ORANGE), (f[0] / 2 + math.sin(a) * -0.1, f[1] / 2 - 0.1 * math.cos(a), s * 0.09), (0, 0, a), bevel=0.03)
    c, s_ = math.cos(world), math.sin(world)            # foot stays level when the arm rests
    at = lambda x, y: (f[0] + x * c - y * s_, f[1] + x * s_ + y * c, 0)
    prism([(-0.2, -0.12), (0.2, -0.12), (0.12, 0.2), (-0.12, 0.2)], 0.34, lit(ORANGE_DARK), at(0, 0), (0, 0, world), bevel=0.03)
    box(0.72, 0.1, 0.46, lit(ORANGE), at(0, -0.2), (0, 0, world), bevel=0.035); cyl(0.07, 0.07, 0.4, INK, (*at(0, 0.06)[:2], -0.2), (RIGHT, 0, 0), n=10, bevel=0)


# ── small things ─────────────────────────────────────────────────────────────
def leafy_cube():
    """Lumpy clipped bush in a wooden cube planter."""
    box(0.62, 0.44, 0.62, "#8a4a2e", bevel=0.05); box(0.7, 0.1, 0.7, "#b5683c", (0, 0.38, 0), bevel=0.03); box(0.52, 0.04, 0.52, "wood_dark", (0, 0.46, 0), bevel=0)
    for i, (x, y, z, r) in enumerate(((-0.3, 0.74, 0.1, 0.27), (0.3, 0.76, 0.08, 0.27), (0.0, 0.72, -0.26, 0.28), (0.02, 0.72, 0.3, 0.26), (0, 1.1, 0, 0.31))):
        ball(r, "#7da544", (x, y, z), (1, 0.85, 1), sub=2, seed=i + 3)
        for q in range(9 if i == 4 else 6):    # leaf tufts
            a, t = q * 2.4 + i, 0.15 + (q % 3) * 0.33
            ball(r * 0.42, "#9cc053" if q % 3 == 2 or i == 4 else "#7da544", (x + math.cos(a) * r * 0.8 * (1.05 - t * 0.6), y + r * 0.8 * t, z + math.sin(a) * r * 0.8 * (1.05 - t * 0.6)), sub=1, jitter=0.1, seed=q + i)


def build():
    with placed(LAB_AT, LAB_RY):
        lab()
        with placed((-0.8, 0, LAB_D / 2 + 0.08 + 0.92)): shed(2.1, 1.7, 1.3)
        with placed((-0.95, 0, -LAB_D / 2 - 0.55), 0.1): crate(0.8, 0.65, 0.7)
    with placed((0.1, 0, 2.58), -0.8, 0.92): jeep()
    crane_base()
    x, _, z = elbow(FORE_L - 0.1)
    box(1.0, 0.29, 0.8, INK_LIGHT, (x, LAB_H - 0.01, z), (0, LAB_RY, 0), bevel=0.05); box(0.78, 0.05, 0.58, INK, (x, LAB_H + 0.263, z), (0, LAB_RY, 0), bevel=0.02, seg=1)
    with placed((-3.95, 0, 1.85), 0.5): leafy_cube()
    rim_fence(5.2, 0, 0, 58); grass(4.75, 5.2, -58, 58)


def elbow(fore=0.0):
    """Pad position of the resting elbow, or of a point `fore` metres along the resting forearm."""
    a, b = ARM_REST[0], sum(ARM_REST); h = math.cos(a) * ARM_L + math.cos(b) * fore
    return (SHOULDER[0] - h * math.cos(ARM_RY), SHOULDER[1] - math.sin(a) * ARM_L - math.sin(b) * fore, SHOULDER[2] + h * math.sin(ARM_RY))


PARTS = [dict(name="crane_arm", build=crane_arm, at=SHOULDER, ry=ARM_RY), dict(name="crane_fore", build=crane_fore, at=elbow(), ry=ARM_RY)]
ANCHORS = {"crane_elbow_local": (-ARM_L, 0.0, 0.0)}     # offset in crane_arm's own space, not a place on the pad


def _posed(fn, at, rz):
    """Preview only: part turned round z, then set in place."""
    for o in made(fn): o.matrix_world = Matrix.Translation(xyz(at)) @ Matrix.Rotation(ARM_RY, 4, "Z") @ Matrix.Rotation(-rz, 4, "Y") @ o.matrix_world


def preview(name, crop, r, extra, width, up, yaws=(0, 90, 180, 270), size=(640, 464)):
    """Comparison sheets: crop beside yaw 0, and the three hidden sides."""
    mod = sys.modules["__main__"]
    reset(); mod.build(); extra(); print(name, "tris", tris(), flush=True)
    bpy.context.view_layer.update(); far = max(math.hypot(*(o.matrix_world @ v.co).xy) for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices)
    assert far < r - 0.25, f"{name} reaches {far:.2f} m, pad is {r} m"
    n = 72; bm = bmesh.new(); ring = [[bm.verts.new(xyz((math.cos(i / n * math.tau) * k, y, math.sin(i / n * math.tau) * k))) for i in range(n)] for k, y in ((r, 0), (r, 0.1), (r - 0.4, 0.1), (r - 0.4, 0))]
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    _obj(bm, "paving_light", (0, 0, 0), (0, 0, 0), 0, 0, 1, False, "kerb")
    low = shoot(os.path.join(WORK, f"{name}_low.png"), (0, up, 0), width, 0, 30, size, 16) if 0 in yaws else None   # the picture itself is drawn at about 30 degrees
    out = [shoot(os.path.join(WORK, f"{name}_{y}.png"), (0, up, 0), width, y, 40, size, 24) for y in yaws]
    if 0 in yaws: print(sheet(crop, [out[yaws.index(0)], low], os.path.join(WORK, f"{name}_sheet.png"), 640))
    rest = [o for o, y in zip(out, yaws) if y]
    if rest: print(sheet(rest[0], rest[1:], os.path.join(WORK, f"{name}_backs.png"), 464))


CROPS = os.path.join(os.path.dirname(WORK), "crops")
if __name__ == "__main__":
    arm = lambda: (_posed(crane_arm, SHOULDER, ARM_REST[0]), _posed(crane_fore, elbow(), sum(ARM_REST)))
    preview("projects", os.path.join(CROPS, "projects.png"), 5.56, arm, 11.35, 1.4, [int(a) for a in sys.argv[1:]] or (0, 90, 180, 270))
