"""Shared Blender toolkit for the portfolio village.

Coordinates everywhere are the website's (three.js): x right, y up, z towards the viewer, front of a model = +z,
1 unit = 1 metre, model origin = centre of its footprint on the ground. Helpers convert to Blender's z-up space.
Every helper returns the created object. Build functions just create objects; `placed()` moves them as a group.
"""
import bpy, bmesh, math, os, sys, time, json
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.environ.get("VILLAGE_WORK", os.path.join(ROOT, ".village-work"))
FONT = os.path.join(os.path.dirname(__file__), "DMSans-Bold.ttf")
os.makedirs(WORK, exist_ok=True)

# Palette sampled from the reference (sRGB hex)
P = dict(
    wall="#9b93c6", wall_dark="#7470a6", trim="#55528a", roof_purple="#8480ba", snow="#dcd6ea", snow_shade="#b9b3d2",
    stone="#a89bab", stone_light="#cbbcc4", stone_warm="#c9aa9f", stone_dark="#5a5878", slate="#66668c", iron="#34365a", iron_light="#474869",
    wood="#a85f38", wood_dark="#6f3f2b", wood_orange="#cf7f3e", crate="#bd7440", cream="#a98d84", teal="#2f7f9c", teal_dark="#226480",
    leaf="#2f8a52", leaf_dark="#1f6a45", hedge="#5a8a33", hedge_dark="#43702c", gold="#ffb52e", red="#d9432f", red_dark="#a62f28",
    coral="#f0907f", navy="#1b2b4b", glow="#ffb84d", glow_hot="#ffe09a", paving="#c3a9b4", paving_light="#dcc0c4", paving_dark="#9d8c9f",
    ground="#8683a8", lawn="#5f7050", water="#2e9fd7", rock="#5b5f8c", rock_light="#9a93c0", autumn="#c9453a", paper="#efe6e2",
)


# ── session ──────────────────────────────────────────────────────────────────
class lock:
    """One heavy Blender job at a time on this laptop. Use around renders and bakes."""
    path = os.path.join(WORK, "render.lock")
    def __enter__(self):
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY); return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - os.path.getmtime(self.path) > 900: os.remove(self.path)  # left by a crashed run
                except OSError: pass
                time.sleep(1)
    def __exit__(self, *a):
        os.close(self.fd)
        try: os.remove(self.path)
        except OSError: pass


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def srgb(hexcol):
    h = hexcol.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


_mats = {}
def mat(color, glow=0.0, rough=0.85, metal=0.0):
    """Material by palette name or hex. glow > 0 = emissive (1.0 is already full brightness)."""
    key = (color, glow, rough, metal)
    m = _mats.get(key)
    if m: return m
    m = bpy.data.materials.new(f"{color}_{glow}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(P.get(color, color)), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if glow:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = glow
    _mats[key] = m
    return m


def xyz(p):  # three.js -> blender
    return Vector((p[0], -p[2], p[1]))


_C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
def _rot(r):  # three.js euler XYZ -> blender matrix
    R = Matrix.Rotation(r[0], 3, "X") @ Matrix.Rotation(r[1], 3, "Y") @ Matrix.Rotation(r[2], 3, "Z")
    return (_C @ R @ _C.transposed()).to_4x4()


def _obj(bm, color, p, r, glow, bevel, seg, smooth, name):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(color if isinstance(color, bpy.types.Material) else mat(color, glow))
    o.matrix_world = Matrix.Translation(xyz(p)) @ _rot(r)
    for f in me.polygons: f.use_smooth = smooth
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(38)
        m.harden_normals = True
        for f in me.polygons: f.use_smooth = True
    return o


# ── primitives: stand on y=0 of their position, centred on x/z ───────────────
def box(w, h, d, color, p=(0, 0, 0), r=(0, 0, 0), bevel=0.06, seg=2, glow=0, taper=1.0, name="box"):
    """Rounded box. taper < 1 narrows the top."""
    bm = bmesh.new()
    v = [bm.verts.new(xyz((sx * w / 2 * (taper if y else 1), y * h, sz * d / 2 * (taper if y else 1)))) for y in (0, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    return _obj(bm, color, p, r, glow, min(bevel, min(w, h, d) * 0.45), seg, False, name)


def cyl(r_top, r_bot, h, color, p=(0, 0, 0), r=(0, 0, 0), n=16, bevel=0.03, seg=2, glow=0, smooth=True, name="cyl"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=max(r_bot, 1e-4), radius2=max(r_top, 1e-4), depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    return _obj(bm, color, p, r, glow, min(bevel, h * 0.4), seg, smooth, name)


def ball(rad, color, p=(0, 0, 0), s=(1, 1, 1), sub=2, glow=0, smooth=True, jitter=0.0, seed=1, name="ball"):
    """Icosphere, centred on p. jitter makes it lumpy (foliage, rocks); smooth=False gives facets."""
    import random
    rnd = random.Random(seed); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=rad)
    for v in bm.verts:
        k = 1 + (rnd.random() - 0.5) * 2 * jitter
        v.co = Vector((v.co.x * s[0], v.co.y * s[2], v.co.z * s[1])) * k
    return _obj(bm, color, p, (0, 0, 0), glow, 0, 1, smooth, name)


def prism(pts, depth, color, p=(0, 0, 0), r=(0, 0, 0), bevel=0.04, seg=2, glow=0, name="prism"):
    """2D outline [(x, y)...] extruded along z, centred in depth."""
    bm = bmesh.new()
    a = [bm.verts.new(xyz((x, y, depth / 2))) for x, y in pts]; b = [bm.verts.new(xyz((x, y, -depth / 2))) for x, y in pts]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((a[i], b[i], b[j], a[j]))
    return _obj(bm, color, p, r, glow, bevel, seg, False, name)


def lathe(profile, color, p=(0, 0, 0), r=(0, 0, 0), n=24, glow=0, metal=0.0, name="lathe"):
    """Outline [(radius, y)...] spun round the y axis."""
    bm = bmesh.new(); rings = []
    for rad, y in profile: rings.append([bm.verts.new(xyz((math.cos(i / n * math.tau) * max(rad, 1e-4), y, math.sin(i / n * math.tau) * max(rad, 1e-4)))) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    return _obj(bm, color if glow or not metal else mat(color, 0, 0.35, metal), p, r, glow, 0, 1, True, name)


def tube(points, rad, color, n=8, closed=False, glow=0, name="tube"):
    """Round bar through three.js points: handles, cables, hoops, scroll spirals."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = max(1, n // 4); cu.use_fill_caps = True
    s = cu.splines.new("POLY"); s.points.add(len(points) - 1); s.use_cyclic_u = closed
    for q, pt in zip(s.points, points): q.co = (*xyz(pt), 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat(color, glow))
    return _to_mesh(o)


def text(s, size, color, p=(0, 0, 0), r=(0, 0, 0), depth=0.04, glow=0, spacing=1.0, name="text"):
    """Raised DM Sans lettering facing +z, centred on p."""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = spacing; cu.resolution_u = 3
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat(color, glow))
    o.matrix_world = Matrix.Translation(xyz(p)) @ _rot(r) @ Matrix.Rotation(math.pi / 2, 4, "X")
    return _to_mesh(o)


def _to_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    n = bpy.data.objects.new(o.name, me); n.matrix_world = o.matrix_world.copy()
    bpy.context.scene.collection.objects.link(n); bpy.data.objects.remove(o)
    return n


def light(p, power=60, color="#ffa650", rad=0.15, name="lamp_light"):
    """Warm point light, included when lighting is baked. Power in watts; a street lamp is ~650."""
    l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = srgb(color); l.shadow_soft_size = rad
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(xyz(p))  # not .location: placed() reads matrix_world before Blender refreshes it
    return o


def window(w, h, p, ry=0.0, cols=2, rows=2, frame="trim", sill=True, power=150):
    """Lit window lying in a wall. p = centre of its bottom edge on the wall surface; ry = wall direction (0 = faces +z)."""
    with placed(p, ry):
        t = 0.09
        for sx in (-1, 1): box(t, h + 2 * t, 0.12, frame, (sx * (w + t) / 2, -t, 0.02), bevel=0.02)
        for y in (-t, h): box(w, t, 0.12, frame, (0, y, 0.02), bevel=0.02)
        box(w, h, 0.03, "glow", (0, 0, 0.0), bevel=0, glow=1.0)
        box(w * 0.7, h * 0.5, 0.01, "glow_hot", (0, h * 0.1, 0.018), bevel=0, glow=1.05)
        for i in range(1, cols): box(0.055, h, 0.05, frame, (-w / 2 + w * i / cols, 0, 0.03), bevel=0)
        for i in range(1, rows): box(w, 0.055, 0.05, frame, (0, h * i / rows - 0.027, 0.03), bevel=0)
        if sill: box(w + 0.34, 0.1, 0.22, "stone_light", (0, -t - 0.09, 0.07), bevel=0.03)
        if power: light((0, h * 0.45, 0.5), power, rad=0.25)


def snow_slab(w, d, h=0.16, p=(0, 0, 0), r=(0, 0, 0), color="snow"):
    """Soft pillow of snow for roofs and ledges."""
    return box(w, h, d, color, p, r, bevel=min(h * 0.48, 0.12), seg=3, name="snow")


# ── grouping ─────────────────────────────────────────────────────────────────
class placed:
    """`with placed((x, y, z), ry, scale):` everything created inside is moved/turned/scaled as one model."""
    def __init__(self, p=(0, 0, 0), ry=0.0, s=1.0): self.p, self.ry, self.s = p, ry, s
    def __enter__(self): self.before = set(bpy.data.objects); return self
    def __exit__(self, *a):
        m = Matrix.Translation(xyz(self.p)) @ Matrix.Rotation(self.ry, 4, "Z") @ Matrix.Scale(self.s, 4)
        for o in bpy.data.objects:
            if o not in self.before: o.matrix_world = m @ o.matrix_world


def made(fn, *a, **k):
    """Runs a build function and returns the objects it created."""
    before = set(bpy.data.objects); fn(*a, **k)
    return [o for o in bpy.data.objects if o not in before]


def join(objs, name):
    """Applies modifiers and joins the meshes in objs into one object (lights are left alone)."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    out = []
    for o in [o for o in objs if o.type == "MESH"]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        n = bpy.data.objects.new(name, me); n.matrix_world = o.matrix_world.copy(); bpy.context.scene.collection.objects.link(n); out.append(n)
        bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in out: o.select_set(True)
    bpy.context.view_layer.objects.active = out[0]
    if len(out) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    return o


def tris():
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles); e.to_mesh_clear()
    return n


# ── light and preview ────────────────────────────────────────────────────────
def dusk(lamps=1.0):
    """The village's evening light: lavender-blue sky, soft low sun from the upper left behind the viewer."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("dusk"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb("#a9a6dc"), 1); bg.inputs[1].default_value = 0.72
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 1.55; s.color = srgb("#ffe3d6"); s.angle = math.radians(14)
    o = bpy.data.objects.new("sun", s); sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0)) - xyz((-26, 44, 26))).to_track_quat("-Z", "Y").to_euler()


def cycles(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.threads_mode = "FIXED"; sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"


def shoot(path, target=(0, 1.5, 0), width=9.0, yaw=0.0, pitch=40.0, size=(640, 480), samples=24, ground=True):
    """Preview from the website's overview angle. width = metres across the picture; yaw turns the camera round (degrees)."""
    sc = bpy.context.scene
    extra = []
    if ground: extra.append(box(80, 0.1, 80, "paving", (0, -0.1, 0), bevel=0))
    if not sc.world: dusk()
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); extra.append(co)
    fov = math.radians(24); cam.sensor_fit = "HORIZONTAL"; cam.angle = fov; dist = width / 2 / math.tan(fov / 2)
    y, q = math.radians(yaw), math.radians(pitch)
    pos = Vector(target) + dist * Vector((math.sin(y) * math.cos(q), math.sin(q), math.cos(y) * math.cos(q)))
    co.location = xyz(pos); co.rotation_euler = (xyz(target) - co.location).to_track_quat("-Z", "Y").to_euler(); cam.clip_end = 1000
    sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; sc.render.image_settings.file_format = "PNG"
    cycles(samples)
    with lock(): bpy.ops.render.render(write_still=True)
    for o in extra: bpy.data.objects.remove(o)
    return path


def sheet(ref_crop, renders, out, h=520):
    """Reference crop next to the renders, for judging likeness."""
    from PIL import Image
    ims = [Image.open(ref_crop).convert("RGB")] + [Image.open(r).convert("RGB") for r in renders]
    ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
    s = Image.new("RGB", (sum(i.width for i in ims) + 8 * len(ims), h), "white"); x = 0
    for i in ims: s.paste(i, (x, 0)); x += i.width + 8
    s.save(out); return out
