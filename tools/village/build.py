"""Assembles the village, bakes its light into textures and exports what the website loads (see README.md, "Contract").

    python build.py                          everything (about 40 minutes on a laptop)
    python build.py --only gate,plaza        only these; the rest of public/village stays as it is
    python build.py --draft                  small, grainy textures in a few minutes
    python build.py --check [plaza ...]      no bake: renders the exported files as the website shows them; with --live next to the Cycles light

Names: ground, gate, plaza, the seven districts, nature_w/e/n/m, skyline, pine, and every PARTS name.
"""
import argparse, hashlib, importlib, io, json, logging, math, os, random, shutil, struct, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "models")]
from lib import *
import numpy as np
from mathutils.bvhtree import BVHTree
from PIL import Image

OUT, SCENE = os.path.join(ROOT, "public", "village"), os.path.join(ROOT, "app", "village", "scene")
DISTRICTS = ("welcome", "expertise", "experience", "achievements", "certifications", "projects", "contact")
with open(os.path.join(SCENE, "layout.json"), "rb") as f: PLAN = hashlib.md5(f.read()).hexdigest()[:8]
FRESH = os.path.join(WORK, "fresh_" + PLAN)      # a bake waits here until all of it is done: shadows and models of the website always belong together
PAVED = 0.18                                  # height of the paving, the districts' y = 0
APART = ("crane_arm", "crane_fore", "sign")   # posed by the website: baked on their own
UNSEEN = lambda name: name in APART or name == "gear"   # they turn: their shadow must not stay behind on walls and ground
SIZE = dict(ground=2, skyline=0.5, pine=0.5)   # texture size as a share of --size; parts below
BIG_PARTS = ("sign", "trophy", "banner_left", "banner_right", "crane_arm", "crane_fore")
T0 = time.time()
def say(*a): print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


# ── assembling ───────────────────────────────────────────────────────────────
def place(x, y, z, ry=0.0, s=1.0): return Matrix.Translation(xyz((x, y, z))) @ Matrix.Rotation(ry, 4, "Z") @ Matrix.Scale(s, 4)


def attempt(what, fn):
    """Runs one builder; if it fails its leftovers are removed and the build goes on without it."""
    before = set(bpy.data.objects)
    try: fn()
    except Exception:
        say(f"WARNING: {what} skipped\n" + traceback.format_exc(limit=-3))
        for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o)
        return []
    return [o for o in bpy.data.objects if o not in before]


def load(name):
    try: return importlib.import_module("models." + name)
    except Exception: say(f"WARNING: models/{name}.py cannot be imported\n" + traceback.format_exc(limit=-1))


def assemble(L):
    """Whole village at its place. Returns {group: objects}, {part: (objects, matrix, at, ry)}, {anchor: point}."""
    groups, parts, anchors = {}, {}, {}
    spots = dict(gate=(*L["gate"],), plaza=(L["plaza"]["x"], L["plaza"]["z"]), **{k: (p["x"], p["z"]) for k, p in L["pads"].items()}, signs=(0, 0))
    for name, (x, z) in spots.items():
        mod = load(name)
        if not mod: continue
        def pad():
            with placed((x, PAVED, z)): mod.build()
        groups[name] = attempt(name, pad)
        for p in getattr(mod, "PARTS", []):
            m = place(x + p["at"][0], PAVED + p["at"][1], z + p["at"][2], p.get("ry", 0.0))
            made_ = attempt(p["name"], p["build"])
            for o in made_: o.matrix_world = m @ o.matrix_world
            if made_: parts[p["name"]] = (made_, m, [round(v, 3) for v in (x + p["at"][0], PAVED + p["at"][1], z + p["at"][2])], round(p.get("ry", 0.0), 4))
        anchors.update({k: [round(x + v[0], 3), round(PAVED + v[1], 3), round(z + v[2], 3)] for k, v in getattr(mod, "ANCHORS", {}).items() if not k.endswith("_local")})
        say(name, "assembled")
    ground, nature = importlib.import_module("ground"), load("nature")
    groups["ground"] = attempt("ground", lambda: ground.build(L))
    if nature:
        for o in attempt("nature", lambda: nature.build(L)):
            c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8 if o.type == "MESH" else o.matrix_world.translation
            groups.setdefault("nature_" + ("n" if c.y > 21 else "w" if c.x < -17 else "e" if c.x > 17 else "m"), []).append(o)
        groups["skyline"] = attempt("skyline", nature.skyline)
        tree = [o for o in attempt("pine", nature.pine) if o.type == "MESH"]
        if tree:
            pine = join(tree, "pine"); pine.data.transform(pine.matrix_world); pine.matrix_world = Matrix(); pine.hide_render = True; groups["pine"] = [pine]
            for i, (x, z, h) in enumerate(L["pines"]):  # same turn and size as in Village.tsx
                o = bpy.data.objects.new("pine_copy", pine.data); bpy.context.scene.collection.objects.link(o); o.matrix_world = place(x, 0, z, i * 2.4, h / 5)
    say("nature and ground assembled")
    return {k: v for k, v in groups.items() if v}, parts, anchors


def lanterns(groups):
    """Places of the glowing lantern glasses, for the halos of the website."""
    out = []
    for o in (o for v in groups.values() for o in v if o.type == "MESH" and o.name.startswith("cyl")):
        m = o.data.materials[0]
        if not m.name.startswith("glow"): continue
        c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8; p = (c.x, c.z, -c.y)
        if all(math.dist(p, q) > 0.6 for q in out): out.append(p)
    return [[round(v, 2) for v in p] for p in out]


# ── one model: hidden faces, atlas, bake ─────────────────────────────────────
def _spots(f):
    """Points spread over a triangle about 12 cm apart: a wall can be covered almost everywhere and still show in one corner."""
    a, b, c = (v.co for v in f.verts); n = max(2, min(60, math.ceil(max((a - b).length, (b - c).length, (c - a).length) / 0.12)))
    pts = [a * ((i + 1 / 3) / n) + b * ((j + 1 / 3) / n) + c * (1 - (i + j + 2 / 3) / n) for i in range(n) for j in range(n - i)]
    return sorted(pts, key=lambda p: hash((round(p.x, 3), round(p.y, 3), round(p.z, 3))))  # scattered order finds an open spot sooner


def prune(o, floating):
    """Drops faces no visitor can see (buried in other pieces, or looking down at the ground) and turns the rest towards the viewer.

    The website draws front sides only, so a sheet seen from behind is flipped and one seen from both sides is doubled.
    """
    # Blender's own triangles: bmesh.ops.triangulate cuts across hollow outlines, such as the end of a roof
    me = o.data; me.calc_loop_triangles(); tris = [(tuple(t.vertices), t.material_index, t.use_smooth) for t in me.loop_triangles if len(me.polygons[t.polygon_index].vertices) > 3]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 3], context="FACES_ONLY")
    for vs, m, smooth in tris:
        if not bm.faces.get([bm.verts[i] for i in vs]): f = bm.faces.new([bm.verts[i] for i in vs]); f.material_index, f.smooth = m, smooth
    bm.transform(o.matrix_world); bm.normal_update()
    tree = BVHTree.FromBMesh(bm); n = 64; rays = []
    for i in range(n):  # even directions on a sphere
        z = 1 - (2 * i + 1) / n; r = math.sqrt(1 - z * z); rays.append(Vector((math.cos(i * 2.39996) * r, math.sin(i * 2.39996) * r, z)))
    if not floating: rays = [d for d in rays if d.z > -0.45]
    def seen(f, normal, spots, inside=False):
        up = normal * 0.004; ahead = [d for d in rays if d.dot(normal) > 0.03]
        for p in spots:
            for d in ahead:
                reach = 60.0
                if d.z < 0 and not floating:  # the camera never sinks below about a metre
                    reach = (p.z - 1.0) / -d.z
                    if reach < 4: continue
                    if inside: reach = (p.z + 0.3) / -d.z   # down to the ground: inside a big rock the ray must get as far as its other wall
                if tree.ray_cast(p + up, d, reach)[0] is None: return True
        return False
    gone, flip, both, lost = [], [], [], set(); total = len(bm.faces)
    for f in bm.faces:
        if f.calc_area() < 1e-7: gone.append(f); lost.add(f); continue
        spots = _spots(f); front = seen(f, f.normal, spots)
        # behind a closed piece there is only its inside, so the back is worth testing only on open sheets
        back = seen(f, -f.normal, spots[:24], True)
        if back: (both if front else flip).append(f)
        elif not front: gone.append(f); lost.add(f)
    # a hidden face touching a visible one may still peek out in a sliver no test point met
    edge = {v for f in bm.faces if f not in lost for v in f.verts}; gone = [f for f in gone if f.calc_area() < 1e-7 or not any(v in edge for v in f.verts)]
    bmesh.ops.reverse_faces(bm, faces=flip)
    if both: bmesh.ops.reverse_faces(bm, faces=[g for g in bmesh.ops.duplicate(bm, geom=both)["geom"] if isinstance(g, bmesh.types.BMFace)])
    bmesh.ops.delete(bm, geom=gone, context="FACES"); bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free()
    return total


def shape(o):
    """Corners and triangles of a model as Blender itself draws it: what holes() compares with."""
    o.data.calc_loop_triangles(); return [o.matrix_world @ v.co for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles]


def holes(full, o, floating, step=0.09):
    """Looks at the pruned model from all round and counts lines of sight that end elsewhere than on the full model: through a hole, or on a face that should not be there."""
    whole = BVHTree.FromPolygons(*full, all_triangles=True); bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.normal_update(); cut = BVHTree.FromBMesh(bm)
    lo = Vector([min(v[k] for v in full[0]) for k in range(3)]); hi = Vector([max(v[k] for v in full[0]) for k in range(3)]); mid, rad = (lo + hi) / 2, (hi - lo).length / 2
    step = max(step, rad / 38); bad = rays = open_ = 0; where = []
    for pitch in ((-20, 12, 40, 75) if floating else (8, 22, 40, 75)):
        for yaw in range(0, 360, 45):
            a, b = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); side = Vector((math.cos(a), math.sin(a), 0)); up = side.cross(-d); n = int(rad / step)
            for i in range(-n, n + 1):
                for k in range(-n, n + 1):
                    start = mid + d * (rad + 1) + side * (i * step + 0.013) + up * (k * step + 0.017); hit = whole.ray_cast(start, -d)
                    if hit[0] is None or (not floating and hit[0].z < PAVED + 0.02): continue
                    rays += 1; got = cut.ray_cast(start, -d)
                    if got[0] is None or (got[0] - hit[0]).length > 0.06 or (got[1].dot(d) < -0.02 and not any(q[1].dot(d) > 0 for q in cut.find_nearest_range(got[0], 0.001))): bad += 1; open_ += got[0] is None or (got[0] - hit[0]).length > 0.25; where.append((yaw, pitch, [round(q, 2) for q in (hit[0].x, hit[0].z, -hit[0].y)]))
    bm.free()
    return bad, rays, open_, where


def unwrap(o, size, name):
    """One atlas for the whole model. The ground brings its own flattened surfaces, which only need packing."""
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    uv = o.data.uv_layers; gap = 3.0 / size
    if "atlas" not in uv: uv.new(name="atlas")
    uv["atlas"].active = True
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    if name != "ground": bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0.6, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale() if name != "ground" else None
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=gap, shape_method="CONVEX" if name == "ground" else "AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(o, size, samples, name):
    """Cycles light and colour of o as an 8-bit sRGB picture."""
    im = bpy.data.images.new("bake", size, size, float_buffer=True, alpha=True); nodes = []
    for m in {m for m in o.data.materials if m}:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im; m.node_tree.nodes.active = t; nodes.append((m.node_tree, t))
    cycles(samples); sc = bpy.context.scene; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02; sc.cycles.sample_clamp_indirect = 4
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers["atlas"].active = True
    with lock(): bpy.ops.object.bake(type="COMBINED", margin=max(2, size // 512), margin_type="EXTEND", use_clear=True)
    a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = np.clip(a.reshape(size, size, 4)[::-1, :, :3], 0, 1)
    a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    for tree, t in nodes: tree.nodes.remove(t)
    bpy.data.images.remove(im)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))


# ── glb ──────────────────────────────────────────────────────────────────────
def write_glb(path, o, back, picture, quality, compact):
    """Unlit mesh with one WebP texture. compact = 16-bit positions (not for parts: the website bends them in metres)."""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co)
    M = np.array(back @ o.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; co = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1).astype(np.float32)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", tri); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["atlas"].uv.foreach_get("vector", uv); uv = np.clip(uv.reshape(-1, 2), 0, 1); uv[:, 1] = 1 - uv[:, 1]
    q = np.round(uv * 65535).astype(np.uint16); key = np.stack([vi[tri], q[tri, 0], q[tri, 1]], 1); key, idx = np.unique(key, axis=0, return_inverse=True); pos, q = co[key[:, 0]], key[:, 1:].astype(np.uint16)
    lo, hi = pos.min(0), pos.max(0); node = dict(mesh=0, name=os.path.basename(path)[:-4])
    if compact:
        step = float((hi - lo).max() / 65000); pos = np.round((pos - lo) / step - 32500).astype(np.int16); node.update(scale=[step] * 3, translation=(lo + 32500 * step).tolist())
        raw = np.zeros((len(pos), 4), np.int16); raw[:, :3] = pos
    else: raw = pos.astype(np.float32)
    small = len(pos) < 65536; idx = idx.ravel().astype(np.uint16 if small else np.uint32); buf = io.BytesIO(); picture.save(buf, "WEBP", quality=quality, method=6)
    blobs, views, at = [idx.tobytes(), raw.tobytes(), q.tobytes(), buf.getvalue()], [], 0
    for b, extra in zip(blobs, (dict(target=34963), dict(target=34962, byteStride=raw.shape[1] * raw.itemsize), dict(target=34962, byteStride=4), {})): views.append(dict(buffer=0, byteOffset=at, byteLength=len(b), **extra)); at += (len(b) + 3) & ~3
    doc = dict(asset=dict(version="2.0", generator="tools/village/build.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[node],
               extensionsUsed=["KHR_materials_unlit", "EXT_texture_webp", *(["KHR_mesh_quantization"] if compact else [])], extensionsRequired=["EXT_texture_webp", *(["KHR_mesh_quantization"] if compact else [])],
               meshes=[dict(primitives=[dict(attributes=dict(POSITION=1, TEXCOORD_0=2), indices=0, material=0)])],
               materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0), extensions=dict(KHR_materials_unlit={}))],
               textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=0)))], images=[dict(bufferView=3, mimeType="image/webp")], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)],
               accessors=[dict(bufferView=0, componentType=5123 if small else 5125, count=len(idx), type="SCALAR"),
                          dict(bufferView=1, componentType=5122 if compact else 5126, count=len(pos), type="VEC3", min=pos.min(0).tolist(), max=pos.max(0).tolist()),
                          dict(bufferView=2, componentType=5123, normalized=True, count=len(q), type="VEC2")], bufferViews=views, buffers=[dict(byteLength=at)])
    js = json.dumps(doc, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + at) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", at, 0x004E4942))
        for b in blobs: f.write(b + b"\0" * (-len(b) % 4))
    os.replace(path + ".tmp", path)
    return len(idx) // 3


def triangles(path):
    """Triangle count from a file's header."""
    with open(path, "rb") as f: head = f.read(20); doc = json.loads(f.read(struct.unpack("<I", head[12:16])[0]))
    return doc["accessors"][0]["count"] // 3


def file_of(name, parts, root=OUT): return os.path.join(root, "parts" if name in parts else "", name + ".glb")


# ── stages ───────────────────────────────────────────────────────────────────
def alone(o, even):
    """Only o over a snow floor. even = the same light from all round, for models the website turns every way. Returns the undo."""
    hidden = [x for x in bpy.data.objects if x is not o and x.type in ("MESH", "LIGHT") and not x.hide_render and (even or x.name != "sun")]
    for x in hidden: x.hide_render = True
    low = min((o.matrix_world @ Vector(v)).z for v in o.bound_box); extra = [box(60, 0.1, 60, "#a6a3b8", (o.matrix_world.translation.x, (0 if even else min(low - 0.5, PAVED)) - 0.11, -o.matrix_world.translation.y), bevel=0)]
    if even:
        for i in range(6):
            s = bpy.data.lights.new("ring_sun", "SUN"); s.energy = 1.55 / 6 * 1.25; s.color = srgb("#ffe3d6"); s.angle = math.radians(14); q = bpy.data.objects.new("ring_sun", s); bpy.context.scene.collection.objects.link(q)
            a = i / 6 * math.tau; q.rotation_euler = (-Vector((math.cos(a) * 36.8, math.sin(a) * 36.8, 44))).to_track_quat("-Z", "Y").to_euler(); extra.append(q)
    def undo():
        for x in extra: bpy.data.objects.remove(x)
        for x in hidden: x.hide_render = False
    return undo


def write_anchors(parts, groups, anchors, lamps, plan):
    have = [g for g in groups if g != "pine" and os.path.exists(file_of(g, parts))]; pieces = {k: dict(at=v[2], ry=v[3]) for k, v in parts.items() if os.path.exists(file_of(k, parts))}
    files = [file_of(n, parts) for n in (*have, *pieces)]; pine = file_of("pine", parts); trees = triangles(pine) * PINES if os.path.exists(pine) else 0
    data = dict(groups=have, parts=pieces, anchors=anchors, lamps=lamps, plan=plan, tris=sum(map(triangles, files)) + trees)
    with open(os.path.join(SCENE, "anchors.json"), "w") as f: json.dump(data, f, separators=(",", ":"))
    size = sum(os.path.getsize(f) for f in [*files, *([pine] if trees else [])]) / 1e6
    say(f"anchors.json: {len(have)} groups, {len(pieces)} parts, {len(lamps)} lamps; {data['tris']} triangles ({trees} of them pines), {size:.1f} MB")


def look(path, target, width, yaw, pitch, size, samples):
    """Picture from the website's distance, cut out of the wide view."""
    k = max(1, 46 / width); r = bpy.context.scene.render; r.use_border = r.use_crop_to_border = k > 1
    r.border_min_x = r.border_min_y = 0.5 - 0.5 / k; r.border_max_x = r.border_max_y = 0.5 + 0.5 / k
    return shoot(path, target, max(width, 46), yaw, pitch, (round(size[0] * k), round(size[1] * k)), samples, ground=False)


def check(L, names, live):
    """Pictures of the exported files, put together as the website does it. live = also the assembled village in Cycles light."""
    spots = dict(gate=(*L["gate"], 15), plaza=(L["plaza"]["x"], L["plaza"]["z"], 17), **{k: (p["x"], p["z"], p["r"] * 2.4) for k, p in L["pads"].items()}, pool=(33, -12, 24), west=(-31, 14, 26))
    cams = {}
    for n in names:
        n, yaw = (n.split("@") + ["0"])[:2]; yaw = int(yaw); tag = f"{n}_{yaw}"
        cams[tag] = ((L["cam"]["x"], 0, 0), 81.6, yaw, 40, (1000, 563)) if n == "full" else ((spots[n][0], 1.8, spots[n][1]), spots[n][2], yaw, 36, (640, 480))
    say("rendering", *cams); mine, theirs = {}, {}
    if live:
        assemble(L); dusk()
        for t, c in cams.items(): theirs[t] = look(os.path.join(WORK, f"build_{t}_cycles.png"), *c, 24)
    reset(); A = json.load(open(os.path.join(SCENE, "anchors.json")))
    def bring(name, folder=""):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, folder, name + ".glb")); return [o for o in bpy.data.objects if o not in before]
    for g in A["groups"]: bring(g)
    for p, v in A["parts"].items():
        for o in bring(p, "parts"): o.matrix_world = place(*v["at"], v["ry"]) @ o.matrix_world
    if os.path.exists(os.path.join(OUT, "pine.glb")):
        tree = bring("pine")[0]
        for i, (x, z, h) in enumerate(L["pines"]): c = tree.copy(); bpy.context.scene.collection.objects.link(c); c.matrix_world = place(x, 0, z, i * 2.4, h / 5) @ tree.matrix_world
        tree.hide_render = True
    w = bpy.data.worlds.new("navy"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb("#152a48"), 1)
    for m in bpy.data.materials:  # shows the picture and nothing else
        nt = m.node_tree; tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        if tex: e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tex.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    for t, c in cams.items():
        mine[t] = look(os.path.join(WORK, f"build_{t}_baked.png"), *c, 6)
        say(sheet(theirs[t], [mine[t]], os.path.join(WORK, f"build_{t}_sheet.png"), c[4][1]) if t in theirs else mine[t])


def main():
    a = argparse.ArgumentParser(); a.add_argument("--only", default=""); a.add_argument("--samples", type=int, default=8)  # denoised: 32 look the same
    a.add_argument("--size", type=int, default=2048); a.add_argument("--quality", type=int, default=86)
    a.add_argument("--draft", action="store_true"); a.add_argument("--hold", action="store_true", help="leave the finished models in the waiting folder; for several bakes side by side")
    a.add_argument("--publish", action="store_true", help="bake nothing: wait until every model is in the waiting folder, then put all of them on the website"); a.add_argument("--check", nargs="*"); a.add_argument("--live", action="store_true", help="with --check: compare with the Cycles light"); a = a.parse_args()
    if a.draft: a.size, a.samples = 512, 4
    global PINES
    logging.disable(logging.INFO); L = json.load(open(os.path.join(SCENE, "layout.json"))); PINES = len(L["pines"]); reset()
    if a.check is not None: return check(L, a.check or ["full"], a.live)
    with open(os.path.join(SCENE, "anchors.json")) as f: old = json.load(f).get("plan", PLAN)
    if a.only and old != PLAN and not a.hold: say("WARNING: layout.json has changed since the last full bake: models left out of --only keep their old places and shadows")
    groups, parts, anchors = assemble(L); dusk(); lamps = lanterns(groups); names = [*groups, *parts]
    if a.only:
        want = a.only.split(","); unknown = [w for w in want if w not in names]; names = [n for n in names if n in want]
        if unknown: say("WARNING: not in this village:", *unknown)
    def hide(name, on):
        for x in parts[name][0]: x.hide_render = on
    for n in filter(UNSEEN, parts): hide(n, True)
    if a.publish:
        while missing := [n for n in names if not os.path.exists(file_of(n, parts, FRESH))]: say("waiting for", len(missing)); time.sleep(15)
        names = []
    for i, name in enumerate(names):
        t = time.time(); part = name in parts; objs, M = (parts[name][0], parts[name][1]) if part else (groups[name], Matrix())
        if part: hide(name, False)
        glow = [x for x in objs if x.type == "LIGHT"]; o = join(objs, name); o.hide_render = False; even = name in ("pine", "sign"); total = tris_of(o)
        size = max(256, int(a.size * (SIZE.get(name, 1) if not part else 0.5 if name in BIG_PARTS else 0.25)))
        if name != "ground":
            full = shape(o); prune(o, part); bad, rays, open_, where = holes(full, o, part)
            if bad > rays * 0.005 or open_ > rays * 0.0005: say(f"WARNING: {name}: {bad} of {rays} lines of sight changed, {open_} see-through, for example at", where[:: max(1, len(where) // 5)][:5])
        unwrap(o, size, name); undo = alone(o, even) if even or name in APART else (lambda: None); t1 = time.time()
        picture = bake(o, size, a.samples, name); undo(); o.hide_render = even or UNSEEN(name)
        for x in glow if UNSEEN(name) else (): x.hide_render = True
        path = file_of(name, parts, FRESH); os.makedirs(os.path.dirname(path), exist_ok=True); n = write_glb(path + ".part", o, M.inverted(), picture, a.quality, not part); os.replace(path + ".part", path)
        say(f"{i + 1}/{len(names)} {name}: {total} -> {n} triangles, {size}px, {os.path.getsize(path) / 1e6:.2f} MB, prepared in {t1 - t:.0f}s, baked in {time.time() - t1:.0f}s")
    if a.hold: return say("held")
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    for name in (*groups, *parts):                      # also what an interrupted bake of the same plan had finished
        if os.path.exists(file_of(name, parts, FRESH)): shutil.move(file_of(name, parts, FRESH), file_of(name, parts))
    write_anchors(parts, groups, anchors, lamps, old if a.only else PLAN)
    say("done")


def tris_of(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


if __name__ == "__main__": main()
