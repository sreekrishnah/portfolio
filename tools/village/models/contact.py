"""Contact district: small violet station with a rooftop dish, crate shed, pillar post box. Pad radius 4.91, road enters from the back left (-x, -z)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from props import crate, rim_fence
from models.projects import (shed, glass_door, back_door, drainpipe, vent_unit, lit, preview, CROPS,
                             SILL, INK, INK_LIGHT, RIGHT)

WALL, LEDGE, CORE, PARAPET = "#75668f", "#938bc9", "#a87c80", "#fff0ec"
AT, RY, W, D = (-0.4, 0, -1.15), -0.8, 3.05, 4.0          # station footprint; front-left face = local +z, door face = local +x
LOW, TOP = 2.25, 3.12                                        # eaves of the wing, roof of the core
CX, CZ, CW, CD = -0.08, -0.13, 2.7, 3.36                    # core inside the wing
DISH_AT = (-0.4, TOP + 0.27, -1.35)


def station():
    box(W, LOW - 0.1, D, WALL, bevel=0.05); box(W + 0.12, 0.18, D + 0.12, "#85769f", bevel=0.04)
    box(W + 0.24, 0.27, D + 0.24, LEDGE, (0, LOW - 0.25, 0), bevel=0.045)
    # taller core: plum boards, corner posts, pale parapet round a sunken roof
    box(CW, TOP - LOW + 0.1, CD, CORE, (CX, LOW - 0.1, CZ), bevel=0.03)
    for sx in (-1, 1):
        for sz in (-1, 1): box(0.16, TOP - LOW, 0.16, "#8a7088", (CX + sx * (CW / 2 - 0.05), LOW, CZ + sz * (CD / 2 - 0.05)), bevel=0.025, seg=1)
    for i in range(1, 5):
        for s in (-1, 1): box(0.02, TOP - LOW - 0.12, 0.022, "#7f5a68", (CX + s * (CW / 2 + 0.008), LOW + 0.02, CZ - CD / 2 + CD * i / 5), bevel=0)
    for i in range(1, 4):
        for s in (-1, 1): box(0.022, TOP - LOW - 0.12, 0.02, "#7f5a68", (CX - CW / 2 + CW * i / 4, LOW + 0.02, CZ + s * (CD / 2 + 0.008)), bevel=0)
    box(CW - 0.2, 0.06, CD - 0.2, "#9490b8", (CX, TOP, CZ), bevel=0)
    e = 0.36
    for s in (-1, 1):
        box(CW + 0.26, 0.3, e, lit(PARAPET, 0.08), (CX, TOP - 0.06, CZ + s * (CD / 2 + 0.13 - e / 2)), bevel=0.05)
        box(e, 0.29, CD + 0.26 - 2 * e + 0.08, lit(PARAPET, 0.08), (CX + s * (CW / 2 + 0.13 - e / 2), TOP - 0.06, CZ), bevel=0.05)
    # door face: portal rising through the eaves, double door, side window, two little wall lights
    box(0.5, 2.54, 2.16, WALL, (W / 2 - 0.11, 0, -0.55), bevel=0.04); box(0.6, 0.13, 2.3, "#8a7aa6", (W / 2 - 0.08, 2.5, -0.55), bevel=0.04)
    glass_door(1.7, 2.2, (W / 2 + 0.16, 0, -0.55), RIGHT, 2, 3, 0.34, power=110)
    window(0.68, 1.05, (W / 2, 0.78, 1.2), RIGHT, 1, 2, SILL, power=35)
    for z in (-0.35, 0.2):
        box(0.07, 0.24, 0.16, lit("#f0a050", 0.5), (CX + CW / 2 + 0.03, LOW + 0.46, z), bevel=0.03, seg=1)
    light((CX + CW / 2 + 0.45, LOW + 0.6, 0.0), 7, rad=0.25)
    for x in (-0.72, 0.62): window(0.7, 0.74, (x, 0.96, D / 2), 0, 2, 2 if x > 0 else 1, SILL, power=6)
    # sides the picture hides; the back left one greets visitors coming off the road
    back_door((-W / 2, 0, 0.95), -RIGHT, 0.8, 1.5); window(0.9, 0.85, (-W / 2, 0.8, -0.75), -RIGHT, 2, 2, SILL, power=60)
    window(0.8, 0.85, (-0.65, 0.8, -D / 2), 2 * RIGHT, 2, 2, SILL, power=60); vent_unit((0.8, 0, -D / 2 - 0.36), 2 * RIGHT); drainpipe((1.38, 0, -D / 2), 2 * RIGHT, LOW - 0.25)
    drainpipe((-W / 2, 0, -1.75), -RIGHT, LOW - 0.25)


def dish_contact():
    """Satellite dish on its swivel post, looking along +z and up."""
    cyl(0.16, 0.2, 0.12, INK, n=14, bevel=0.02); cyl(0.08, 0.1, 0.42, INK_LIGHT, (0, 0.1, 0), n=10); ball(0.13, INK, (0, 0.52, 0), sub=2)
    before = set(bpy.data.objects); R = 0.57
    curve = [(R * k, 0.22 * k * k) for k in (0.02, 0.25, 0.45, 0.65, 0.82, 0.95, 1)]
    lathe([*curve, (R + 0.035, 0.23), (R + 0.03, 0.195), *[(r, y - 0.05) for r, y in reversed(curve[:-1])]], "#eee6fa", (0, 0, 0), (RIGHT, 0, 0), n=32)
    tube([(R * math.cos(i / 32 * math.tau), R * math.sin(i / 32 * math.tau), 0.225) for i in range(32)], 0.028, "#fff2ee", n=8, closed=True)
    tube([(-0.12, -0.36, 0.1), (0, 0, 0.42)], 0.018, "#6b5f7d", n=4); tube([(0, 0, 0.02), (0, 0, 0.42)], 0.018, "#6b5f7d", n=4)
    ball(0.075, INK, (0, 0, 0.43), sub=2); ball(0.03, "gold", (0.02, 0.03, 0.495), sub=1); cyl(0.12, 0.16, 0.14, INK_LIGHT, (0, 0, -0.16), (RIGHT, 0, 0), n=12)
    m = Matrix.Translation(xyz((0, 0.72, 0.12))) @ Matrix.Rotation(math.radians(-28), 4, "X")
    for o in bpy.data.objects:
        if o not in before: o.matrix_world = m @ o.matrix_world


def post_box():
    """Pillar box: red barrel-topped case on a dark foot, slot and label on the two faces the picture shows."""
    red, dark = lit("#e23a2e", 0.12), "#8e2229"; w, d, y0, y1 = 0.86, 0.8, 0.62, 1.72
    box(0.8, 0.12, 0.8, INK_LIGHT, bevel=0.04); box(0.36, 0.55, 0.36, INK, (0, 0.1, 0), bevel=0.03)
    arch = lambda r, k, y: [(r * math.cos(i / 12 * math.pi), y + k * math.sin(i / 12 * math.pi)) for i in range(13)]
    prism([(-w / 2, y0), (w / 2, y0), *arch(w / 2, 0.36, y1)], d, red, bevel=0.035)
    prism([(-w / 2 - 0.045, y1 - 0.1), (-w / 2 + 0.03, y1 - 0.1), *arch(w / 2 - 0.02, 0.35, y1)[::-1], (w / 2 - 0.03, y1 - 0.1), (w / 2 + 0.045, y1 - 0.1), *arch(w / 2 + 0.045, 0.41, y1)], d + 0.12, red, bevel=0.025)
    for ry, half in ((0, d / 2), (RIGHT, w / 2), (2 * RIGHT, d / 2), (-RIGHT, w / 2)):
        with placed((0, 0, 0), ry):
            front = ry in (0, 2 * RIGHT); y = y1 - 0.02 if front else y1 - 0.24
            box(0.5, 0.11, 0.03, dark, (0, y - 0.045, half), bevel=0.01, seg=1); box(0.46, 0.075, 0.05, "#fff0e4" if front else INK, (0, y + (0.01 if front else -0.03), half + 0.005), bevel=0.015, seg=1)
            box(0.44, 0.34, 0.03, "#fff0e8", (0, y0 + 0.27, half), bevel=0.02, seg=1)
            for i, k in enumerate((0.3, 0.3, 0.18)): box(k, 0.035, 0.012, "#c8524a", (0, y0 + 0.51 - i * 0.085, half + 0.016), bevel=0)
            box(w * 0.86 if front else d * 0.86, 0.03, 0.02, dark, (0, y0 + 0.14, half), bevel=0)


def build():
    with placed(AT, RY):
        station()
        with placed((-0.5, 0, D / 2 + 0.45 + 0.55)): shed(1.55, 1.1, 0.86, 2)
        with placed((-0.75, 0, -D / 2 - 0.68), 0.12): crate(0.75, 0.6, 0.65)
    x, y, z = DISH_AT
    with placed((x, TOP + 0.05, z), RY + 0.05): box(0.9, 0.14, 0.9, INK, bevel=0.04); box(0.6, 0.09, 0.6, INK_LIGHT, (0, 0.13, 0), bevel=0.03)
    tube([(x - 0.5, TOP + 0.05, z - 0.75), (x - 0.62, TOP + 0.12, z - 0.75), (x - 0.7, TOP + 0.26, z - 0.75), (x - 0.72, TOP + 0.95, z - 0.75)], 0.035, "#8d87ab"); ball(0.075, "#e9e2f5", (x - 0.72, TOP + 1.0, z - 0.75), sub=2)
    with placed((2.3, 0, 2.4), -0.7, 0.86): post_box()
    rim_fence(4.56, 0, 1.9, 64)


PARTS = [dict(name="dish_contact", build=dish_contact, at=DISH_AT, ry=0.12)]
ANCHORS = {}

if __name__ == "__main__":
    def dish():
        with placed(DISH_AT, PARTS[0]["ry"]): dish_contact()
    preview("contact", os.path.join(CROPS, "contact.png"), 4.91, dish, 10.2, 1.3, [int(a) for a in sys.argv[1:]] or (0, 90, 180, 270))
