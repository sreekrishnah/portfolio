"""Terrain, pads, kerbs, paving, roads and river beds. World coordinates; paving lies at y = PAVED, terrain at y = 0.

Every mesh carries two UV maps: "pave" (metres, drives the paving patterns) and "atlas" (metres times the texel weight of
the surface, which build.py only has to pack). Shaders use world coordinates: everything ends up in the baked picture.
"""
import json, math, os, random, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")]
import numpy as np
from lib import *
from mathutils import geometry

PAVED, NAVY = 0.18, "#152a48"
INNER, OUTER = 50.0, 86.0             # radius of the detailed terrain and of the whole disc
MASK = 56.0                           # half the width of the painted lawn mask
KERB = 0.46                           # width of the kerb stones
BANK = (1.6, 2.3)                     # bank stones, metres from the middle of a 3.6 m river


# ── colours ──────────────────────────────────────────────────────────────────
LIT = (0.664, 0.564, 0.77)            # what lib.dusk() gives a white floor
def lit(hexcol):
    """Albedo (linear rgba) that looks like hexcol on the ground under the dusk light."""
    return (*[min(0.88, c / l) for c, l in zip(srgb(hexcol), LIT)], 1)


class Shade:
    """Small node-graph builder: s("Kind", {input: value or socket}, attribute=...) returns the first output."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.nt = self.m.node_tree
        self.pos = self("NewGeometry", out="Position")
    def __call__(self, kind, inputs={}, out=0, **attrs):
        n = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in attrs.items(): setattr(n, k, v)
        for k, v in inputs.items():
            if isinstance(v, bpy.types.NodeSocket): self.nt.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n.outputs[out]
    def math(self, op, a, b=0.0): return self("Math", {0: a, 1: b}, operation=op)
    def ramp(self, v, a, b, lo=0.0, hi=1.0): return self("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": lo, "To Max": hi}, interpolation_type="SMOOTHSTEP")
    def noise(self, scale, detail=2.0, vec=None): return self("TexNoise", {"Vector": vec or self.pos, "Scale": scale, "Detail": detail})
    def mix(self, f, a, b): return self("MixRGB", {0: f, 1: a, 2: b})
    def uv(self): return self("UVMap", uv_map="pave")
    def lawn(self, channel):
        """Painted mask: 0 = lawn, 1 = fallen snow."""
        at = self("Mapping", {"Vector": self.pos, "Location": (0.5, 0.5, 0), "Scale": (0.5 / MASK, 0.5 / MASK, 0)})
        n = self.nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images["lawn_mask"]; n.extension = "EXTEND"; self.nt.links.new(at, n.inputs[0])
        return self("SeparateColor", {0: n.outputs[0]}, out=channel)
    def done(self, color, rough=0.9):
        """Surface colour that sinks into the navy night beyond the village."""
        b = self.nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = 0.25
        self.nt.links.new(color, b.inputs["Base Color"])
        flat = self("VectorMath", {0: self.pos, 1: (1, 1, 0)}, operation="MULTIPLY")
        far = self.ramp(self("VectorMath", {0: flat}, out="Value", operation="LENGTH"), 31, 53)
        night = self("Emission", {0: (*srgb(NAVY), 1)})
        self.nt.links.new(self("MixShader", {0: far, 1: b.outputs[0], 2: night}), self.nt.nodes["Material Output"].inputs[0])
        return self.m


def grass(s):
    n = s.mix(s.ramp(s.noise(0.45), 0.35, 0.65), lit("#566049"), lit("#6d6e4d"))
    return s.mix(s.ramp(s.noise(5.0, 4.0), 0.42, 0.68, 0, 0.4), n, lit("#43523c"))


def flags(s, scale, vec=None, width=0.02):
    """(joint mask, random value per stone) of irregular flagstones."""
    v = vec or s.pos; v = s("VectorMath", {0: v, 1: s("VectorMath", {0: s("TexNoise", {"Vector": v, "Scale": 0.6}, out="Color"), 1: (0.35, 0.35, 0)}, operation="MULTIPLY")}, operation="ADD")
    edge = s("TexVoronoi", {"Vector": v, "Scale": scale, "Randomness": 0.85}, out="Distance", feature="DISTANCE_TO_EDGE", voronoi_dimensions="2D")
    cell = s("TexVoronoi", {"Vector": v, "Scale": scale, "Randomness": 0.85}, out="Color", voronoi_dimensions="2D")
    return s.ramp(edge, width * 0.4 * scale, width * scale, 1, 0), s("SeparateColor", {0: cell})


def terrain_mat():
    s = Shade("terrain")
    c = s.mix(s.ramp(s.noise(0.09), 0.35, 0.65), lit("#7a748e"), lit("#8b84a0"))
    c = s.mix(s.ramp(s.noise(0.3, 3.0), 0.45, 0.75, 0, 0.6), c, lit("#918fad"))
    joint, cell = flags(s, 0.3, width=0.035)
    faint = s.math("MULTIPLY", joint, s.ramp(s.noise(0.13), 0.48, 0.62, 0, 0.3))
    c = s.mix(faint, c, lit("#5f5b78"))
    c = s.mix(s.lawn(0), c, grass(s))
    return s.done(s.mix(s.math("MULTIPLY", s.lawn(1), 0.5), c, lit("#a09dbd")))


def pad_mat():
    s = Shade("pad"); joint, cell = flags(s, 0.62, width=0.03)
    c = s.mix(cell, lit("#93869c"), lit("#a392a4"))
    c = s.mix(s.ramp(s.noise(0.7, 3.0), 0.4, 0.7, 0, 0.5), c, lit("#b09aa6"))
    c = s.mix(s.math("MULTIPLY", joint, s.ramp(s.noise(0.35), 0.35, 0.6, 0.2, 0.6)), c, lit("#6d627b"))
    return s.done(s.mix(s.lawn(0), c, grass(s)))


def brick_mat(name, w, h, dark, pale, accent, share, joint="#7c6680", offset=0.5):
    """Rows of small bricks across a road; `share` of them are much lighter."""
    s = Shade(name); wob = s("VectorMath", {0: s("TexNoise", {"Vector": s.pos, "Scale": 1.3}, out="Color"), 1: (0.07, 0.07, 0)}, operation="MULTIPLY")
    v = s("VectorMath", {0: s.uv(), 1: wob}, operation="ADD")
    def bricks(a, b, m): return s("TexBrick", {"Vector": v, "Color1": a, "Color2": b, "Mortar": m, "Scale": 1.0, "Mortar Size": 0.014, "Mortar Smooth": 0.35, "Brick Width": w, "Row Height": h}, offset=offset)
    c = bricks(lit(dark), lit(pale), lit(joint))
    middle = s.ramp(s.math("ABSOLUTE", s("SeparateXYZ", {0: s.uv()})), 0.3, 0.75, share * 3, share * 0.4) if share else 0.0  # most of them along the middle
    lucky = s.math("GREATER_THAN", s.math("ADD", bricks((0, 0, 0, 1), (1, 1, 1, 1), (0, 0, 0, 1)), middle), 1.0)
    c = s.mix(s.math("MULTIPLY", lucky, 0.75), c, lit(accent))
    return s.done(s.mix(s.ramp(s.noise(0.8, 3.0), 0.35, 0.7, 0, 0.35), c, lit(pale)), 0.8)


def slab_mat():
    s = Shade("plaza_middle"); joint, cell = flags(s, 1.4, width=0.022)
    c = s.mix(cell, lit("#c4a5ac"), lit("#d3b2b4"))
    return s.done(s.mix(s.math("MULTIPLY", joint, 0.6), c, lit("#8b7383")), 0.8)


def stone_mat(name, a, b, side):
    """One tint per stone, weathered; the faces towards the terrain are darker."""
    s = Shade(name); one = s("NewGeometry", out="Random Per Island")
    c = s.mix(one, lit(a), lit(b)); c = s.mix(s.ramp(s.noise(2.2, 3.0), 0.4, 0.75, 0, 0.3), c, lit(side))
    up = s("SeparateXYZ", {0: s("NewGeometry", out="Normal")}, out=2)
    return s.done(s.mix(s.ramp(up, 0.2, 0.75), lit(side), c), 0.85)


# ── meshes ───────────────────────────────────────────────────────────────────
def surface(name, verts, faces, material, weight=1.0, pave=None, atlas=None):
    """Mesh from three.js points. pave / atlas: uv per vertex, or per corner in face order; default = seen from above, in metres."""
    me = bpy.data.meshes.new(name); me.from_pydata([xyz(v) for v in verts], [], faces); me.materials.append(material)
    idx = [l.vertex_index for l in me.loops]
    for layer, uv, k in (("pave", pave, 1), ("atlas", atlas, weight)):
        if uv is None: uv = [(v[0], -v[2]) for v in verts]
        data = me.uv_layers.new(name=layer).data; per_vertex = len(uv) == len(verts)
        for i, v in enumerate(idx): q = uv[v if per_vertex else i]; data[i].uv = (q[0] * k, q[1] * k)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def walk(pts, closed=False):
    """(length, at) of a polyline; at(s) = point and left-hand normal."""
    pts = [*pts, pts[0]] if closed else pts; cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(s):
        i = min(max(int(np.searchsorted(cum, s)) - 1, 0), len(pts) - 2); a, b = pts[i], pts[i + 1]; l = cum[i + 1] - cum[i]; t = (s - cum[i]) / l
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
    return cum[-1], at


def row(pts, d0, d1, top, material, step=0.6, closed=False, bottom=-0.03, weight=2.0, cut=0.035, gap=0.025, seed=1, name="kerb", caps=False):
    """Bevelled stones laid end to end along pts, from d0 to d1 metres left of it. top(x, z) = height of a stone's upper face, None = leave it out."""
    rnd = random.Random(seed); length, at = walk(pts, closed); n = max(1, round(length / step)); V, F, A = [], [], []
    marks = [(i + (rnd.uniform(-0.12, 0.12) if 0 < i < n else 0)) * length / n for i in range(n + 1)]
    for a, b in zip(marks, marks[1:]):
        (x, z), (nx, nz) = at((a + b) / 2); y = top(x + nx * (d0 + d1) / 2, z + nz * (d0 + d1) / 2)
        if y is None: continue
        in_ = math.copysign(cut, d1 - d0); prof = [(d0, bottom), (d0, y - cut), (d0 + in_, y), (d1 - in_, y), (d1, y - cut), (d1, bottom)]
        run = [0.0]
        for p, q in zip(prof, prof[1:]): run.append(run[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        k, a, b, shift = len(V), a + gap / 2, b - gap / 2, len(V) * 0.06 if caps else 0
        for s, drop in ((a, -1), (a, 0), (b, 0), (b, 1)) if caps else ((a, 0), (b, 0)):  # caps close the ends, unrolled beside the top
            (px, pz), (ux, uz) = at(s)
            for (d, h), v in zip(prof, run): V.append((px + ux * d, bottom if drop else h, pz + uz * d)); A.append((s + shift + drop * (h - bottom), v))
        F += [(k + q * 6 + j, k + q * 6 + j + 1, k + q * 6 + 7 + j, k + q * 6 + 6 + j) for q in range(3 if caps else 1) for j in range(5) if q == 1 or not caps or 0 < j < 4]
    if V: return _up(surface(name, V, F, material, weight, atlas=A))


def _up(o):
    """Turns every face so that the closed side of a stone row looks outwards."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set()
    for f in bm.faces:  # recalc may turn a whole open strip inside out
        if f in seen: continue
        isle, todo = [], [f]; seen.add(f)
        while todo:
            g = todo.pop(); isle.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); todo.append(h)
        if sum(g.normal.z * g.calc_area() for g in isle) < 0: bmesh.ops.reverse_faces(bm, faces=isle)
    bm.to_mesh(o.data); bm.free(); return o


def strip(name, mid, half, y, material, weight):
    """Road surface along mid (x, z) with half its width at every point. pave: across, along."""
    V, P, s = [], [], 0.0
    for i, (p, h) in enumerate(zip(mid, half)):
        a, b = mid[max(i - 1, 0)], mid[min(i + 1, len(mid) - 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
        if i: s += math.hypot(p[0] - mid[i - 1][0], p[1] - mid[i - 1][1])
        for k in (-1, 1): V.append((p[0] + nx * h * k, y, p[1] + nz * h * k)); P.append((h * k, s))
    return _up(surface(name, V, [(i, i + 1, i + 3, i + 2) for i in range(0, len(V) - 2, 2)], material, weight, P))


def ring(name, c, r0, r1, y, material, weight, bricks=None, n=72):
    """Flat ring (a disc if r0 = 0). pave: metres along the ring, stretched so that a whole number of bricks fits; metres outwards."""
    arcs = [(math.cos(i / n * math.tau), math.sin(i / n * math.tau)) for i in range(n)]
    if not r0: return _up(surface(name, [(c["x"] + r1 * a, y, c["z"] + r1 * b) for a, b in arcs], [tuple(range(n))], material, weight))
    V = [(c["x"] + r * a, y, c["z"] + r * b) for r in (r0, r1) for a, b in arcs]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; turn = bricks or (r0 + r1) * math.pi
    P = [q for i in range(n) for q in ((i / n * turn, 0), ((i + 1) / n * turn, 0), ((i + 1) / n * turn, r1 - r0), (i / n * turn, r1 - r0))]
    return _up(surface(name, V, F, material, weight, P))


def course(pts, closed=False, n=10):
    """The centripetal Catmull-Rom curve three.js draws the water along."""
    P = [Vector(p) for p in pts]; m = len(P); out = []
    get = lambda i: P[i % m] if closed else (P[i] if 0 <= i < m else (2 * P[0] - P[1] if i < 0 else 2 * P[-1] - P[-2]))
    for i in range(m if closed else m - 1):
        a, b, c, d = (get(i + k) for k in (-1, 0, 1, 2)); t0, t1, t2 = (max((q - p).length, 1e-6) ** 0.5 for p, q in ((a, b), (b, c), (c, d)))
        u = ((b - a) / t0 - (c - a) / (t0 + t1) + (c - b) / t1) * t1; v = ((c - b) / t1 - (d - b) / (t1 + t2) + (d - c) / t2) * t1
        for k in range(n): t = k / n; out.append(b + u * t + (-3 * b + 3 * c - 2 * u - v) * t * t + (2 * b - 2 * c + u + v) * t ** 3)
    return [tuple(p) for p in (out if closed else [*out, P[-1]])]


# ── plan ─────────────────────────────────────────────────────────────────────
def far_from(x, z, line):
    """Distance of numpy points to a polyline."""
    d = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az; t = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * dx, z - az - t * dz))
    return d


def _odd(q, poly):
    """Is q inside the polygon?"""
    odd = False
    for (x1, z1), (x2, z2) in zip(poly, [*poly[1:], poly[0]]):
        if (z1 > q.y) != (z2 > q.y) and q.x < (x2 - x1) * (q.y - z1) / (z2 - z1) + x1: odd = not odd
    return odd


def paint(L):
    """Mask picture: red = lawn, green = drifted snow. x to the right, -z upwards, like Blender's ground plane."""
    n = 1024; g = (np.arange(n) + 0.5) / n * 2 * MASK - MASK; x, y = np.meshgrid(g, g); z = -y
    ease = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    rnd = np.random.default_rng(3)
    def cloud(cells):  # two turned layers hide the grid of the value noise
        return 0.5 * layer(cells, 0.6) + 0.5 * layer(cells * 1.3, 2.1)
    def layer(cells, turn):
        cells = int(cells * 1.5); u = (g[None, :] * math.cos(turn) - g[:, None] * math.sin(turn)) / MASK / 3 + 0.5; v = (g[None, :] * math.sin(turn) + g[:, None] * math.cos(turn)) / MASK / 3 + 0.5
        k = rnd.random((cells + 3, cells + 3)); i, j = (u * cells).astype(int), (v * cells).astype(int); f, h = u * cells - i, v * cells - j; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
        return ((k[j, i] * (1 - f) + k[j, i + 1] * f) * (1 - h) + (k[j + 1, i] * (1 - f) + k[j + 1, i + 1] * f) * h - 0.5) * 1.3 + 0.5
    wob = (cloud(28) - 0.5) * 2; c = L["plaza"]; gx, gz = L["gate"]
    lawn = ease(np.hypot(x - c["x"], z - c["z"]) + wob * 1.6, 15.5, 10.5) * 0.9
    front = ease(np.abs(x - gx) + wob * 1.5, 13.0, 9.5) * ease(z + wob, 19.0, 23.0); near = ease(np.abs(x - gx) + wob * 0.6, 6.5, 4.2) * ease(z, 14, 17)
    lawn = np.maximum(lawn, np.maximum(front, near) * 1.0)
    fine = cloud(70)
    for p in L["pads"].values():
        r = np.hypot(x - p["x"], z - p["z"]); a = np.arctan2(z - p["z"], x - p["x"]) - math.atan2(c["z"] - p["z"], c["x"] - p["x"]); a = np.abs((a + math.pi) % math.tau - math.pi)
        rim = ease(r + (fine - 0.5) * 0.9, p["r"] - 1.7, p["r"] - 1.1) * ease(a, 0.42, 0.65) * ease(cloud(34), 0.42, 0.6)
        lawn = np.where(r < p["r"] - 0.2, rim * 0.85, lawn)
    snow = ease(cloud(16) * 0.6 + cloud(48) * 0.4, 0.56, 0.72) * (1 - lawn)
    im = bpy.data.images.new("lawn_mask", n, n, float_buffer=True, is_data=True)
    im.pixels.foreach_set(np.stack([lawn, snow, 0 * x, 0 * x + 1], -1).astype(np.float32).ravel()); im.update(); im.pack()


# ── the ground ───────────────────────────────────────────────────────────────
def terrain(L, rivers, pool, roads):
    """Flat snow with holes where paving and water lie; a gentle terrace brings it level with the paving under the gate."""
    V, E, gate = [], [], L["gate"]
    def loop(pts): k = len(V); V.extend(Vector(p) for p in pts); E.extend((k + i, k + (i + 1) % len(pts)) for i in range(len(pts)))
    def circle(x, z, r, n): loop([(x + math.cos(i / n * math.tau) * r, z + math.sin(i / n * math.tau) * r) for i in range(n)])
    pads = [*L["pads"].values(), L["plaza"]]
    for p in pads: circle(p["x"], p["z"], p["r"] - 0.15, 48)
    circle(0, 0, INNER, 72); circle(0, 0, OUTER, 72)
    def outline(mid, half):
        side = lambda k: [(p[0] + n[0] * h * k, p[1] + n[1] * h * k) for p, h, n in ((p, h, _normal(mid, i)) for i, (p, h) in enumerate(zip(mid, half)))]
        loop([*side(1), *reversed(side(-1))])
    for mid, half in roads: outline(mid, [h - 0.15 for h in half])
    for c in rivers: outline(c, [1.95] * len(c))
    loop(pool)
    for w, d in GATE_TERRACE: loop([(gate[0] + sx * w, gate[1] + sz * d) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    vs, _, fs, *_ = geometry.delaunay_2d_cdt(V, E, [], 1, 1e-4)
    mid = np.array([[sum(vs[i][k] for i in f) / 3 for k in (0, 1)] for f in fs]); x, z = mid[:, 0], mid[:, 1]
    keep = np.ones(len(fs), bool)
    for p in pads: keep &= np.hypot(x - p["x"], z - p["z"]) > p["r"] - 0.16
    for m, half in roads:
        for a, b, h, k in zip(m, m[1:], half, half[1:]): keep &= ~np.array([_odd(q, _quad(a, b, h - 0.15, k - 0.15)) for q in (Vector(p) for p in mid)])
    for c in rivers:  # only beside the course: ground beyond its two ends stays
        ahead = lambda p, q: (x - p[0]) * (q[0] - p[0]) + (z - p[1]) * (q[1] - p[1]) > 0
        keep &= ~((far_from(x, z, c) <= 1.94) & ahead(c[0], c[1]) & ahead(c[-1], c[-2]))
    keep &= ~np.array([_odd(Vector(p), pool) for p in mid]); r = np.hypot(x, z)
    def height(p):
        a, b = GATE_TERRACE; t = max((abs(p[0] - gate[0]) - a[0]) / (b[0] - a[0]), (abs(p[1] - gate[1]) - a[1]) / (b[1] - a[1])); return (PAVED - 0.01) * min(1, max(0, 1 - t))
    ground = terrain_mat(); verts = [(p.x, height(p), p.y) for p in vs]
    for name, pick, w in (("terrain", keep & (r < INNER), 0.95), ("far", keep & (r >= INNER), 0.16)):
        fs2 = [f for f, k in zip(fs, pick) if k]; used = sorted({i for f in fs2 for i in f}); at = {v: i for i, v in enumerate(used)}
        _up(surface(name, [verts[i] for i in used], [tuple(at[i] for i in f) for f in fs2], ground, w))


GATE_TERRACE = ((7.3, 2.3), (8.6, 3.6))   # half sizes of the level part and of the foot of its slope
def _normal(mid, i):
    a, b = mid[max(i - 1, 0)], mid[min(i + 1, len(mid) - 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); return (b[1] - a[1]) / l, -(b[0] - a[0]) / l
def _quad(a, b, h, k):
    l = math.hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
    return [(a[0] + n[0] * h, a[1] + n[1] * h), (b[0] + n[0] * k, b[1] + n[1] * k), (b[0] - n[0] * k, b[1] - n[1] * k), (a[0] - n[0] * h, a[1] - n[1] * h)]


def build(L):
    L = dict(L, pads={**L["pads"], **L["lookouts"]})  # lookouts are paved like small pads
    paint(L)
    P0, (gx, gz), av = L["plaza"], L["gate"], L["avenue"]
    kerb = stone_mat("kerb", "#c4a0aa", "#dfb7b6", "#978095"); wide = stone_mat("kerb_avenue", "#d6acb2", "#eec6c6", "#978095"); bank = stone_mat("bank", "#847d98", "#8f88a3", "#4b4a6c")
    road = brick_mat("road", 0.7, 0.56, "#a88fa4", "#bf9fac", "#d6b0b0", 0.09); avenue = brick_mat("avenue", 0.66, 0.58, "#867ba6", "#9b8cb2", "#c4a3ae", 0.06, "#6d5b78", 0.12)
    rings = brick_mat("rings", 0.95, 0.6, "#9c8ba8", "#ae99b0", "#dcbab6", 0); edging = brick_mat("edging", 0.6, 1.0, "#c4a4ae", "#d8b6b6", "#f0ccbc", 0, "#8f7688"); pad = pad_mat()
    # roads: [(middle line, half widths)], each reaching under the kerb rings at its ends
    lines = []
    for k, r in L["roads"].items():
        if k == "gate": continue
        p = L["pads"][k]; dx, dz = p["x"] - P0["x"], p["z"] - P0["z"]; l = math.hypot(dx, dz); q = lambda t: (P0["x"] + dx / l * t, P0["z"] + dz / l * t)
        lines.append(([q(P0["r"] - 0.3), q(l - p["r"] + 0.3)], [r["w"] / 2] * 2))
    lines += [([tuple(w["a"]), tuple(w["b"])], [w["w"] / 2] * 2) for w in L["paths"]]
    g, end = L["roads"]["gate"], 66.0
    lines.append(([g["a"], (gx + (g["a"][0] - gx) * 0.22, 16.1), (gx, 19.2), (gx, 34), (gx, end)], [g["w"] / 2, g["w"] / 2, *[av["w"] / 2] * 3]))
    discs = [(P0, 0.215), *((p, 0.25) for p in L["pads"].values())]
    gate_at = lambda x, z, c: any(far_from(np.array(x), np.array(z), [m[0], m[1]]) < h[0] - 0.15 for m, h in lines) and math.hypot(x - c["x"], z - c["z"]) < c["r"] + 1
    for i, (mid, half) in enumerate(lines):
        big = i == len(lines) - 1
        if big: strip("road", mid[:2], half[:2], PAVED, road, 2.1); strip("avenue", [mid[1], mid[2], mid[3], (gx, 48)], [half[1], half[2], half[3], half[4]], PAVED, avenue, 2.1); strip("avenue_far", [(gx, 48), (gx, end)], half[-2:], PAVED, avenue, 0.6)
        else: strip("road", mid, half, PAVED, road, 2.1)
        for side in (-1, 1):
            edge = [(p[0] + n[0] * h * side, p[1] + n[1] * h * side) for p, h, n in ((p, h, _normal(mid, j)) for j, (p, h) in enumerate(zip(mid, half)))]
            clear = lambda x, z: None if any(math.hypot(x - c["x"], z - c["z"]) < c["r"] + 0.27 for c, _ in discs) else PAVED + 0.03
            # stones start exactly at the ring, so the row is cut to the free length first
            free = _between(edge, side, [c for c, _ in discs]); row(free, 0, -side * (0.62 if big else KERB), clear, wide if big else kerb, 0.74 if big else 0.56, seed=i * 2 + side, weight=1.9)
    # kerb rings; where a road comes in the stones lie level with it
    for i, (c, up) in enumerate(discs):
        r = c["r"]; loop = [(c["x"] + math.cos(a / 96 * math.tau) * (r + 0.05), c["z"] + math.sin(a / 96 * math.tau) * (r + 0.05)) for a in range(96)]
        row(loop, 0, -KERB - 0.02, lambda x, z: PAVED + 0.015 if gate_at(x, z, c) else up, kerb, 0.62 if c is P0 else 0.74, True, gap=0.018, seed=40 + i, weight=2.0, name="ring")
        if c is P0: continue
        ring("pad", c, 0, r - 0.86, PAVED, pad, 2.0); ring("band", c, r - 0.86, r - 0.3, PAVED, edging, 2.0, round((r - 0.6) * math.tau / 0.6) * 0.6)
    ring("middle", P0, 0, 2.55, PAVED, slab_mat(), 2.3)
    for i in range(4): a, b = 2.55 + i * 0.6, 3.15 + i * 0.6; ring("ring", P0, a, b, PAVED, rings, 2.3, round((a + b) * math.pi / 0.95) * 0.95)
    ring("band", P0, 4.95, P0["r"] - 0.3, PAVED, edging, 2.2, round(5.2 * math.tau / 0.6) * 0.6)
    # pale stepping stones down the middle of the avenue
    pale = stone_mat("pale", "#d3aca8", "#e8bfae", "#a78796"); z, k = 14.6, 0
    V, F = [], []
    def tile(pts, y):
        mx, mz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); a, n = len(V), len(pts)
        for s, h in ((1, PAVED), (1, y - 0.012), (0.955, y)): V.extend((mx + (p[0] - mx) * s, h, mz + (p[1] - mz) * s) for p in pts)
        F.extend((a + q * n + j, a + q * n + (j + 1) % n, a + (q + 1) * n + (j + 1) % n, a + (q + 1) * n + j) for q in (0, 1) for j in range(n)); F.append(tuple(a + 2 * n + j for j in range(n)))
    middle = lambda z: gx + (g["a"][0] - gx) * 0.22 * max(0, (19.2 - z) / 3.1) if z < 19.2 else gx
    while z < 58:
        x = middle(z); big = z > gz + 1.2; w, h = (0.52, 0.31) if big else (0.3, 0.13)
        tile([(x + w * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), z + h * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))) for t in (i / 12 * math.tau for i in range(12))] if big else [(x - w, z - h), (x + w, z - h), (x + w, z + h), (x - w, z + h)], PAVED + 0.022)
        if big: tile([(x - 0.19, z + 0.36), (x + 0.19, z + 0.36), (x + 0.19, z + 0.69), (x - 0.19, z + 0.69)], PAVED + 0.018)
        z += 1.05
    _up(surface("steps", V, F, pale, 2.0))
    # water courses
    bed = Shade("bed"); bed = bed.done(bed.mix(bed.noise(0.5), lit("#2a6fa6"), lit("#1d5288")))
    rivers = [course(r["pts"]) for r in L["rivers"]]; pool = course(L["pool"], True); wx, wz = L["waterfall"]
    rim = [(p[0] + n[0] * 0.25, p[1] + n[1] * 0.25) for p, n in ((p, _normal([pool[i - 1], p, pool[(i + 1) % len(pool)]], 1)) for i, p in enumerate(pool))]
    if _area(rim) < _area(pool): rim = [(2 * p[0] - q[0], 2 * p[1] - q[1]) for p, q in zip(pool, rim)]
    under = lambda x, z: any(math.hypot(x - bx, z - bz) < 2.6 for bx, bz, _ in L["bridges"])
    lift = random.Random(9)
    for i, c in enumerate(rivers):
        strip("bed", c, [1.75] * len(c), -0.34 - i * 0.02, bed, 0.12)
        for side in (-1, 1): row(c, side * BANK[0], side * BANK[1], lambda x, z: None if _odd(Vector((x, z)), rim) else 0.12 if under(x, z) else 0.23 + lift.uniform(-0.02, 0.02), bank, 1.25, bottom=-0.4, weight=1.2, cut=0.09, gap=0.012, caps=True, seed=70 + i * 2 + side, name="bank")
    _up(surface("bed", [(x, -0.32, z) for x, z in pool], [tuple(range(len(pool)))], bed, 0.12))
    out = 1 if _area(pool) > 0 else -1
    row(pool, -0.12 * out, 0.6 * out, lambda x, z: None if far_from(np.array(x), np.array(z), rivers[1]) < 1.9 or (z < wz and abs(x - wx) < 2.6) else 0.23 + lift.uniform(-0.02, 0.02), bank, 1.25, True, bottom=-0.4, weight=1.2, cut=0.09, gap=0.012, caps=True, seed=80, name="bank")
    from nature import boulder
    for i, (p, q) in enumerate(((rivers[0][0], rivers[0][4]), (rivers[0][-1], rivers[0][-5]), (rivers[1][-1], rivers[1][-5]))):  # springs and drains: a pile of rocks closes the channel
        dx, dz = p[0] - q[0], p[1] - q[1]; l = math.hypot(dx, dz); dx, dz = dx / l, dz / l
        for j, (a, b, w) in enumerate(((0.55, -1.55, 1.7), (0.75, 0.0, 2.1), (0.5, 1.6, 1.6), (1.7, -0.9, 1.5), (1.8, 0.9, 1.7))):
            with placed((p[0] + dx * a - dz * b, -0.25, p[1] + dz * a + dx * b), i + j * 1.9):
                for o in made(boulder, 300 + i * 5 + j, w, w * 0.62): _wrap(o, 1.2)
    terrain(L, rivers, rim, lines)


def _wrap(o, weight):
    """Gives a solid model the "atlas" map of the flat surfaces, in metres times weight."""
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); o.data.uv_layers.new(name="atlas").active = True
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(correct_aspect=False); bpy.ops.object.mode_set(mode="OBJECT"); uv = o.data.uv_layers["atlas"]
    flat = sum(abs(_area([uv.data[i].uv for i in p.loop_indices])) for p in o.data.polygons); k = weight * math.sqrt(sum(p.area for p in o.data.polygons) / flat)
    for q in uv.data: q.uv *= k


def _area(poly): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, [*poly[1:], poly[0]])) / 2


def _between(edge, side, discs):
    """The part of a road's edge that lies outside the kerb rings."""
    off = -side * KERB / 2; pts = []
    n0 = _normal(edge, 0); fine = []
    length, at = walk(edge)
    for i in range(int(length / 0.02) + 1): p, _ = at(min(i * 0.02 + 1e-6, length)); fine.append(p)
    ok = [p for p in fine if all(math.hypot(p[0] + n0[0] * off - c["x"], p[1] + n0[1] * off - c["z"]) > c["r"] + 0.08 for c in discs)]
    return [ok[0], *(p for p in edge if ok[0][1] < p[1] < ok[-1][1] and len(edge) > 2), ok[-1]]


def views(L, names):
    c = os.path.join(os.environ.get("VILLAGE_REF", os.path.join(WORK, "..", "crops")), "{}.png"); full = os.path.join(WORK, "..", "ref2.webp")
    ALL = dict(full=(full, (L["cam"]["x"], 0, 0), 81.5, 0, 40, (900, 507)), plaza=(c.format("plaza"), (0.5, 0.2, 0.6), 19, 0, 40, (640, 540)),
               gate=(os.path.join(WORK, "gr_ref4.png"), (-1.5, 0, 25), 13, 0, 40, (560, 520)), pad=(os.path.join(WORK, "gr_ref2.png"), (11.9, 0.5, 14.4), 15, 0, 40, (640, 420)),
               river=(c.format("bridgeW"), (-31, 0, 13), 12, 0, 40, (640, 420)), pool=(c.format("waterfall"), (33, 1, -12.5), 22, 0, 35, (600, 560)), back=(full, (-3.5, 0, 0), 100, 180, 35, (900, 507)))
    for n in names:
        ref, target, width, yaw, pitch, size = ALL[n]; out = os.path.join(WORK, f"ground_{n}.png")
        k = max(1, 46 / width); r = bpy.context.scene.render  # always from the website's distance, cut out of the wide picture
        r.use_border = r.use_crop_to_border = k > 1; r.border_min_x = r.border_min_y = 0.5 - 0.5 / k; r.border_max_x = r.border_max_y = 0.5 + 0.5 / k
        shoot(out, target, max(width, 46), yaw, pitch, (round(size[0] * k), round(size[1] * k)), 16, ground=False); print(sheet(ref, [out], os.path.join(WORK, f"ground_{n}_sheet.png"), 500), flush=True)


if __name__ == "__main__":
    L = json.load(open(os.path.join(ROOT, "app", "village", "scene", "layout.json"))); reset(); build(L); print("ground tris", tris(), flush=True)
    import collections; count = collections.Counter()
    for o in bpy.data.objects: count[o.name.split(".")[0]] += len(o.data.polygons)
    print(dict(count), flush=True); views(L, sys.argv[1:] or ["full", "plaza", "gate", "pad", "river", "pool"])
