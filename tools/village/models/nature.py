"""Everything between the districts: pines, rocks, trees, shrubs, cottages, bridges, waterfall and the mountain ring on the horizon."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import lib
from lib import *
import props
from achievements import far

SNOW, GREEN, BARK = "#fff4f8", "#2f9a38", "#7c3f28"
ROCK_TOP, ROCK_SIDE, ROCK_FOOT, NAVY = "#d3cfec", "#576a9b", "#34456f", "#152a48"
WOOD, WOOD_LIGHT, WOOD_DARK = "#bd6c3e", "#e69352", "#9a5232"


# ── pine ─────────────────────────────────────────────────────────────────────
def skirt(rings, color, n=32, lobes=8, phase=0.0, name="skirt"):
    """Rings of (radius, y, how much the lobes push out, how far they droop), lofted from bottom to top."""
    bm = bmesh.new(); loops = []
    for rad, y, out, droop in rings:
        loop = []
        for i in range(n):
            t = i / n * math.tau; c = math.cos(lobes * t + phase) + 0.35 * math.sin(3 * t + phase * 2)
            loop.append(bm.verts.new(xyz((math.cos(t) * rad * (1 + out * c), y - droop * c, math.sin(t) * rad * (1 + out * c)))))
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    return lib._obj(bm, color, (0, 0, 0), (0, 0, 0), 0, 0, 1, True, name)


def pine():
    """Snowy pine, 5 m tall, three scalloped tiers and a snow tip like the reference."""
    cyl(0.27, 0.4, 1.75, BARK, n=10, bevel=0, smooth=False)
    # radius, lip, green height, then the snow's middle and top as (radius, y)
    tiers = ((1.5, 1.3, 0.88, (1.24, 2.4), (0.8, 2.52)), (1.13, 2.42, 0.78, (0.88, 3.27), (0.45, 3.43)), (0.72, 3.36, 0.7, (0.44, 4.38), (0.0, 5.0)))
    for k, (r, y, g, mid, top) in enumerate(tiers):
        ph = k * 1.9; d = 0.05 * (0.6 + r * 0.4)
        skirt([(r * 0.2, y + 0.16, 0, 0), (r * 0.9, y, 0.035, d), (r, y + g * 0.36, 0.045, d), (r * 0.955, y + g * 0.78, 0.03, d), (r * 0.6, y + g * 0.95, 0, 0)], GREEN, phase=ph, name="pine_green")
        e = y + g
        skirt([(r * 0.8, e - 0.04, 0.03, d), (r * 0.985, e - 0.13, 0.04, d * 1.5), (*mid, 0.015, d * 0.3), (*top, 0, 0)], SNOW, phase=ph + 0.25, name="pine_snow")


# ── rocks ────────────────────────────────────────────────────────────────────
def rock_mat(color, foot):
    """Rock colour that darkens towards the foot of each stone (the height is stored on its vertices)."""
    m = mat(color, 0, 0.9); nt = m.node_tree
    if len(nt.nodes) > 2: return m
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "height"; mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*srgb(foot), 1); mix.inputs["B"].default_value = (*srgb(color), 1)
    nt.links.new(at.outputs["Fac"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def boulder(seed, w, h=None, d=None, mats=None):
    """Chiselled rock, w metres wide: long leaning side planes under a pale, broadly faceted top."""
    rnd = random.Random(seed * 7919 + 13); h = h or w * rnd.uniform(0.52, 0.68); d = d or w * rnd.uniform(0.82, 1.0); bm = bmesh.new()
    n, turn = rnd.choice((6, 7, 7, 8)), rnd.random() * 6.28; lean = rnd.uniform(-0.05, 0.05) * w
    for i in range(n):
        t = turn + (i + rnd.uniform(-0.2, 0.2)) / n * math.tau; k = rnd.uniform(0.93, 1.0); s = rnd.uniform(0.62, 0.76) - min(0.08, 0.04 * h / w); y = 1 - min(rnd.uniform(0.2, 0.4) if i % 2 else rnd.uniform(0.12, 0.3), rnd.uniform(0.12, 0.26) * w / h)
        bm.verts.new(xyz((math.cos(t) * k * w / 2, -0.12 * min(h, 2), math.sin(t) * k * d / 2)))
        bm.verts.new(xyz((math.cos(t) * s * w / 2 + lean, y * h, math.sin(t) * s * d / 2)))
    px, pz, a = rnd.uniform(-0.1, 0.1) * w + lean, rnd.uniform(-0.14, 0.04) * d, rnd.random() * 3.14; q = rnd.uniform(0.05, 0.12) * w
    for e, y in ((-1, 1.0), (1, rnd.uniform(0.94, 0.99))): bm.verts.new(xyz((px + e * q * math.cos(a), y * h, pz + e * q * math.sin(a))))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(7), verts=bm.verts, edges=bm.edges)
    top, side = mats or (rock_mat(ROCK_TOP, ROCK_TOP), rock_mat(ROCK_SIDE, ROCK_FOOT))
    o = lib._obj(bm, side, (0, 0, 0), (0, 0, 0), 0, 0, 1, False, "rock"); me = o.data; me.materials.append(top)
    for f in me.polygons: f.material_index = int(f.normal.z > 0.5)
    tone = me.attributes.new("height", "FLOAT", "POINT")
    for v in me.vertices: tone.data[v.index].value = max(0, min(1, v.co.z / (0.8 * h)))
    rim, faces = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE"), {}
    for f in me.polygons:
        for k in f.edge_keys: faces.setdefault(k, []).append(f.material_index)
    for e in me.edges: rim.data[e.index].value = float(len(set(faces.get(e.key, [0]))) == 2)
    m = o.modifiers.new("edges", "BEVEL"); m.width = min(0.09, w * 0.022); m.segments = 1; m.limit_method = "WEIGHT"; m.material = 1
    return o


# ── trees, shrubs, flowers ───────────────────────────────────────────────────
def autumn_tree(h=5.0, seed=1):
    """Coral-red dome of rounded clumps on a dark forked trunk, h metres tall."""
    rnd = random.Random(seed)
    with placed(s=h / 5):
        for a, l, b in ((0, 2.3, 0.3), (0.9, 2.2, 1.05), (-0.95, 2.1, 0.95), (0.3, 2.0, -0.9)):
            tube([(0, 0, 0), (a * 0.1, 0.8, b * 0.1), (a * 0.6, 1.6, b * 0.6), (a, 1.2 + l * 0.8, b)], 0.15, "#43283a", n=6)
        cyl(0.2, 0.34, 1.0, "#43283a", n=8, bevel=0)
        n = 58
        for i in range(n):
            y = 1 - 1.36 * (i + 0.5) / n; t = i * 2.39996 + rnd.uniform(-0.25, 0.25); q = math.sqrt(max(0, 1 - y * y)); k = rnd.uniform(0.8, 1.05); r = rnd.uniform(0.46, 0.76)
            ball(r, ("#ee6a4c", "#e35a45", "#f58160", "#e45c45")[i * 7 % 4], (math.cos(t) * q * 2.3 * k, 2.4 + y * 1.9 * k, math.sin(t) * q * 2.3 * k), (1, 0.86, 1), sub=2, jitter=0.07, seed=i + seed * 50)
        ball(2.1, "#b23c30", (0, 2.5, 0), (1, 0.8, 1), sub=2)


def shrub(h=1.5, kind=None, seed=1):
    """tree = stacked green tiers on a trunk, cypress = slim cone, bush = round clump, sprout = clover leaves by the water."""
    kind = kind or ("tree" if h > 1.7 else "bush"); rnd = random.Random(seed)
    if kind == "tree":
        with placed(s=h / 3):
            cyl(0.17, 0.24, 0.7, BARK, n=8, bevel=0)
            for k, (r, y, t) in enumerate(((0.95, 0.5, 1.1), (0.72, 1.15, 1.0), (0.46, 1.82, 1.18))):
                skirt([(0.1, y + 0.1, 0, 0), (r * 0.8, y, 0.05, 0.06), (r, y + 0.26, 0.055, 0.06), (r * 0.76, y + 0.58, 0.04, 0.03), (0.02, y + t, 0, 0)], ("#6fa03e", "#7fb04a", "#93c25a")[k], n=24, lobes=6, phase=k * 2.1)
    elif kind == "cypress":
        with placed(s=h / 1.8):
            cyl(0.09, 0.12, 0.3, BARK, n=7, bevel=0)
            for i in range(17):
                y = 0.32 + i * 0.078; r = 0.36 * (1 - i / 19) ** 0.8; t = i * 2.4
                ball(max(0.12, r * 0.8), "#a3c04c" if i % 3 else "#7ba545", (math.cos(t) * r * 0.5, y + 0.1, math.sin(t) * r * 0.5), (1, 1.25, 1), sub=1, jitter=0.08, seed=i, smooth=False)
    elif kind == "sprout":
        with placed(s=h / 1.5):
            for x, z, s in ((-0.3, 0.05, 1.0), (0.35, 0.2, 0.82), (0.05, -0.3, 0.65)):
                tube([(x, -0.05, z), (x * 1.15, 0.5 * s, z), (x * 1.3, 1.1 * s, z)], 0.045, "#7d8a3c", n=6)
                for i in range(4): t = i / 4 * math.tau + s * 3; ball(0.3 * s, "#74b352" if i % 2 else "#a3cc58", (x * 1.3 + math.cos(t) * 0.26 * s, 1.16 * s + 0.05 * (i % 2), z + math.sin(t) * 0.26 * s), (1, 0.42, 1), sub=2, jitter=0.05, seed=i)
    else:
        clump(h, "#5c9447", "#74ac56", rnd)


def clump(h, dark, light_, rnd, n=22):
    r = h * 0.62
    ball(r * 0.86, dark, (0, h * 0.42, 0), (1, 0.62, 1), sub=2)
    for i in range(n):
        y = 1 - (i + 0.5) / n; t = i * 2.39996; q = math.sqrt(1 - y * y * 0.96); k = rnd.uniform(0.17, 0.24) * h
        ball(k, light_ if i % 3 else dark, (math.cos(t) * q * r * 0.86, h * 0.2 + y * h * 0.62, math.sin(t) * q * r * 0.86), (1, 0.86, 1), sub=2, jitter=0.08, seed=i, smooth=False)


def flower_bush(h=1.5, seed=1, colors=("#ff8088", "#ff9a84", "#f96f86"), n=11):
    """Leafy dome studded with pink blossoms."""
    rnd = random.Random(seed); clump(h * 0.92, "#4b8038", "#79a848", rnd, 20); r = h * 0.62
    for i in range(12):   # broad leaves drooping round the foot
        t = i / 12 * math.tau; ball(0.17 * h, "#92bd4c" if i % 2 else "#64994a", (math.cos(t) * r * 0.92, h * 0.13, math.sin(t) * r * 0.92), (1, 0.62, 1), sub=1, jitter=0.1, seed=i)
    for i in range(n):
        y = 0.94 - 0.78 * i / (n - 1); t = i * 2.39996 + 0.9 + seed; q = math.sqrt(1 - y * y); s = 0.13 * h * rnd.uniform(0.9, 1.25)
        c = Vector((math.cos(t) * q * r * 1.02, h * 0.22 + y * h * 0.68, math.sin(t) * q * r * 1.02)); u = Vector((math.cos(t) * q, y, math.sin(t) * q)).normalized()
        a = u.cross(Vector((0, 1, 0.01))).normalized(); b = u.cross(a)
        for k in range(5): e = a * math.cos(k * 1.2566) + b * math.sin(k * 1.2566); ball(s * 0.72, colors[i % len(colors)], c + e * s * 0.5, sub=1)
        ball(s * 0.62, colors[(i + 1) % len(colors)], c + u * s * 0.42, sub=1)


# ── cottages ─────────────────────────────────────────────────────────────────
def dark_window(w, h, p, ry=0.0):
    with placed(p, ry):
        box(w + 0.14, h + 0.14, 0.07, "#8d6058", (0, -0.07, 0.01), bevel=0.015); box(w, h, 0.05, "#4b4766", (0, 0, 0.035), bevel=0)
        box(0.04, h, 0.03, "#8d6058", (0, 0, 0.06), bevel=0); box(w, 0.04, 0.03, "#8d6058", (0, h / 2 - 0.02, 0.062), bevel=0)


def door(w, h, p, ry=0.0):
    with placed(p, ry):
        box(w + 0.2, h + 0.1, 0.09, "#7a4a40", (0, 0, 0.01), bevel=0.02)
        for i in range(3): box(w / 3 - 0.02, h, 0.06, "#96584a", ((i - 1) * w / 3, 0, 0.045), bevel=0.012, seg=1)
        ball(0.045, "gold", (w * 0.32, h * 0.48, 0.1), sub=1); box(w + 0.4, 0.09, 0.4, "#b39aa6", (0, 0, 0.2), bevel=0.025)


def cottage(seed=0):
    """Snow-roofed cottage, gable to +z. Variants: 0 lit double doors, 1 stone with a plain door, 2 long with a cream chimney."""
    v = seed % 3; w, l, hw, rise = ((3.2, 3.9, 1.8, 1.62), (3.1, 3.5, 1.75, 1.6), (3.0, 4.2, 1.7, 1.45))[v]
    wall, trim = ("#ad7f74", "#c9977f") if v != 1 else ("#a58082", "#c39a8c")
    prism([(-w / 2, 0), (w / 2, 0), (w / 2, hw), (0, hw + rise), (-w / 2, hw)], l, wall, bevel=0.03, seg=1, name="cottage")
    box(w + 0.16, 0.2, l + 0.16, "#80708c", bevel=0.04)
    for sx in (-1, 1):
        for sz in (-1, 1): box(0.17, hw - 0.02, 0.17, trim, (sx * w / 2, 0.06, sz * l / 2), bevel=0.025, seg=1)
        for y in ((0.5, 0.86, 1.22, 1.56) if v != 1 else ()): box(0.03, 0.022, l - 0.2, "#96695f", (sx * w / 2, y, 0), bevel=0)
    for sz in (-1, 1):
        for y in ((0.5, 0.86, 1.22, 1.58, 1.94, 2.3) if v != 1 else ()): box((w if y < hw else w * (1 - (y - hw) / rise)) - 0.22, 0.022, 0.03, "#96695f", (0, y, sz * l / 2), bevel=0)
        if v == 1:   # a few raised stones
            for x, y in ((-1.2, 0.35), (1.22, 0.3), (-1.24, 1.5), (0.3, 1.86), (-0.5, 2.15), (1.15, 1.62)): box(0.3, 0.15, 0.05, "#bd9a98", (x, y, sz * l / 2), bevel=0.02, seg=1)
    # roof: wooden boards under one thick bent blanket of snow
    o, q = 0.34, rise / (w / 2); chev = lambda x, y0, y1: [(-x, hw + rise - q * x + y0), (0, hw + rise + y0), (x, hw + rise - q * x + y0), (x, hw + rise - q * x + y1), (0, hw + rise + y1), (-x, hw + rise - q * x + y1)]
    prism(chev(w / 2 + o - 0.06, 0.0, 0.14), l + 0.5, "#c08f78", bevel=0.02, seg=1, name="roof"); prism(chev(w / 2 + o, 0.13, 0.42), l + 0.66, "#c6c5ee", bevel=0.09, seg=3, name="roof_snow")
    zf, xs = l / 2 + 0.01, w / 2 + 0.01; frame = "#d99a62"
    for sz, ry in ((1, 0), (-1, math.pi)): dark_window(0.32, 0.4, (0, hw + rise * 0.38, sz * zf), ry)
    win = lambda ww, hh, p, ry=0.0, **k: window(ww, hh, p, ry, frame=frame, **{"power": 22, "sill": False, "rows": 2, **k})
    if v == 0:
        win(1.62, 1.36, (0.12, 0.2, zf), cols=2, power=50)
        for z in (-0.55, 0.5): win(0.52, 0.76, (-xs, 0.62, z), -math.pi / 2, cols=1); win(0.52, 0.76, (xs, 0.62, z), math.pi / 2, cols=1)
        door(0.75, 1.35, (-0.6, 0.1, -zf), math.pi); win(0.7, 0.7, (0.75, 0.7, -zf), math.pi)
    elif v == 1:
        for x in (-0.95, 0.95): win(0.58, 0.95, (x, 0.45, zf), cols=1)
        door(0.62, 1.4, (0, 0.05, zf)); dark_window(0.42, 0.9, (-xs, 0.4, 0.1), -math.pi / 2)
        win(0.8, 0.75, (xs, 0.62, 0), math.pi / 2); win(0.8, 0.75, (0, 0.62, -zf), math.pi)
    else:
        win(0.62, 0.78, (-0.75, 0.62, zf)); win(0.72, 1.3, (0.62, 0.16, zf), power=38)
        for z in (-0.95, 0.85): win(0.74, 0.7, (xs, 0.6, z), math.pi / 2); win(0.74, 0.7, (-xs, 0.6, z), -math.pi / 2)
        door(0.75, 1.3, (0.4, 0.1, -zf), math.pi); win(0.5, 0.6, (-0.85, 0.7, -zf), math.pi)
    if v != 1:
        x, z = (0.75, -0.9) if v == 0 else (0.62, -1.15); c = "#a892a0" if v == 0 else "#dcb4a6"; y = hw + rise - q * x
        box(0.5, 1.35, 0.5, c, (x, y, z), bevel=0.05); box(0.62, 0.14, 0.62, c, (x, y + 1.25, z), bevel=0.04); snow_slab(0.6, 0.6, 0.16, (x, y + 1.37, z), color="#e2dcf0")
    light((0.2, 0.8, zf + 1.0), 22, rad=0.4)


# ── bridge ───────────────────────────────────────────────────────────────────
def lantern(p, s=1.0, power=40, inward=1):
    with placed(p, 0.0, s):
        cyl(0.13, 0.09, 0.07, "#5a3528", n=6, bevel=0)
        cyl(0.23, 0.15, 0.42, "glow", (0, 0.07, 0), n=6, bevel=0, glow=1.05, smooth=False); cyl(0.222, 0.184, 0.2, "glow_hot", (0, 0.17, 0.0), n=6, bevel=0, glow=1.1)
        for i in range(6): t = i / 6 * math.tau; tube([(math.cos(t) * 0.152, 0.06, math.sin(t) * 0.152), (math.cos(t) * 0.232, 0.5, math.sin(t) * 0.232)], 0.016, "#8a4f2c", n=4)
        cyl(0.03, 0.235, 0.2, "#9a6038", (0, 0.49, 0), n=6, bevel=0, smooth=False); ball(0.045, "#9a6038", (0, 0.7, 0), sub=1)
        light((0, 0.05, inward * 0.36), power, "#ffb060", rad=0.25)


def bridge():
    """Arched timber bridge, 6.5 m along x, 2.9 m across, with four lantern posts."""
    half, rise, base, zs = 3.0, 0.95, 0.2, 1.2
    y = lambda x: base + rise * (1 - (x / half) ** 2); slope = lambda x: math.atan(-2 * rise * x / half ** 2)
    n = 15; step = 2 * half / n
    for i in range(n):
        x = -half + (i + 0.5) * step; r = slope(x)
        box(step / math.cos(r) - 0.03, 0.11, zs * 2 - 0.1, ("#de8650", "#cb7342", "#ea9a60")[(i * 7 + i // 3) % 3], (x, y(x) - 0.11, 0), (0, 0, r), bevel=0.025, seg=1)
        if i % 4 == 1: box(0.02, 0.012, 0.9, "#8a452b", (x, y(x) + 0.004, 0.3 if i % 8 == 1 else -0.35), (0, 0, r), bevel=0)
    xs = [-half + 2 * half * i / 16 for i in range(17)]
    for s in (-1, 1):
        prism([(x, y(x) + 0.13) for x in xs] + [(x, y(x) - 0.4 - 0.06 * (1 - (x / half) ** 2)) for x in reversed(xs)], 0.26, WOOD_LIGHT, (0, 0, s * zs), bevel=0.035, seg=2, name="stringer")
        prism([(x, y(x) - 0.3) for x in xs] + [(x, y(x) - 0.58) for x in reversed(xs)], 0.12, WOOD_DARK, (0, 0, s * (zs - 0.1)), bevel=0, name="beam")
        for e in (-1, 1):
            box(0.52, 0.95, 0.5, WOOD, (e * 3.06, -0.45, s * (zs + 0.03)), bevel=0.05); box(0.6, 0.14, 0.58, WOOD_LIGHT, (e * 3.06, 0.46, s * (zs + 0.03)), bevel=0.04)
            box(0.34, 0.75, 0.34, WOOD, (e * 3.06, 0.58, s * (zs + 0.03)), bevel=0.05, taper=0.94); snow_slab(0.42, 0.42, 0.19, (e * 3.06, 1.29, s * (zs + 0.03)), color="#ffe9df")
            x = e * 1.45; box(0.27, 1.18, 0.27, WOOD_DARK, (x, y(x) - 0.12, s * (zs + 0.02)), bevel=0.035); box(0.36, 0.1, 0.36, WOOD, (x, y(x) + 1.04, s * (zs + 0.02)), bevel=0.03)
            lantern((x, y(x) + 1.14, s * (zs + 0.02)), 1.25, inward=-s)
        box(0.16, 0.8, 0.16, WOOD_DARK, (0, y(0) - 0.05, s * zs), bevel=0.03)
        tube([(x * 1.02, y(x) + 0.68 + 0.14 * (1 - (x / half) ** 2), s * zs) for x in xs], 0.1, WOOD_LIGHT, n=8, name="handrail")
    light((0, 2.2, 0), 25, "#ffb870", rad=0.5)


# ── waterfall ────────────────────────────────────────────────────────────────
FALL = dict(width=4.0, lip=(0, 6.2, -0.6), foot=(0, 0, 0))   # where the live water goes, local to layout.waterfall; its stream arrives from z = -5
FALL_ROCKS = [  # x, z, w, h, seed: tall boulders round the gap
    (-4.0, -0.75, 3.9, 6.9, 21), (5.2, -1.5, 6.4, 7.7, 22), (3.0, -8.9, 10.6, 11.0, 23), (-2.5, -3.1, 2.1, 7.2, 30), (3.1, -4.6, 3.2, 7.6, 31), (-2.0, -7.6, 6.0, 9.0, 24),
    (8.6, -6.2, 6.0, 7.0, 25), (-6.6, -1.3, 1.5, 1.2, 26), (6.8, 2.1, 3.2, 2.3, 27), (-2.75, 1.25, 1.2, 0.6, 28), (2.9, 1.65, 1.4, 0.7, 29)]


def waterfall():
    """Rock amphitheatre; the falling sheet hangs in the gap at z = 0, 4 m wide, its lip 6.2 m up."""
    for x, z, w, h, seed in FALL_ROCKS:
        with placed((x, -0.6, z), seed * 1.3): boulder(seed, w, h + 0.6)   # standing on the bed of the pool
    for w, h, d, z in ((4.4, 6.75, 4.4, -2.9), (4.2, 3.0, 0.6, -0.75)): box(w, h, d, "#38416f", (0, -0.6, z), bevel=0.12, seg=1, name="cliff")


# ── placing on the map ───────────────────────────────────────────────────────
def lookout(p, turn):
    """What stands on a small paved circle: a bench facing the water, and a clipped tree at either side."""
    with placed((p["x"], 0.18, p["z"]), turn):
        with placed((0, 0, -1.05)): props.bench(2.0)
        for s in (-1, 1):
            with placed((s * 1.5, 0, -0.75)): props.topiary(1.5)


def build(L):
    """Everything outside the pads, exactly where layout.py planned it."""
    for i, (x, z, w) in enumerate(L["rocks"]):
        with placed((x, 0, z), i * 2.1): boulder(i + 1, w * 0.98)
    for i, (x, z, h) in enumerate(L["autumn"]):
        with placed((x, 0, z), i * 1.7): autumn_tree(h, i + 1)
    for i, (x, z, h, kind) in enumerate(L["shrubs"]):
        with placed((x, 0, z), i * 1.3): shrub(h, kind, i)
    for i, (x, z, h) in enumerate(L["flowers"]):
        with placed((x, 0, z), i * 2.2): flower_bush(h * 0.62, i % 3 + 3)
    for i, (x, z, ry) in enumerate(L["cottages"]):
        with placed((x, 0, z), ry): cottage(i)
    for x, z, ry in L["bridges"]:
        with placed((x, 0, z), ry): bridge()
    for x, z, h in L["lamps"]:
        with placed((x, 0, z)): props.street_lamp(h, 420)  # there are pairs of them
    for f in L["fences"]: props.fence(f, h=1.05)
    for x0, z0, x1, z1 in L["hedges"]: props.hedge([(x0, z0), (x1, z1)], h=0.85)
    for name, p in L["lookouts"].items():
        if name == "square": continue
        lookout(p, math.pi / 2 if p["x"] < 0 else -math.pi / 2)  # looking back over the river at the village
    with placed((L["waterfall"][0], 0, L["waterfall"][1])): waterfall()


# ── horizon ──────────────────────────────────────────────────────────────────
def fogged(color):
    """Rock colour that sinks into the navy night with distance from the village and towards the foot of the mountain."""
    m = mat(color, 0, 0.9); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; new = nt.nodes.new
    if len(nt.nodes) > 2: return m
    pos, xyz_, ln = new("ShaderNodeNewGeometry"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    flat = new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; flat.inputs[1].default_value = (1, 1, 0)
    nt.links.new(pos.outputs["Position"], flat.inputs[0]); nt.links.new(flat.outputs[0], ln.inputs[0]); nt.links.new(pos.outputs["Position"], xyz_.inputs[0])
    def ramp(src, a, b_, lo, hi):
        n = new("ShaderNodeMapRange"); nt.links.new(src, n.inputs["Value"])
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, b_, lo, hi)): n.inputs[k].default_value = v
        return n.outputs["Result"]
    top = new("ShaderNodeMath"); top.operation = "MAXIMUM"; nt.links.new(ramp(ln.outputs["Value"], 56, 84, 0.2, 0.82), top.inputs[0]); nt.links.new(ramp(xyz_.outputs["Z"], 0, 8, 1.0, 0.0), top.inputs[1])
    night = new("ShaderNodeEmission"); night.inputs[0].default_value = (*srgb(NAVY), 1)
    mix = new("ShaderNodeMixShader"); nt.links.new(top.outputs[0], mix.inputs[0]); nt.links.new(b.outputs[0], mix.inputs[1]); nt.links.new(night.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def skyline():
    """Two staggered rings of snowy mountains, radius 62-80 m, closing the horizon all the way round. World coordinates."""
    rnd = random.Random(5); mats = (fogged("#cfcbf0"), fogged("#4c5c96"))
    for n, r0, r1, h0, h1, k in ((26, 62.5, 67, 10, 14.5, 1.22), (24, 73, 80, 13.5, 18, 1.3)):
        for i in range(n):
            a = (i + rnd.uniform(-0.18, 0.18) + (0.5 if r0 > 70 else 0)) / n * math.tau; r = rnd.uniform(r0, r1); w = math.tau * r / n * k * rnd.uniform(0.95, 1.15)
            with placed((math.cos(a) * r, 0, math.sin(a) * r), -a + math.pi / 2): boulder(100 + i + int(r0), w, rnd.uniform(h0, h1), w * 0.72, mats)


LAYOUT = os.path.join(ROOT, "app", "village", "scene", "layout.json")
def _ref(name): return os.path.join(os.environ.get("VILLAGE_REF", os.path.join(WORK, "..", "crops")), name)


def show(name, ref, views, size=(640, 480), samples=16):
    print(name, "tris", tris())
    outs = [far(os.path.join(WORK, f"nat_{name}_{i}.png"), t, w, y, p, size, samples) for i, (t, w, y, p) in enumerate(views)]
    print(sheet(_ref(ref), outs, os.path.join(WORK, f"nat_{name}_sheet.png"), 480))


def preview(what):
    L = json.load(open(LAYOUT)); reset()
    if what == "pine":
        pine(); show("pine", "../work/nat_pine.png", [((0, 2.4, 0), 3.9, 0, 43), ((0, 2.4, 0), 6, 0, 5)], (480, 600))
    elif what == "rocks":
        for i, (x, z, w) in enumerate(((-3.2, 0.5, 6.6), (2.6, 0.2, 5.6), (0.2, -4.6, 5.8), (6.3, -3.2, 2.4), (5.6, 3.2, 1.8), (-6.4, -4.4, 5.0))):
            with placed((x, 0, z), i * 1.3): boulder(i + 1, w)
        with placed((-8.2, 0, 1.8)): autumn_tree(5)
        show("rocks", "rocks.png", [((-1, 1.5, 0), 17, 0, 46), ((-1, 1.5, 0), 17, 180, 30)], (700, 480))
    elif what == "bridge":
        bridge(); show("bridge", "../work/nat_bw.png", [((0, 0.6, 0), 8, -14, 43), ((0, 0.6, 0), 8, 40, 25)])
    elif what == "cottages":
        for i, (x, ry) in enumerate(((-6.5, 0.75), (0, 0.6), (6.5, -0.65))):
            with placed((x, 0, 0), ry): cottage(i)
        show("cottages", "../work/nat_m1.png", [((0, 1.6, 0), 19, 0, 31), ((0, 1.6, 0), 19, 180, 25)], (1000, 400))
    elif what == "flora":
        for i, (x, k, h) in enumerate(((-5, "tree", 3), (-3, "cypress", 1.8), (2.4, "bush", 1.5), (4.6, "sprout", 1.5))):
            with placed((x, 0, 0)): shrub(h, k, i)
        with placed((-0.6, 0, 0)): flower_bush(1.5, 3)
        with placed((-0.8, 0, -3)): flower_bush(1.24, 4, ("#e8825a", "#f09a5e", "#d97050"), 8)
        with placed((8.5, 0, -1)): autumn_tree(5)
        show("flora", "../work/nat_m2.png", [((2.2, 1.4, 0), 18, 0, 40)], (900, 420))
    elif what == "waterfall":
        waterfall(); box(4, 6.25, 0.1, mat("#2e9fd7", 0.8), (0, 0, 0), bevel=0); box(4, 0.1, 4.6, mat("#2e9fd7", 0.8), (0, 6.17, -2.3), bevel=0)
        show("waterfall", "waterfall.png", [((0.8, 4.2, -2), 22, 0, 34), ((0.8, 4.2, -2), 26, 180, 25)])
    elif what == "map":
        build(L); skyline()
        for x, z, h in L["pines"]:
            with placed((x, 0, z), x, h / 5): pine()
        for c in (*L["pads"].values(), L["plaza"]): cyl(c["r"], c["r"], 0.06, "paving_light", (c["x"], 0, c["z"]), n=40, bevel=0)
        for r in L["rivers"]:
            for a, b in zip(r["pts"], r["pts"][1:]): box(math.hypot(b[0] - a[0], b[1] - a[1]), 0.05, r["w"], "water", ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0), bevel=0)
        for r in (*L["roads"].values(), L["avenue"]): a, b = r["a"], r["b"]; box(math.hypot(b[0] - a[0], b[1] - a[1]), 0.04, r["w"], "paving_light", ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0), bevel=0)
        cyl(95, 95, 0.02, "ground", (0, -0.03, 0), n=64, bevel=0); print("map tris", tris())
        print(shoot(os.path.join(WORK, "nat_map.png"), (L["cam"]["x"], 0, 0), 81.6, 0, 40, (1120, 630), 16, False))
        print(shoot(os.path.join(WORK, "nat_horizon.png"), (6, 7, -60), 46, 12, 4, (800, 400), 16, False))


if __name__ == "__main__":
    for what in sys.argv[1:] or ["pine", "rocks", "bridge", "cottages", "flora", "waterfall", "map"]: preview(what)
