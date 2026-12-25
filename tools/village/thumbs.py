"""Round-card pictures of the districts' signature objects: python tools/village/thumbs.py [id ...] -> public/village/thumbs/<id>.webp"""
import importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "models")]
from lib import *

OUT, PX = os.path.join(ROOT, "public", "village", "thumbs"), 256


def snap(path, target, dist, yaw, pitch, fov, size, samples=16, ortho=0.0):
    """Picture from any side. fov = vertical degrees; ortho = metres across instead, on a transparent background."""
    sc = bpy.context.scene
    if not sc.world: dusk()
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
    cam.sensor_fit = "VERTICAL"; cam.angle = math.radians(fov); y, q = math.radians(yaw), math.radians(pitch)
    if ortho: cam.type, cam.ortho_scale = "ORTHO", ortho
    co.location = xyz(Vector(target) + dist * Vector((math.sin(y) * math.cos(q), math.sin(q), math.cos(y) * math.cos(q))))
    co.rotation_euler = (xyz(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    r = sc.render; sc.camera = co; r.resolution_x, r.resolution_y = size; r.filepath = path; r.image_settings.file_format = "PNG"
    r.film_transparent = bool(ortho); r.image_settings.color_mode = "RGBA" if ortho else "RGB"
    cycles(samples)
    with lock(): bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co)
    return path


def fit(yaw, pitch):
    """Centre and size of the round frame that just holds every mesh, seen from there."""
    y, q = math.radians(yaw), math.radians(pitch); right = Vector((math.cos(y), 0, -math.sin(y))); up = Vector((-math.sin(y) * math.sin(q), math.cos(q), -math.cos(y) * math.sin(q)))
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); pts = set()
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        for v in o.data.vertices: b = o.matrix_world @ v.co; w = Vector((b.x, b.z, -b.y)); pts.add((round(w.dot(right), 2), round(w.dot(up), 2)))
    c = [sum(p) / len(pts) for p in zip(*pts)]
    for i in range(3000): f = max(pts, key=lambda p: math.dist(p, c)); c = [a + (b - a) / (i + 2) for a, b in zip(c, f)] if i < 400 else c      # smallest circle round all points, after Badoiu and Clarkson
    return right * c[0] + up * c[1], 2 * max(math.dist(p, c) for p in pts)


def disc(r, color="#b7a3c6", rim="#e3b7a6"):
    """Round base the object stands on."""
    cyl(r, r * 0.97, 0.3, rim, (0, -0.32, 0), n=64, bevel=0.06); cyl(r * 0.93, r * 0.93, 0.05, color, (0, -0.045, 0), n=64, bevel=0.02)


def model(name): return importlib.import_module("models." + name)


# ── one scene per district: (builder, yaw, pitch) ────────────────────────────
def welcome():
    w, n = model("welcome"), model("nature"); disc(3.6, "#5f8f5a", "#3f6b4a")
    with placed((0.1, 0, 0.6), -0.38, 1.2): w.tent()
    for p, h in (((-2.55, 0, -0.9), 3.9), ((2.6, 0, -1.0), 3.5)):
        with placed(p, 0.4, h / 5): n.pine()
    for p, r, h in (((0.5, 0, -2.3), 1.9, 4.9), ((-1.0, 0, -2.4), 1.4, 3.5)):
        with placed(p, 0.5): cyl(0, r, h, "#6f86b8", n=6, bevel=0, smooth=False); cyl(0, r * 0.4, h * 0.38, "#fbf2f4", (0, h * 0.63, 0), n=6, bevel=0, smooth=False)


def expertise():
    e = model("expertise"); disc(4.35)
    with placed((0.1, 0, 0.2)):
        e.building()
        with placed(e.GEAR, 0, 1.3): e.gear()


def experience():
    e, n = model("experience"), model("nature"); disc(4.3)
    e.tower(); e.wing(); e.pavilion()
    for p, h in (((3.0, 0, 1.4), 3.9), ((-3.6, 0, -0.4), 2.6)):
        with placed(p, 0.4, h / 5): n.pine()
    with placed((0.05, e.H + 0.74, 0), -0.5, 1.25): e.dish_tower()


def achievements():
    a = model("achievements"); disc(3.3)
    a.podium_block(2.4, 1.5, 1.6, (0, 0, 0)); a.podium_block(1.5, 1.6, 0.95, (-1.8, 0, 0)); a.podium_block(1.5, 1.6, 0.95, (1.8, 0, 0))
    a.star(0.5, 0.12, a.gold("#ffc235", 0.34), (0, 0.8, 0.8))
    with placed((0, 1.62, 0), 0, 1.75): a.trophy()


def certifications():
    c = model("certifications"); disc(4.7)
    c.academy()
    with placed((0.25, c.H + 0.565, -0.75)): c.diploma()


def projects():
    p = model("projects"); disc(4.1)
    with placed((-1.35, 0, 0.0)):
        with placed((0.45, 0, -1.55), p.LAB_RY, 0.9): p.lab()
        p.crane_base(); p._posed(p.crane_arm, p.SHOULDER, p.ARM_REST[0]); p._posed(p.crane_fore, p.elbow(), sum(p.ARM_REST))


def contact():
    c = model("contact"); disc(3.7)
    with placed((0.2, 0, 0.4)):
        with placed(c.AT, c.RY): c.station()
        with placed(c.DISH_AT, 0.12, 1.5): c.dish_contact()
        with placed((2.0, 0, 1.6), -0.3, 1.0): c.post_box()


VIEWS = dict(welcome=(0, 14), expertise=(24, 24), experience=(-38, 20), achievements=(16, 18), certifications=(-20, 28), projects=(0, 24), contact=(8, 24))

if __name__ == "__main__":
    from PIL import Image
    os.makedirs(OUT, exist_ok=True); names = sys.argv[1:] or list(VIEWS); assert set(names) <= set(VIEWS), "unknown id"
    for name in names:
        reset(); globals()[name](); dusk(); yaw, pitch = VIEWS[name]
        bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (*srgb("#d9d2ec"), 1); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.95      # brighter than the evening village
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.data.type == "SUN": o.data.energy = 2.4; a = math.radians(yaw - 40); o.rotation_euler = (-xyz((math.sin(a) * 30, 34, math.cos(a) * 30))).to_track_quat("-Z", "Y").to_euler()
        at, across = fit(yaw, pitch); png = snap(f"{WORK}/thumb_{name}.png", at, 60, yaw, pitch, 24, (PX * 2, PX * 2), 32, across * 1.02)
        out = os.path.join(OUT, name + ".webp"); Image.open(png).resize((PX, PX), Image.LANCZOS).save(out, "WEBP", quality=90, method=6); print(out, os.path.getsize(out), "bytes")
    # contact sheet on the card's navy, at full size and at 100 px
    s = Image.new("RGB", (len(VIEWS) * 264, 380), "#13233f")
    for i, name in enumerate(VIEWS):
        f = os.path.join(OUT, name + ".webp")
        if os.path.exists(f): t = Image.open(f).convert("RGBA"); s.paste(t, (i * 264, 0), t); t = t.resize((100, 100), Image.LANCZOS); s.paste(t, (i * 264 + 78, 268), t)
    s.save(f"{WORK}/thumbs_sheet.png"); print(f"{WORK}/thumbs_sheet.png")
