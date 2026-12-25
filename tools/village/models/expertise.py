"""About & Expertise: brown-lilac workshop with a teal panelled roof, a gable with a big gear, crate and workbench."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import lib
from lib import *
from props import *

R = 5.83                       # pads.expertise.r
VIEW = math.radians(8.3)       # the overview camera sees this pad from here; everything below is authored facing that camera
AT, TURN = (0.0, 0, -0.75), 0.42   # building centre and turn, in the camera-facing frame

WALL, HATCH, PIL, PLINTH, PLINTH_DK = "#b08c82", "#7d6272", "#a98480", "#bfa3aa", "#7a667c"
ROOF, ROOF_LT, ROOF_DK, CAP, CAP_FACE, FRAME = "#58acc6", "#68bad2", "#28687a", "#cfd6ee", "#ecd0c0", "#ebc3ab"
HIP, SIDE, SIDE_LT = "#2f7f9c", "#4393b2", "#4f9fbe"      # the picture shades the slopes that face left
DOOR, DOOR_DK, CRATE, CRATE_DK = "#74462f", "#3f2620", "#e39c47", "#5b3524"


# ── helpers shared with welcome.py ───────────────────────────────────────────
def turn(p, ry, at=(0, 0, 0)):
    """Local point -> parent space of placed(at, ry)."""
    c, s = math.cos(ry), math.sin(ry)
    return (at[0] + p[0] * c + p[2] * s, at[1] + p[1], at[2] - p[0] * s + p[2] * c)


def lit(p, power, rad=0.25, color="#ffa650"):
    """light() that keeps its offset inside placed(): a new light has a stale matrix_world until the scene updates."""
    light(p, power, color, rad); bpy.context.view_layer.update()


def slab(pts, t, color, bevel=0.03, seg=2, name="slab"):
    """Flat polygon through 3D points (counter-clockwise from outside), thickened outwards by t."""
    n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0])).normalized() * t
    bm = bmesh.new(); a = [bm.verts.new(xyz(p)) for p in pts]; b = [bm.verts.new(xyz(Vector(p) + n)) for p in pts]
    bm.faces.new(b); bm.faces.new(a[::-1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((a[i], a[j], b[j], b[i]))
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, bevel, seg, False, name)


def solid(verts, faces, color, bevel=0.05, seg=2, name="solid"):
    bm = bmesh.new(); v = [bm.verts.new(xyz(p)) for p in verts]
    for f in faces: bm.faces.new([v[i] for i in f])
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, bevel, seg, False, name)


def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


def reach(objs):
    """Farthest any mesh in objs gets from the pad centre, metres."""
    bpy.context.view_layer.update()
    return max(math.hypot(*(o.matrix_world @ v.co).xy) for o in objs if o.type == "MESH" for v in o.data.vertices)


def compare(build, parts, crop, name, target, width, yaw, rad):
    """Reference crop beside the overview render, plus the three sides visitors orbit to."""
    reset(); objs = made(build); far = reach(objs); print("reach", round(far, 2), "of", rad); assert far <= rad, "leaves the pad"
    for p in parts:
        with placed(p["at"], p["ry"]): p["build"]()
    print("tris", tris())
    if os.environ.get("TRIS_ONLY"): return
    size = (640, int(640 * crop[2] / crop[1])); a = shoot(f"{WORK}/{name}_0.png", target, width, yaw, 40, size)
    ims = [a]
    if not os.environ.get("FRONT_ONLY"): ims += [shoot(f"{WORK}/{name}_{y}.png", (0, 1.5, 0), rad * 2.1, y, 35) for y in (90, 180, 270)]
    print(sheet(crop[0], ims[:1], f"{WORK}/{name}_sheet.png", 640))
    if len(ims) > 1: print(sheet(ims[1], ims[2:], f"{WORK}/{name}_back.png", 420))


# ── building ─────────────────────────────────────────────────────────────────
X0, X1, Z0, Z1, EAVE, RIDGE = -3.0, 2.8, -2.1, 1.75, 3.45, 4.75       # main body
GX, GW, GZ, GEAVE, SLOPE = 0.9, 1.72, 2.15, 3.75, 1.08; GB = -0.55               # gable bay: centre, half width, front, eaves, roof slope, back
APEX = GEAVE + GW * SLOPE
GEAR = (GX, 3.85, GZ + 0.14)


def panes(w, h, p, ry=0.0):
    """Lit two-by-two window in a thick pale frame with a chunky sill."""
    with placed(p, ry):
        t = 0.15
        for s in (-1, 1): box(t, h + 2 * t - 0.03, 0.16, FRAME, (s * (w + t) / 2, -t, 0.04), bevel=0.03)
        box(w + 2 * t + 0.06, t, 0.2, FRAME, (0, h, 0.05), bevel=0.03); box(w + 2 * t + 0.26, 0.15, 0.3, FRAME, (0, -t - 0.03, 0.1), bevel=0.04)
        box(w, h, 0.03, "#ffc64f", bevel=0, glow=1.0)
        for x in (-1, 1):
            for y in (0.04, 0.54): box(w * 0.36, h * 0.38, 0.02, "#ffe27e", (x * w * 0.25, h * (y + 0.02), 0.02), bevel=0, glow=1.0)
        box(0.07, h, 0.06, "#e8a566", (0, 0, 0.05), bevel=0); box(w, 0.07, 0.06, "#e8a566", (0, h / 2 - 0.035, 0.05), bevel=0)
        lit((0, h * 0.4, 0.55), 42)


def main_roof():
    ov = 0.32; a, b, c, d = X0 - ov, X1 + ov, Z0 - ov, Z1 + ov; e, r, m, h = EAVE - 0.02, RIDGE, (Z0 + Z1) / 2, 0.75
    FL, FR, BL, BR, L, Rt = (a, e, d), (b, e, d), (a, e, c), (b, e, c), (a + h, r, m), (b - h, r, m)
    box(b - a + 0.08, 0.26, d - c + 0.08, ROOF_DK, ((a + b) / 2, e - 0.24, (c + d) / 2), bevel=0.05)
    solid([FL, FR, BR, BL, L, Rt], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)], ROOF_DK, 0)
    def strips(p, q, u, v, n):  # panels between eave p-q and ridge u-v, 3 cm open joints
        for i in range(n):
            s, t = (i + 0.02) / n, (i + 0.98) / n; pts = [lerp(p, q, s), lerp(p, q, t), lerp(u, v, t), lerp(u, v, s)]
            slab(pts, 0.09, ROOF_LT if i % 2 else ROOF, 0.025)
    strips(FL, FR, L, Rt, 7); strips(BR, BL, Rt, L, 7)
    for p, q, u in ((BL, FL, L), (FR, BR, Rt)):
        mid = lerp(p, q, 0.5); slab([p, lerp(p, mid, 0.985), u], 0.09, HIP, 0.025); slab([lerp(q, mid, 0.985), q, u], 0.09, HIP, 0.025)
    tube([lerp(L, Rt, 0), Rt], 0.11, ROOF_LT)
    for p, u in ((FL, L), (BL, L), (FR, Rt), (BR, Rt)): tube([lerp(p, u, 0.02), u], 0.06, ROOF)


def chevron(top, half, t, z, d, color, bevel):
    """Upside-down V along z: gable roofs, barge boards."""
    k = t * math.hypot(1, SLOPE); n = t * SLOPE / math.hypot(1, SLOPE); y = top - half * SLOPE
    prism([(-half, y), (0, top), (half, y), (half - n, y - k + n * SLOPE), (0, top - k), (-half + n, y - k + n * SLOPE)], d, color, (GX, 0, z), bevel=bevel)


def gable_roof():
    half, zf, zb = GW + 0.36, GZ + 0.42, GB - 0.3; top = APEX + 0.26
    chevron(top, half, 0.3, (zf + zb) / 2, zf - zb, ROOF_DK, 0.03)
    y = top - half * SLOPE; n = 4; a, b = zf - 0.4, zb + 0.02
    for s in (-1, 1):
        for i in range(n):
            z, w = a + (b - a) * (i + 0.02) / n, a + (b - a) * (i + 0.98) / n
            pts = [(GX + s * half, y, w), (GX + s * half, y, z), (GX, top, z), (GX, top, w)]
            slab(pts if s < 0 else pts[::-1], 0.08, SIDE_LT if i % 2 else SIDE, 0.025)
    chevron(top + 0.24, half + 0.08, 0.26, zf - 0.17, 0.44, CAP, 0.07); chevron(top + 0.17, half + 0.03, 0.17, zf + 0.05, 0.05, CAP_FACE, 0.02)
    tube([(GX, top + 0.05, zb + 0.02), (GX, top + 0.05, zf - 0.3)], 0.1, SIDE_LT)


def door():
    with placed((GX, 0, GZ)):
        box(1.36, 2.12, 0.1, DOOR_DK, (0, 0.0, 0), bevel=0)
        for s in (-1, 1):
            x = s * 0.33
            box(0.62, 2.0, 0.08, DOOR, (x, 0.03, 0.05), bevel=0.02)
            for i in range(3): box(0.17, 0.98, 0.03, "#7d4c34", (x + (i - 1) * 0.185, 0.1, 0.09), bevel=0.012, seg=1)
            box(0.56, 0.08, 0.03, "#7d4c34", (x, 1.14, 0.095), bevel=0.012, seg=1)
            box(0.44, 0.68, 0.02, "#ffc04a" if s < 0 else "#6b432f", (x, 1.28, 0.09), bevel=0, glow=0.95 if s < 0 else 0)
            if s > 0: box(0.3, 0.06, 0.02, "#e2a05c", (x, 1.5, 0.115), (0, 0, 0.08), bevel=0)
            ball(0.055, "#cdbfd0", (s * 0.08, 1.05, 0.15), sub=1)
            box(0.31, 2.12, 0.34, FRAME, (s * 0.83, 0.0, 0.1), bevel=0.05); box(0.37, 0.24, 0.4, FRAME, (s * 0.83, 0, 0.11), bevel=0.05)
        box(2.34, 0.46, 0.38, FRAME, (0, 2.08, 0.1), bevel=0.07); box(2.42, 0.1, 0.44, "#ecd2c8", (0, 2.51, 0.11), bevel=0.045)
        lit((0, 1.5, 1.0), 110); lit((0, 3.3, 1.7), 45)      # doorway pool, glow on the gear


def pilaster(x, z, h, w=0.44):
    box(w, h, w, PIL, (x, 0, z), bevel=0.05); box(w + 0.18, 0.62, w + 0.18, PLINTH_DK, (x, 0, z), bevel=0.06); box(w + 0.1, 0.12, w + 0.1, PIL, (x, h - 0.14, z), bevel=0.03)


def building():
    cx, cz, w, d = (X0 + X1) / 2, (Z0 + Z1) / 2, X1 - X0, Z1 - Z0
    box(w, EAVE, d, WALL, (cx, 0, cz), bevel=0.05)
    box(w + 0.2, 0.42, d + 0.2, PLINTH, (cx, 0, cz), bevel=0.06)
    prism([(-GW, 0), (GW, 0), (GW, GEAVE), (0, APEX), (-GW, GEAVE)], GZ - GB, WALL, (GX, 0, (GZ + GB) / 2), bevel=0.04)
    for s in (-1, 1): box(0.75, 0.44, 1.2, PLINTH, (GX + s * (GW - 0.32), 0, GZ - 0.5), bevel=0.06)      # stops at the door posts
    box(0.2, 0.62, 1.1, HATCH, (X0 - 0.12, 0, 0.95), bevel=0.05)
    main_roof(); gable_roof()
    for s in (-1, 1): pilaster(GX + s * (GW - 0.02), GZ, GEAVE - 0.12)
    for x in (X0, X1):
        for z in (Z0, Z1):
            if x > 0 and z > 0: continue
            i, j = x - math.copysign(0.04, x), z - math.copysign(0.04, z)
            box(0.2, EAVE - 0.2, 0.2, PIL, (i, 0, j), bevel=0.04); box(0.42, 0.56, 0.42, PLINTH, (i, 0, j), bevel=0.06)
    door()
    panes(1.12, 1.15, (-1.9, 1.25, Z1)); panes(1.5, 1.3, (X0, 1.2, -0.1), -math.pi / 2)
    # right side and back: visitors orbit
    panes(1.4, 1.2, (X1, 1.25, -0.2), math.pi / 2); panes(1.12, 1.15, (-1.9, 1.25, Z0), math.pi)
    with placed((GX, 0, GB), math.pi): cyl(0.36, 0.36, 0.14, FRAME, (0, 4.95, -0.02), (math.pi / 2, 0, 0), n=20); cyl(0.24, 0.24, 0.02, "#ffc64f", (0, 4.95, 0.125), (math.pi / 2, 0, 0), n=20, bevel=0, glow=1.0)
    with placed((GX, 0, Z0 - 0.1), math.pi):
        box(1.0, 2.0, 0.1, DOOR_DK, (-0.5, 0.05, 0.02), bevel=0); box(0.92, 1.92, 0.08, DOOR, (-0.5, 0.08, 0.06), bevel=0.02); ball(0.055, "#cdbfd0", (-0.18, 1.0, 0.14), sub=1)
        for x in (-1, 1): box(0.17, 2.1, 0.22, FRAME, (-0.5 + x * 0.58, 0, 0.06), bevel=0.04)
        box(1.5, 0.22, 0.32, FRAME, (-0.5, 2.1, 0.08), bevel=0.05)
        for y in (0.5, 0.98): box(0.9, 0.36, 0.1, HATCH, (0.95, y, 0.04), bevel=0.03)   # vents
    tube([(X1 + 0.12, 0.42, -1.75), (X1 + 0.12, EAVE - 0.3, -1.75)], 0.075, "slate")
    for y in (0.8, 2.3): box(0.2, 0.08, 0.24, "iron_light", (X1 + 0.08, y, -1.75), bevel=0.02)


def gear():
    """Pivot in its centre, faces +z."""
    def ring(r_in, outline, d, color, bevel):
        bm = bmesh.new(); n = len(outline); rows = []
        for z in (d / 2, -d / 2):
            rows.append([bm.verts.new(xyz((x, y, z))) for x, y in outline]); rows.append([bm.verts.new(xyz((r_in * math.cos(math.atan2(y, x)), r_in * math.sin(math.atan2(y, x)), z))) for x, y in outline])
        fo, fi, bo, bi = rows
        for i in range(n):
            j = (i + 1) % n
            for f in ((fo[i], fo[j], fi[j], fi[i]), (bo[j], bo[i], bi[i], bi[j]), (fo[j], fo[i], bo[i], bo[j]), (fi[i], fi[j], bi[j], bi[i])): bm.faces.new(f)
        lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, bevel, 2, False, "gear")
    pts = []
    for i in range(8):
        for r, a in ((0.64, -0.0625), (0.64, -0.036), (0.85, -0.026), (0.85, 0.026), (0.64, 0.036)):
            a = (i / 8 + a) * math.tau; pts.append((r * math.cos(a), r * math.sin(a)))
    ring(0.31, pts, 0.24, "#fff0ea", 0.035)
    cyl(0.33, 0.33, 0.06, "#8f6250", (0, 0, -0.08), (math.pi / 2, 0, 0), n=20, bevel=0)


# ── yard ─────────────────────────────────────────────────────────────────────
def big_crate(w=1.45, h=1.0, d=1.05):
    crate(w, h, d, CRATE, "#eaa64e")
    for z, ry in ((d / 2, 0), (-d / 2, math.pi)):
        for i in range(2): box(0.17, 0.2, 0.03, CRATE_DK, (-0.12 + i * 0.24, h * 0.4, z + 0.005), bevel=0)
    for z in (-0.12, 0.12): box(0.03, 0.2, 0.17, CRATE_DK, (-w / 2 - 0.005, h * 0.4, z), bevel=0)
    for i in range(3): box(w * 0.98, 0.03, d * 0.3, "#f0b05a", (0, h + 0.075, (i - 1) * d * 0.33), bevel=0.012, seg=1)


def workbench(w=1.6, d=0.95, h=0.78):
    top = "#e2953f"; leg = "#b8682f"
    for i in range(3): box(w, 0.12, d / 3 - 0.015, top, (0, h - 0.12, (i - 1) * d / 3), bevel=0.03)
    box(w * 0.94, 0.12, d * 0.92, leg, (0, h - 0.24, 0), bevel=0.02)
    for x in (-1, 1):
        for z in (-1, 1): box(0.15, h - 0.13, 0.15, leg, (x * (w / 2 - 0.09), 0, z * (d / 2 - 0.09)), bevel=0.03)
    for z in (-1, 1):
        for s in (-1, 1): box(w * 0.86, 0.09, 0.06, "#cf7f38", (0, 0.27, z * (d / 2 - 0.09 + s * 0.02)), (0, 0, s * 0.33), bevel=0.015, seg=1)
    for x in (-1, 1): box(0.08, 0.1, d * 0.8, "#cf7f38", (x * (w / 2 - 0.09), 0.2, 0), bevel=0.02)
    # hand saw, block and plank on the top
    prism([(-0.32, 0), (0.3, 0.02), (0.3, 0.2), (-0.32, 0.08)], 0.03, "#d8d3e4", (-0.2, h + 0.02, 0.02), (0, 0.5, 0), bevel=0)
    box(0.2, 0.2, 0.07, "wood_dark", (0.1, h, -0.16), (0, 0.5, 0), bevel=0.02); box(0.62, 0.07, 0.18, "#f2b768", (0.25, h, 0.22), (0, -0.25, 0), bevel=0.02)


def build():
    with placed(ry=VIEW):
        with placed(AT, TURN): building()
        with placed((-3.55, 0, 1.75), TURN): big_crate()
        with placed((-0.45, 0, 3.6), TURN): workbench()
        with placed((-1.9, 0, -3.9), 0.2): crate(0.95, 0.75, 0.8)      # behind the workshop
    rim_fence(5.48, 180, 0, 62)
    bpy.context.view_layer.update()


PARTS = [dict(name="gear", build=gear, at=turn(turn(GEAR, TURN, AT), VIEW), ry=TURN + VIEW)]
ANCHORS = {}

if __name__ == "__main__":
    compare(build, PARTS, (f"{WORK}/../crops/workshop.png", 1100, 775), "expertise", (0.1, 1.5, 0), 12.4, 8.3, R)
