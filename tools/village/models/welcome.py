"""Introduction camp: canvas ridge tent, campfire, log stools, lantern crates, backpack, fence, flag pole and a street lamp.

Everything is laid out facing the picture's camera: PIC degrees round from the front of the village, low (pitch about 15).
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import lib
from lib import *
from props import *
from expertise import turn, lit, slab, reach

R = 4.7                        # pads.welcome.r
PIC = math.radians(30)
TENT, TURN = (0.7, 0, -1.2), -0.38
FIRE, POLE, LAMP = (-0.45, 0, 2.2), (2.6, 0, 0.75), (2.75, 0, -3.1)
CRATES = [((-3.1, 0, 1.1), 0.3, 1.08), ((2.95, 0, 1.95), -0.4, 0.96)]
STOOLS = [(-2.15, 0, 2.75), (1.25, 0, 2.85)]
POLE_H = 4.3
LAWN = -0.18                   # the ground round the pad

SNOW, HEM, SIDE, CANVAS_L, CANVAS_R, FLAP, ROPE, LINER = "#f3dfe2", "#fbe3cf", "#d18a3e", "#ffb53f", "#ffa836", "#ffc75e", "#c98b52", "#5e311a"
TIMBER, TIMBER_DK, RAIL, PEACH, NAVY, CREAM = "#8f4c2e", "#6d3825", "#a65c36", "#f2b27c", "#1b2b4b", "#fff2df"
HW, HD, EX, EY, TOP = 1.9, 1.5, 1.66, 0.95, 2.95       # tent: half width, half depth, eaves x/y, ridge height


# ── helpers ──────────────────────────────────────────────────────────────────
def warm(color, e):
    """Canvas with light behind it: ordinary colour plus a share e of its own glow."""
    m = mat(color, 0, 0.9 + e / 1000); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(color), 1); b.inputs["Emission Strength"].default_value = e
    return m


def tint(o, m): o.data.materials[0] = m; return o


def cloth(f, nu, nv, t, color):
    """Curved sheet f(u, v) -> point, u and v from 0 to 1, t thick."""
    bm = bmesh.new(); a, b = [], []; e = 1e-3; P_ = lambda u, v: Vector(f(u, v))
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv; p = P_(u, v); n = (P_(min(1, u + e), v) - P_(max(0, u - e), v)).cross(P_(u, min(1, v + e)) - P_(u, max(0, v - e)))
            n = n.normalized() * t if n.length else Vector((0, t, 0)); a.append(bm.verts.new(xyz(p + n / 2))); b.append(bm.verts.new(xyz(p - n / 2)))
    k = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = [k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)]; bm.faces.new([a[x] for x in q]); bm.faces.new([b[x] for x in q[::-1]])
    rim = [k(i, 0) for i in range(nu)] + [k(nu, j) for j in range(nv)] + [k(i, nv) for i in range(nu, 0, -1)] + [k(0, j) for j in range(nv, 0, -1)]
    for x, y in zip(rim, rim[1:] + rim[:1]): bm.faces.new((a[x], b[x], b[y], a[y]))
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, 0, 1, True, "cloth")


def lean(fn, p, ry, rx):
    """fn's objects tipped by rx, turned by ry, moved to p."""
    m = Matrix.Translation(xyz(p)) @ lib._rot((0, ry, 0)) @ lib._rot((rx, 0, 0))
    for o in made(fn): o.matrix_world = m @ o.matrix_world


def lantern(s=1.0, power=45, front=0.35):
    """Six-sided lantern, 0.8 m tall at s = 1, standing on y = 0."""
    with placed(s=s):
        cyl(0.2, 0.23, 0.07, "#6b4632", n=6, seg=1, bevel=0.015, smooth=False); cyl(0.21, 0.16, 0.38, "glow", (0, 0.07, 0), n=6, bevel=0, glow=1.05, smooth=False)
        ball(0.155, "glow_hot", (0, 0.24, 0), (1.12, 1, 1.12), sub=1, glow=1.1)
        for i in range(6): a = i / 6 * math.tau; tube([(math.cos(a) * 0.165, 0.06, math.sin(a) * 0.165), (math.cos(a) * 0.215, 0.46, math.sin(a) * 0.215)], 0.018, "#6b4632", n=4)
        cyl(0.24, 0.26, 0.05, "#6b4632", (0, 0.44, 0), n=6, seg=1, bevel=0.01, smooth=False); cyl(0.07, 0.29, 0.2, "#5d4a50", (0, 0.49, 0), n=6, seg=1, bevel=0.01, smooth=False)
        cyl(0.05, 0.07, 0.08, "#4a3436", (0, 0.68, 0), n=6, seg=1, bevel=0.01); tube([(math.cos(i / 8 * math.tau) * 0.06, 0.8 + math.sin(i / 8 * math.tau) * 0.06, 0) for i in range(8)], 0.013, "#4a3436", n=4, closed=True)
    lit((0, 0.3 * s, front), power, 0.12)


# ── tent, opening towards +z ─────────────────────────────────────────────────
def tent():
    sag = lambda u: math.sin(u * math.pi)
    for s in (-1, 1):
        # roof: from the ridge to the eaves, sagging a little between the poles, hem in scallops between the ropes
        def roof(u, v, s=s, o=0.24):
            z = (HD + o) * (2 * u - 1); x = s * (EX + 0.14) * v; d = 0.05 * sag(v) * (0.6 + 0.4 * sag(u)) + 0.05 * v * abs(math.sin(u * 2 * math.pi))
            return (x, TOP - 0.05 * sag(u) - (TOP - EY + 0.16) * v - d + 0.05, z)
        cloth(roof, 8, 5, 0.07, warm(SNOW, 0.05))
        for z in (0.0, 1.0): tint(tube([roof(z, v / 6) for v in range(7)], 0.052, HEM, n=6), warm(HEM, 0.12))      # rolled hem along the gable
        # low side wall, flared out to the ground
        cloth(lambda u, v, s=s: (s * (EX - 0.05 + (HW - EX + 0.05) * v - 0.05 * sag(u * 2 % 1) * (1 - v)), EY - 0.08 - (EY - 0.1) * v, HD * (2 * u - 1)), 8, 2, 0.05, warm(SIDE, 0.12))
        slab([(s * 1.5, 0.75, -HD + 0.1), (s * 1.5, 0.75, HD - 0.12), (0, TOP - 0.4, HD - 0.12), (0, TOP - 0.4, -HD + 0.1)][::s], 0.02, LINER, 0)
        slab([(s * 1.7, 0.03, -HD + 0.1), (s * 1.7, 0.03, HD - 0.12), (s * 1.5, 0.75, HD - 0.12), (s * 1.5, 0.75, -HD + 0.1)][::s], 0.02, LINER, 0)
        # front: canvas from the wall to the opening, then the flap folded back over it
        w, h = 0.8, 2.62; c = warm(CANVAS_L if s < 0 else CANVAS_R, 0.42)
        def front(u, v, s=s):
            y = 0.02 + (h - 0.02) * v; out = HW - (HW - EX) * min(1, y / EY) if y < EY else EX * (TOP - y) / (TOP - EY); a = w * (1 - v); return (s * (a + (max(out, a) - a) * u), y, HD + 0.035 * math.sin(u * 5) * (1 - v))
        cloth(front, 4, 5, 0.045, c)
        def flap(u, v, s=s): a = (1 - v) ** 0.9; return (s * (w * (1 - v) - 0.03 + 0.46 * a * u), 0.03 + (h - 0.05) * v, HD + 0.05 + a * (0.17 * math.sin(u * math.pi * 0.95) + 0.03 * math.sin(u * 11)))
        cloth(flap, 5, 6, 0.03, warm(FLAP, 0.5))
        tube([(s * (w + 0.42), 0.05, HD + 0.07), (s * HW, 0.05, HD + 0.03), (s * HW, 0.05, -HD)], 0.04, "#b06a2c", n=6)
        for z in (-1, 1):
            a, b = (s * (EX + 0.13), EY - 0.06, z * (HD + 0.14)), (s * (HW + 0.4), 0.1, z * (HD + 0.45)); tube([a, b], 0.024, ROPE, n=6)
            box(0.09, 0.26, 0.09, TIMBER, (b[0], 0, b[2]), (0, 0, s * -0.35), bevel=0.02, seg=1)
    slab([(HW, 0.02, -HD), (-HW, 0.02, -HD), (-EX, EY, -HD), (0, TOP - 0.05, -HD), (EX, EY, -HD)], 0.04, warm(SIDE, 0.1), 0.015)       # closed back, laced up the middle
    tube([(0, 0.05, -HD - 0.06), (0, TOP - 0.25, -HD - 0.06)], 0.025, "#9a5a2e", n=6)
    for y in (0.45, 0.95, 1.45, 1.95): tube([(-0.13, y, -HD - 0.06), (0.13, y + 0.06, -HD - 0.06)], 0.02, FLAP, n=4)
    box(2 * HW - 0.15, 0.03, 2 * HD - 0.05, "#7a4322", bevel=0); box(1.5, 0.12, 1.9, "#b5652f", (0, 0.03, -0.3), bevel=0.05)                        # groundsheet, bedroll
    slab([(-1.7, 0.05, -HD + 0.12), (1.7, 0.05, -HD + 0.12), (1.5, 0.75, -HD + 0.12), (0, TOP - 0.4, -HD + 0.12), (-1.5, 0.75, -HD + 0.12)], 0.02, LINER, 0)
    cyl(0.05, 0.05, 2 * HD + 0.74, "wood_dark", (0, TOP - 0.06, -HD - 0.37), (math.pi / 2, 0, 0), n=8, bevel=0.015)
    lit((0, 0.9, 0.3), 22, 0.25, "#ff9a3c"); lit((0, 1.2, HD + 1.2), 25, 0.35)


# ── camp ─────────────────────────────────────────────────────────────────────
def campfire():
    """Stone ring, ember bed and crossed logs. The flames are added live at ANCHORS['fire']."""
    lathe([(0.02, 0.17), (0.35, 0.17), (0.62, 0.13), (0.74, 0.0)], warm("#a84a20", 0.25), n=20)
    n = 11
    for i in range(n):
        a = (i + 0.25 * (i * 7 % 3 - 1) * 0.5) / n * math.tau; k = (i * 37 % 10) / 10
        with placed((math.cos(a) * 0.86, 0, math.sin(a) * 0.86), -a + 0.2 * (k - 0.5)):
            box(0.36, 0.25 + 0.08 * k, 0.38 + 0.08 * k, ["#bd8565", "#a87356", "#cc9674"][i % 3], bevel=0.085, seg=2, taper=0.8)
    for i in range(4):
        a = i / 4 * math.pi + 0.3
        cyl(0.075, 0.085, 0.95, "#5c3521", (-math.cos(a) * 0.46, 0.2 + 0.035 * i, math.sin(a) * 0.46), (0, a, -math.pi / 2 + 0.04), n=9, bevel=0.02)
        for s in (-1, 1): cyl(0.055, 0.055, 0.02, "#d99a5c", (math.cos(a) * 0.478 * s, 0.2 + 0.035 * i + (0.019 if s > 0 else 0), -math.sin(a) * 0.478 * s), (0, a, -math.pi / 2 * s), n=9, bevel=0)
    for i in range(7): a = i * 2.4; ball(0.06, "#ff8a2a", (math.cos(a) * 0.05 * i, 0.17, math.sin(a) * 0.05 * i), sub=1, glow=0.9)
    lit((0, 1.0, 0), 240, 0.25, "#ff9a45")


def stool(h=0.56, r=0.5):
    """Length of log with bark and growth rings."""
    up = (-math.pi / 2, 0, 0); n = 30
    prism([(math.cos(i / n * math.tau) * r * (1 + (0.035 if i % 3 else -0.05)), math.sin(i / n * math.tau) * r * (1 + (0.035 if i % 3 else -0.05))) for i in range(n)], h, "#a3603a", (0, h / 2, 0), up, bevel=0.02, seg=1)
    for i, (q, c) in enumerate([(0.92, "#ecc197"), (0.7, "#d9a878"), (0.64, "#ecc197"), (0.42, "#d9a878"), (0.36, "#ecc197"), (0.12, "#cf9c6c")]):
        cyl(r * q, r * q, 0.012, c, (0.012 * i, h - 0.004 + 0.005 * i, 0.008 * i), n=16, bevel=0)


def camp_crate(w=1.2, h=0.78, d=0.95):
    """Planked box in a frame, boards across the lid."""
    fr, pl, dk = "#bd7442", "#b06a40", "#6b3d29"
    box(w - 0.1, h - 0.04, d - 0.1, dk, (0, 0.02, 0), bevel=0)
    for i in range(4): y = 0.09 + i * (h - 0.16) / 4; box(w - 0.04, (h - 0.16) / 4 - 0.008, d - 0.04, pl if i % 2 else "#bb7548", (0, y, 0), bevel=0.012, seg=1)
    for x in (-1, 1):
        for z in (-1, 1): box(0.13, h, 0.13, fr, (x * (w / 2 - 0.045), 0, z * (d / 2 - 0.045)), bevel=0.02, seg=1)
        for y in (0.02, h - 0.14): box(0.05, 0.12, d - 0.16, fr, (x * (w / 2 - 0.005), y, 0), bevel=0.012, seg=1)
    for z in (-1, 1):
        for y in (0.02, h - 0.14): box(w - 0.16, 0.12, 0.05, fr, (0, y, z * (d / 2 - 0.005)), bevel=0.012, seg=1)
    for i in range(3): box(w + 0.08, 0.075, (d + 0.08) / 3 - 0.015, ["#c98449", "#bb7740", "#d08d51"][i], (0, h, (i - 1) * (d + 0.08) / 3), bevel=0.018)


def backpack():
    """Standing on y = 0, pocket and straps towards +z."""
    g, gd, tan = "#5d7a35", "#4c682c", "#c9874a"
    box(0.7, 0.86, 0.4, g, (0, 0.03, 0), bevel=0.15, seg=3); box(0.75, 0.3, 0.48, "#6b8a3e", (0, 0.72, 0.01), bevel=0.13, seg=3)
    box(0.5, 0.36, 0.16, gd, (0, 0.1, 0.24), bevel=0.07, seg=3); box(0.53, 0.13, 0.19, "#6b8a3e", (0, 0.38, 0.235), bevel=0.05)
    for s in (-1, 1):
        box(0.15, 0.4, 0.28, gd, (s * 0.38, 0.1, 0), bevel=0.065, seg=2)
        tube([(s * 0.19, 1.025, -0.12), (s * 0.19, 1.03, 0.12), (s * 0.19, 0.95, 0.25), (s * 0.19, 0.72, 0.265), (s * 0.19, 0.5, 0.345), (s * 0.19, 0.2, 0.335)], 0.032, tan, n=6)
        box(0.12, 0.1, 0.05, "#e8c58c", (s * 0.19, 0.6, 0.29), bevel=0.015, seg=1)
        tube([(s * 0.2, 0.85, -0.18), (s * 0.24, 0.7, -0.34), (s * 0.26, 0.35, -0.34), (s * 0.24, 0.12, -0.2)], 0.04, tan, n=6)      # shoulder straps
    cyl(0.15, 0.15, 0.86, "#d97f5e", (-0.43, 1.13, -0.04), (0, 0, -math.pi / 2), n=14, bevel=0.03)                                  # rolled mat
    for s in (-1, 1):
        cyl(0.158, 0.158, 0.05, tan, (s * 0.24 - 0.025, 1.13, -0.04), (0, 0, -math.pi / 2), n=14, bevel=0)
        for q, c in ((0.11, "#b8634a"), (0.07, "#d97f5e")): cyl(q, q, 0.01, c, (s * (0.43 + (0.12 - q) * 0.06) - 0.005, 1.13, -0.04), (0, 0, -math.pi / 2), n=12, bevel=0)


def flag_pole():
    cyl(0.2, 0.26, 0.14, "stone_dark", n=12, bevel=0.04); cyl(0.055, 0.08, POLE_H - 0.1, TIMBER_DK, (0, 0.1, 0), n=12)
    for y in (POLE_H - 0.2, POLE_H - 1.35): cyl(0.085, 0.085, 0.09, "#a8623a", (0, y, 0), n=12, seg=1)
    ball(0.12, mat("#e8b266", 0, 0.4, 0.3), (0, POLE_H + 0.06, 0), sub=2)


# ── round the pad ────────────────────────────────────────────────────────────
def leaf(l, w, up, color):
    """Arched leaf growing along +z."""
    cloth(lambda u, v: ((v - 0.5) * w * math.sin(math.pi * (0.06 + 0.9 * u) ** 0.8), l * up * (1.5 * u - 0.75 * u * u) + 0.12 * w * abs(2 * v - 1), l * u * math.sqrt(max(0.1, 1 - up * up * 0.4))), 3, 2, 0.035, color)


def flower(p, s, rx, ry):
    n = 30; r = lambda a: 0.16 * s * (0.4 + 0.6 * abs(math.cos(2.5 * a)) ** 0.5)
    prism([(math.cos(i / n * math.tau) * r(i / n * math.tau), math.sin(i / n * math.tau) * r(i / n * math.tau)) for i in range(n)], 0.03, warm("#fff6ec", 0.12), p, (rx, ry, 0), bevel=0)
    d = lib._rot((rx, ry, 0)) @ Vector((0, -0.012, 0)); ball(0.05 * s, "#ffbf3f", (p[0] + d.x, p[1] + d.z, p[2] - d.y), sub=1)


def clump(x, z, s=1.0, blooms=4, seed=0):
    """Leafy tuft with white five-petal flowers, on the lawn."""
    with placed((x, LAWN, z), seed * 1.3, s):
        for i in range(9):
            with placed((0, 0, 0), i * 2.4): leaf(0.4 + 0.05 * (i * 7 % 4), 0.42, 0.55 + 0.12 * (i % 4), ["#5aa84c", "#46924a", "#74bb55"][i % 3])
        ball(0.2, "#2f7434", (0, 0.1, 0), (1.1, 0.8, 1.1), sub=1)
    reach_ = 0.34 * s
    for i in range(blooms):
        a = seed + i * math.tau / blooms; q = reach_ * (0.8 + 0.3 * (i % 2)); flower((x + math.cos(a) * q, LAWN + s * (0.5 - 0.05 * (i % 3)), z + math.sin(a) * q), s * (1 - 0.1 * (i % 2)), -0.85 + 0.2 * math.sin(a), 0.4 * math.cos(a))


def surroundings():
    """An even row of flowers along the outside of the front rim, clear of roads and paths."""
    for i, deg in enumerate(range(98, 171, 12)):
        clump(math.cos(math.radians(deg)) * 5.75, math.sin(math.radians(deg)) * 5.75, (1.1, 0.9)[i % 2], (4, 3)[i % 2], i)


def pad():
    """What stands on the paving."""
    with placed(TENT, TURN): tent()
    with placed(FIRE): campfire()
    for i, p in enumerate(STOOLS):
        with placed(p, i * 2.0): stool()
    for p, ry, s in CRATES:
        with placed(p, ry, s): camp_crate()
        with placed((p[0], 0.855 * s, p[2]), ry): lantern(0.95, 30)
    lean(backpack, turn((1.2, 0, HD + 0.42), TURN, TENT), TURN + 0.25, -0.14)
    with placed(POLE): flag_pole()
    with placed(LAMP): street_lamp(3.1, power=0); lit((0.4, 2.1, -0.2), 80, 0.3)


def build():
    with placed(ry=PIC): pad(); surroundings()
    rim_fence(4.36, 180, 1.9, 78)
    bpy.context.view_layer.update()


PARTS = []
ANCHORS = {"fire": turn((FIRE[0], 0.32, FIRE[2]), PIC), "flag_intro": turn((POLE[0], POLE_H - 0.2, POLE[2]), PIC)}


# ── preview ──────────────────────────────────────────────────────────────────
def clear_of_village(objs):
    """The surroundings may not touch roads, river, lamps, pines, gate or the next pad."""
    L = json.load(open(os.path.join(ROOT, "app", "village", "scene", "layout.json"))); c = L["pads"]["welcome"]
    pts = [(c["x"] + q.x, c["z"] - q.y) for o in objs if o.type == "MESH" for q in (o.matrix_world @ v.co for v in o.data.vertices)]
    def seg(p, a, b): dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)
    round_ = [(x, z, 0.4) for x, z, h in L["lamps"]] + [(x, z, h * 0.3) for x, z, h in L["pines"]] + [(q["x"], q["z"], q["r"] + (0.44 if q is c else 1)) for q in (*L["pads"].values(), L["plaza"])]
    lines = [(q["a"], q["b"], q["w"] / 2 + 0.46) for q in L["roads"].values()] + [(a, b, w["w"] / 2 + 0.6) for w in L["rivers"] for a, b in zip(w["pts"], w["pts"][1:])]
    for p in pts:
        assert all(math.hypot(p[0] - x, p[1] - z) > r for x, z, r in round_) and all(seg(p, a, b) > w for a, b, w in lines), f"something is in the way at {p}"
        assert abs(p[0] - L["gate"][0]) > 7.5 or abs(p[1] - L["gate"][1]) > 2.2, f"in the gate at {p}"


def stage():
    """Stand-ins for the ground, the road, the live flames and the flag."""
    box(60, 0.1, 60, "#77788a", (0, LAWN - 0.1, 0), bevel=0); cyl(R, R, 0.16, "paving", (0, -0.16, 0), n=64, bevel=0)
    for i in range(40):
        a = i / 40 * math.tau
        with placed((math.cos(a) * (R + 0.23), LAWN, math.sin(a) * (R + 0.23)), -a): box(0.46, 0.25, 0.75, "#cfa9b0", bevel=0.03)
    with placed(ry=math.radians(44)): box(6, 0.16, 2.5, "paving_light", (R + 3.2, LAWN + 0.02, 0), bevel=0)
    x, y, z = ANCHORS["fire"]
    for r, h, c in ((0.38, 1.3, "#ff7420"), (0.26, 0.95, "#ffb032"), (0.14, 0.6, "#fff0a8")): cyl(0.001, r, h, c, (x + (0.4 - r) * 0.4, y, z + (0.4 - r) * 1.2), n=7, bevel=0, glow=1)
    x, y, z = ANCHORS["flag_intro"]; prism([(0, 0), (1.7, 0), (1.3, -0.55), (1.7, -1.1), (0, -1.1)], 0.03, "#ea5748", (x, y, z), bevel=0)


if __name__ == "__main__":
    from thumbs import snap
    reset(); objs = made(pad); far = reach(objs); print("reach on the pad", round(far, 2), "of", R); assert far <= R, "leaves the pad"
    def outside():
        with placed(ry=PIC): surroundings()
    reset(); objs = made(outside); bpy.context.view_layer.update(); clear_of_village(objs)
    reset(); objs = made(build); far = reach(objs); print("reach with surroundings", round(far, 2)); assert far <= R + 2
    print("tris", tris())
    if os.environ.get("TRIS_ONLY"):
        for fn in (tent, campfire, stool, camp_crate, lantern, backpack, flag_pole, surroundings, street_lamp): reset(); fn(); print(fn.__name__, tris())
    if os.environ.get("TRIS_ONLY"): sys.exit()
    stage(); crop = f"{WORK}/../crops/"; want = os.environ.get("VIEWS", "low,site,over,back").split(","); f = lambda n: f"{WORK}/camp_{n}.png"
    if "low" in want: snap(f("low"), (0, 1.75, 0), 12.4, 30, 14, 44, (832, 594)); print(sheet(crop + "camp.png", [f("low")], f("low_sheet"), 594))
    if "site" in want: print(snap(f("site"), (0, 0.97, 0), 7.97, 18, 16.4, 76, (960, 540)))      # the website's own stop: journey.ts, at("welcome", ...)
    if "over" in want: snap(f("over"), (0, 1.9, 0), 28, 8.5, 40, 24, (640, 480)); print(sheet(crop + "intro.png", [f("over")], f("over_sheet"), 480))
    if "back" in want: print(sheet(snap(f("120"), (0, 1.6, 0), 14, 120, 24, 44, (560, 420)), [snap(f(str(y)), (0, 1.6, 0), 14, y, 24, 44, (560, 420)) for y in (210, 300)], f("back_sheet"), 420))
