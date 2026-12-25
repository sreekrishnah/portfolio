"""Achievements: slate podium with the gold trophy, two laurel banners, benches and hedges. Origin = pad centre, pad radius 5.93."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from props import rim_fence

POLE_X, POLE_Z, FLAG_Y = 4.3, -2.3, 4.2
FLAG_W, FLAG_H, RISE = 1.62, 1.74, 0.3   # banners fly slightly upwards, away from the pole
TROPHY = (0, 2.45, 0.3)
BENCH = math.radians(58)
SLATE, SLATE_TOP, IRONWOOD, BANNER = "#70627f", "#fff0dc", "#4a3a3a", "#f0322b"


def gold(hexcol="#ffbe2e", glow=0.26, shine=0.9):
    """Polished gold. The website shows baked, unlit colour, so the gloss is painted in: two fixed highlights, front and back."""
    m = mat(hexcol, 0, 0.3); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if len(nt.nodes) > 2: return m
    geo = nt.nodes.new("ShaderNodeNewGeometry"); last = None
    def math_node(op, a, k):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op; nt.links.new(a, n.inputs[0])
        if isinstance(k, float): n.inputs[1].default_value = k
        else: nt.links.new(k, n.inputs[1])
        return n.outputs[0]
    for d in ((-0.5, 0.45, 0.8), (0.5, 0.45, -0.8)):
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = xyz(d).normalized(); nt.links.new(geo.outputs["Normal"], dot.inputs[0])
        spot = math_node("POWER", math_node("MAXIMUM", dot.outputs["Value"], 0.0), 14.0); last = math_node("MAXIMUM", spot, last) if last else spot
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = (*[c * glow for c in srgb(hexcol)], 1); mix.inputs["B"].default_value = (*[c * shine for c in srgb("#ffe27a")], 1)
    nt.links.new(last, mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    return m


def slab(w, d, h, cut, color, p, bevel=0.05, seg=2):
    """Upright block whose plan is a rectangle with cut corners."""
    a, b = w / 2, d / 2
    pts = [(-a + cut, -b), (a - cut, -b), (a, -b + cut), (a, b - cut), (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut)]
    return prism(pts, h, color, (p[0], p[1] + h / 2, p[2]), (-math.pi / 2, 0, 0), bevel=bevel, seg=seg, name="podium")


def podium_block(w, d, h, p, cut=0.3):
    slab(w, d, h - 0.16, cut, SLATE, p, 0.05)
    slab(w + 0.05, d + 0.05, 0.2, cut + 0.01, SLATE_TOP, (p[0], p[1] + h - 0.2, p[2]), 0.075, 3)


def star(r, depth, color, p, r2=0.5, ry=0.0):
    pts = [(math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * r2), math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * r2)) for i in range(10)]
    return prism(pts, depth, color, p, (0, ry, 0), bevel=min(0.05, depth * 0.45), seg=2, name="star")


def leaf(l, w, color, p, rz, depth=0.05, flip=0.0):
    pts = [(0, 0), (w * 0.5, l * 0.32), (w * 0.42, l * 0.65), (0, l), (-w * 0.42, l * 0.65), (-w * 0.5, l * 0.32)]
    return prism(pts, depth, color, p, (0, flip, rz), bevel=0, name="leaf")


def laurel(s, color, z=0.0, depth=0.05, wave=lambda x: 0.0, cx=0.0, cy=0.0, tilt=0.0):
    """Horseshoe wreath, about 2s tall, open at the top, in the xy plane."""
    for side in (-1, 1):
        at = lambda d: (side * math.cos(math.radians(d)) * s * 0.72, math.sin(math.radians(d)) * s * 0.9)
        put = lambda q, dz=0.0: (cx + q[0], cy + q[1] + tilt * q[0], z + dz + wave(cx + q[0]))
        stem = [at(d) for d in range(-84, 46, 16)]
        tube([put(q) for q in stem], s * 0.03, "gold", n=4, name="stem").data.materials[0] = color
        for i in range(5):
            a = -70 + i * 26; dirn = math.radians(a * 0.8)
            for out in (-1, 1): leaf(s * (0.42 if out > 0 else 0.34), s * 0.2, color, put(at(a), 0.004), side * (dirn - out * math.radians(36)), depth)
        leaf(s * 0.4, s * 0.19, color, put(at(44)), side * math.radians(28), depth)


def trophy():
    """Gold cup, 2.45 m tall. Pivot = underside of its foot."""
    g, deep = gold(), gold("#ff9c14", 0.32, 0.4)
    lathe([(0, 0), (0.55, 0), (0.6, 0.05), (0.6, 0.17), (0.55, 0.23), (0.43, 0.24), (0.4, 0.31), (0.27, 0.4), (0.19, 0.52), (0.17, 0.63), (0.25, 0.67), (0.27, 0.73), (0.22, 0.79)], g, n=28)
    lathe([(0.2, 0.8), (0.4, 0.87), (0.6, 1.01), (0.74, 1.21), (0.81, 1.45), (0.84, 1.75), (0.86, 2.02), (0.92, 2.1), (0.93, 2.19), (0.88, 2.25), (0.79, 2.24), (0.75, 2.16)], g, n=32)
    lathe([(0.77, 2.2), (0.74, 1.98), (0.62, 1.8), (0.3, 1.72), (0, 1.7)], deep, n=32, name="cup_inside")  # a shallow bowl: from above the cup must look solid, not hollow
    for s in (-1, 1):
        pts = [(0.82, 1.9), (0.95, 2.02), (1.12, 2.05), (1.27, 1.97), (1.35, 1.81), (1.34, 1.62), (1.24, 1.44), (1.08, 1.29), (0.92, 1.2), (0.7, 1.16)]
        tube([(s * x, y, 0) for x, y in pts], 0.125, "gold", n=8, name="handle").data.materials[0] = g
    for ry in (0, math.pi):
        with placed((0, 0, 0), ry): star(0.24, 0.08, mat("#fff0b4", 1.0), (0, 1.6, 0.815), 0.62)


def banner(side):
    """Red cloth hanging from its top inner corner; side = +1 flies towards +x."""
    wave = lambda x: 0.09 * math.sin(abs(x) / FLAG_W * math.tau * 0.85)
    nx, ny, bm = 12, 9, bmesh.new()
    def grid(z):
        g = []
        for j in range(ny + 1):
            v = j / ny
            row = []
            for i in range(nx + 1):
                u = i / nx; x = side * u * FLAG_W * (1 - 0.05 * math.sin(math.pi * v))
                y = -v * FLAG_H + RISE * u - 0.06 * math.sin(math.pi * u) * (1 - 2 * v)
                row.append(bm.verts.new(xyz((x, y, wave(x) + z))))
            g.append(row)
        return g
    f, k = grid(0.014), grid(-0.014)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((f[j][i], f[j + 1][i], f[j + 1][i + 1], f[j][i + 1])); bm.faces.new((k[j][i], k[j][i + 1], k[j + 1][i + 1], k[j + 1][i]))
    edge = lambda g: g[0] + [r[-1] for r in g[1:]] + g[-1][-2::-1] + [r[0] for r in g[-2:0:-1]]
    ef, eb = edge(f), edge(k)
    for i in range(len(ef)): j = (i + 1) % len(ef); bm.faces.new((ef[i], ef[j], eb[j], eb[i]))
    import lib
    m = mat(BANNER); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb("#e8362f"), 1); b.inputs["Emission Strength"].default_value = 0.35  # reads red in the dusk
    o = lib._obj(bm, m, (0, 0, 0), (0, 0, 0), 0, 0, 1, True, "cloth")
    o.modifiers.new("edges", "EDGE_SPLIT").split_angle = math.radians(50)
    for z in (0.03, -0.03): laurel(0.52, gold("#ffcf5a", 0.35), z, 0.03, wave, side * FLAG_W * 0.5, -FLAG_H * 0.5 + RISE / 2, side * RISE / FLAG_W)


def flag_left(): banner(1)
def flag_right(): banner(-1)


def pole(x, side):
    """Banner pole with cross-arms towards the middle of the pad."""
    g = gold("#ffb43a", 0.3)
    with placed((x, 0, POLE_Z)):
        box(0.52, 0.16, 0.52, "#4c4664", bevel=0.04); box(0.38, 0.34, 0.38, "#433d59", (0, 0.14, 0), bevel=0.05)
        cyl(0.095, 0.12, 4.1, IRONWOOD, (0, 0.46, 0), n=12)
        cyl(0.15, 0.13, 0.1, "#3e3340", (0, 4.5, 0), n=12); ball(0.19, g, (0, 4.72, 0), (1, 0.9, 1)); cyl(0.02, 0.08, 0.1, g, (0, 4.86, 0), n=8, bevel=0)
        l, a = math.hypot(FLAG_W + 0.2, RISE), math.atan2(RISE, FLAG_W)
        for y in (FLAG_Y + 0.05, FLAG_Y - FLAG_H - 0.06):
            tube([(0, y, 0), (side * math.cos(a) * l, y + math.sin(a) * l, 0)], 0.026, IRONWOOD, n=8)
            ball(0.08, g, (side * math.cos(a) * l, y + math.sin(a) * l, 0), sub=1); cyl(0.14, 0.14, 0.12, "#3e3340", (0, y - 0.06, 0), n=12)


def leafy_wall(r, a0, a1, w=0.5, h=0.62):
    """Clipped curved hedge: one swept body whose skin is broken into small leaf facets."""
    import random
    rnd, bm = random.Random(int(a0 * 7 + a1)), bmesh.new()
    prof = [(-0.5, 0), (-0.52, 0.3), (-0.5, 0.62), (-0.42, 0.9), (-0.18, 1.02), (0.12, 1.02), (0.4, 0.92), (0.5, 0.64), (0.52, 0.32), (0.5, 0)]
    n = round(math.radians(abs(a1 - a0)) * r / 0.17); rings = []
    for i in range(n + 1):
        end = 0.86 if i in (0, n) else 1; a = math.radians(a0 + (a1 - a0) * i / n); ring = []
        for j, (u, v) in enumerate(prof):
            k = 0.042 if 0 < j < len(prof) - 1 else 0
            q, y, t = r + u * w * end + (rnd.random() - 0.5) * k * 1.4, v * h * end + (rnd.random() - 0.5) * k * 1.6, a + (rnd.random() - 0.5) * k / r
            ring.append(bm.verts.new(xyz((math.cos(t) * q, y, math.sin(t) * q))))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for j in range(len(prof) - 1): bm.faces.new((p[j], q[j], q[j + 1])); bm.faces.new((p[j], q[j + 1], p[j + 1]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    import lib
    o = lib._obj(bm, "#86a035", (0, 0, 0), (0, 0, 0), 0, 0, 1, False, "hedge")
    for c in ("#688a2f", "#a4b647"): o.data.materials.append(mat(c))
    for f in o.data.polygons: f.material_index = rnd.choice((0, 0, 1, 1, 2) if f.center.z > h * 0.55 else (0, 1, 1))


def bench(x, z, ry):
    """Heavy plank bench without a back."""
    with placed((x, 0, z), ry):
        for sx in (-1, 1):
            box(0.3, 0.56, 0.78, "#5f4d63", (sx * 0.86, 0, 0), bevel=0.05); box(0.38, 0.1, 0.86, "#524258", (sx * 0.86, 0, 0), bevel=0.03)
        for sz in (-1, 1): box(2.26, 0.17, 0.1, "#c06c3a", (0, 0.42, sz * 0.42), bevel=0.03)
        for i in range(3): box(2.3, 0.14, 0.3, "#f2a060" if i != 1 else "#e8935a", (0, 0.66, (i - 1) * 0.312), bevel=0.04)
        for sx in (-1, 1):
            for i in (-1, 1): ball(0.03, "#7a4327", (sx * 0.86, 0.8, i * 0.312), (1, 0.4, 1), sub=1)


def build():
    # podium: centre, sides, star block
    podium_block(2.4, 1.5, 2.45, (0, 0, 0.3)); podium_block(1.62, 1.7, 1.52, (-1.86, 0, 0.3)); podium_block(1.62, 1.7, 1.52, (1.86, 0, 0.3)); podium_block(2.5, 1.0, 1.44, (0, 0, 1.56))
    star(0.6, 0.12, gold("#ffc235", 0.34), (0, 0.66, 2.11)); star(0.2, 0.05, mat("#ffe08a", 1.0), (0, 0.66, 2.18), 0.6)
    # back of the podium: framed gold laurel over two plaques
    box(1.5, 1.4, 0.07, "#4f4a72", (0, 0.62, -0.475), bevel=0.03); laurel(0.46, gold("#ffae1c", 0.3), -0.53, 0.05, cy=1.34); star(0.2, 0.06, gold("#ffae1c", 0.3), (0, 1.36, -0.53), 0.55)
    for x in (-1.86, 1.86):
        box(0.95, 0.56, 0.06, "#4f4a72", (x, 0.56, -0.575), bevel=0.02); box(0.78, 0.4, 0.05, gold("#e89a2a", 0.15), (x, 0.64, -0.605), bevel=0.02)
        for i in range(3): box(0.56 - i * 0.1, 0.045, 0.02, "#7a4a1c", (x, 0.9 - i * 0.1, -0.633), bevel=0)
    pole(-POLE_X, 1); pole(POLE_X, -1)
    for s in (-1, 1):
        bench(s * 4.45 * math.cos(BENCH), 4.45 * math.sin(BENCH), s * (math.pi / 2 - BENCH))   # along the rim, looking at the podium
        leafy_wall(5.56, *((6, 41) if s > 0 else (139, 174)))
        light((s * 2.75, 1.7, 3.0), 26, rad=0.3); light((s * 1.7, 1.1, 5.0), 14, rad=0.3)
    rim_fence(5.48, 90, 2.9, 44); rim_fence(5.48, 270, 1.9, 82)   # the rim is closed all round: fence, hedges, fence; open for road and footpath
    light((0, 3.7, 2.2), 60, "#ffc46a", rad=0.4)


PARTS = [dict(name="trophy", build=trophy, at=TROPHY, ry=0.0),
         dict(name="flag_ach_left", build=flag_left, at=(-POLE_X + 0.13, FLAG_Y, POLE_Z), ry=0.0),
         dict(name="flag_ach_right", build=flag_right, at=(POLE_X - 0.13, FLAG_Y, POLE_Z), ry=0.0)]
ANCHORS = dict(trophy_glow=(0, 4.0, 0.3), podium_star=(0, 0.66, 2.2))


def far(path, target, width, yaw, pitch, size=(640, 480), samples=24):
    """lib.shoot from the website's real distance (108 m), so previews have the picture's flat perspective."""
    k, r = 46 / width, bpy.context.scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x = r.border_min_y = 0.5 - 0.5 / k; r.border_max_x = r.border_max_y = 0.5 + 0.5 / k
    return shoot(path, target, 46, yaw, pitch, (round(size[0] * k), round(size[1] * k)), samples)


def preview(views):
    reset(); build()
    for q in PARTS:
        with placed(q["at"], q["ry"]): q["build"]()
    print("tris", tris())
    ref = os.environ.get("VILLAGE_REF", os.path.join(WORK, "..", "crops"))
    outs = [far(os.path.join(WORK, f"ach_{y}.png"), (0.05, 1.25, 0) if y == 0 else (0, 1.9, 0), 12.5, y, p, (640, 448)) for y, p in views]
    print(sheet(os.path.join(ref, "achievements.png"), outs[:1], os.path.join(WORK, "ach_sheet.png"), 620))
    if len(outs) > 1: print(sheet(outs[1], outs[2:], os.path.join(WORK, "ach_around.png"), 420))


if __name__ == "__main__":
    preview(((0, 34),) if "front" in sys.argv else ((0, 34), (90, 25), (180, 25), (270, 25)))
