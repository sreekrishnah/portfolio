"""Paints public/village/loader.webp, the night camp behind the loading screen, from the village's own models.

The middle top and the middle bottom stay calm: the page writes the name and the progress there.
Run: python tools/village/loader.py [--draft]
"""
import importlib, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from lib import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = (1920, 1080)
OUT = os.path.join(ROOT, "public", "village", "loader.webp")


def flame():
    for r, h, c, g in ((0.42, 1.5, "#ff6a1c", 1.0), (0.29, 1.05, "#ffb02e", 1.05), (0.16, 0.62, "#fff3c4", 1.2)):
        lathe([(0, 0), (r * 0.8, h * 0.08), (r, h * 0.25), (r * 0.72, h * 0.5), (r * 0.3, h * 0.78), (0, h)], c, (0, 0.2, 0.75 - r * 1.6), n=14, glow=g)
    light((0, 1.1, 0.9), 900, "#ff8a35", 0.5)


def post_lantern():
    box(0.26, 4.3, 0.26, "wood", bevel=0.05); box(1.7, 0.2, 0.22, "wood", (-0.6, 3.85, 0), bevel=0.05); box(0.14, 0.95, 0.14, "wood_dark", (-0.28, 3.15, 0), (0, 0, 0.75), bevel=0.03)
    tube([(-1.15, 3.85, 0), (-1.15, 3.5, 0)], 0.025, "iron")
    cyl(0.06, 0.36, 0.24, "iron", (-1.15, 3.28, 0), n=6, smooth=False); cyl(0.26, 0.2, 0.6, "glow", (-1.15, 2.68, 0), n=6, bevel=0, glow=1.5, smooth=False); cyl(0.3, 0.26, 0.09, "iron", (-1.15, 2.6, 0), n=6)
    for i in range(6): a = i / 6 * math.tau; box(0.04, 0.62, 0.04, "iron", (-1.15 + math.cos(a) * 0.24, 2.68, math.sin(a) * 0.24), bevel=0)
    light((-1.15, 2.95, 0.5), 260, rad=0.3)


def signpost():
    box(0.24, 3.2, 0.24, "wood_dark", bevel=0.05)
    for y, t in ((2.35, 0.03), (1.5, -0.03)): prism([(-0.85, 0), (0.75, 0), (1.15, 0.26), (0.75, 0.52), (-0.85, 0.52)], 0.13, "wood_orange", (0.12, y, 0.17), (0, 0, t))


def mountain(x, z, r, h, seed):
    """Faceted peak with a snow cap; far ones sink into the night."""
    rnd = random.Random(seed); n = 9; bm = bmesh.new(); far = min(1, max(0, (-z - 20) / 30)); rock, snow = mat("#4a5684" if far < 0.6 else "#384a78"), mat("#a9acd4" if far < 0.6 else "#7f8cba")
    ring = lambda k: [bm.verts.new(xyz((math.cos(i / n * math.tau) * r * k * rnd.uniform(0.85, 1.15), h * (1 - k) * rnd.uniform(0.9, 1.06), math.sin(i / n * math.tau) * r * k * 0.6))) for i in range(n)]
    a, b, c = ring(1.0), ring(0.6), ring(0.33); top = bm.verts.new(xyz((0, h, 0)))
    for p, q in ((a, b), (b, c)):
        for i in range(n): j = (i + 1) % n; bm.faces.new((p[i], p[j], q[j], q[i]))
    caps = [bm.faces.new((c[i], c[(i + 1) % n], top)) for i in range(n)]
    for f in caps: f.material_index = 1
    from lib import _obj
    _obj(bm, rock, (x, -0.4, z), (0, 0, 0), 0, 0, 1, False, "mountain").data.materials.append(snow)


def scene():
    W, N = importlib.import_module("models.welcome"), importlib.import_module("models.nature")
    box(400, 0.1, 300, mat("#10244a", rough=0.12), (0, -0.35, -90), bevel=0, name="lake")
    ball(1, "#3c5a48", (0, -0.42, 0), (9.6, 0.5, 4.2), sub=4); ball(1, "#b89c93", (0.3, -0.3, 1.2), (3.6, 0.42, 2.2), sub=4)
    with placed((0.2, 0.04, -0.2), 0.3): W.tent()
    with placed((0.9, 0.08, 2.35)): W.campfire(); flame()
    with placed((-2.75, 0.02, 1.35), 0.4): W.backpack()
    for p, r, s in (((4.15, 0, 0.5), 0.3, 0.75), ((4.0, 0.6, 0.45), 0.7, 0.55)):
        with placed(p, r, s): W.camp_crate()
    with placed((3.35, 0, -0.5)): post_lantern()
    with placed((4.85, 0, 0.1), -0.15): signpost()
    for x, z, s in ((-4.5, -0.6, 0.86), (-6.4, 0.2, 0.55), (3.0, -2.2, 0.4)):
        with placed((x, 0, z), x, s): N.pine()
    for x, z, w, s in ((-7.3, 1.1, 2.3, 3), (-5.5, 1.9, 0.9, 5), (5.9, 1.2, 1.1, 8), (6.9, 0.3, 0.8, 9)):
        with placed((x, -0.12, z), s): N.boulder(s, w)
    for x, z, s in ((-4.2, 2.1, 0.8), (6.4, 2.0, 0.9), (-6.2, 2.4, 0.7)):
        with placed((x, -0.05, z)): W.clump(0, 0.0, s, 4, int(x * 3))
    # shores with cottages, and the waterfall
    for x, y, z, w in ((-13.5, -0.7, -14, 7), (11.2, -0.7, -14, 5), (22.5, 0.8, -20, 7)): ball(1, "#33504a", (x, y, z), (w, 1.5 if y < 0 else 3.4, 4), sub=4)
    for i, (x, y, z, s, r) in enumerate(((-13.5, 0.75, -13.4, 0.95, 0.35), (11.2, 0.75, -13.4, 0.75, -0.3), (22.3, 4.05, -19.4, 0.9, -0.4))):
        with placed((x, y, z), r, s): N.cottage(i)
    for x, z, s in ((-10, -13, 0.6), (-17, -14.5, 0.8), (13.6, -14, 0.45), (8.6, -14.2, 0.6)):
        with placed((x, 0.35, z), x, s): N.pine()
    with placed((16.6, -0.4, -15.5), -0.2, 0.85): N.waterfall(); box(3.5, 6.1, 0.4, "#3f9fdc", (0, 0, -0.5), bevel=0.15, glow=0.55); [box(w, h, 0.42, "#6cc0ee", (x, y, -0.44), bevel=0.06, glow=0.56) for x, w, y, h in ((-1.35, 0.2, 0.2, 4.2), (-0.8, 0.34, 1.6, 4.4), (-0.1, 0.16, 0, 3.6), (0.45, 0.3, 0.9, 5.1), (1.1, 0.18, 0.1, 5.6))]; [ball(0.6, "#d9f2ff", (x, 0.2, 0.3), (1, 0.6, 0.8), glow=0.7) for x in (-1.6, -0.6, 0.5, 1.5)]
    for i, (x, z, r, h) in enumerate(((-27, -30, 13, 12.5), (-17, -36, 9, 7.5), (-8.5, -40, 9, 6), (12, -40, 9, 6), (20, -36, 11, 9.5), (31, -40, 12, 9), (42, -36, 13, 12), (-41, -34, 13, 9))): mountain(x, z, r, h, i + 3)
    # blurred foreground frames the picture
    for x, y, z, w, s in ((-6.2, -1.7, 15, 3.4, 21), (-4.3, -1.7, 17, 1.7, 22), (-8.2, -0.9, 11, 2.8, 23), (6.3, -1.7, 15, 3.4, 24), (4.6, -1.7, 17, 1.6, 25)):
        with placed((x, y, z), s): N.boulder(s, w)
    for x, y, z, s in ((-10.6, -0.9, 6, 1.15), (8.9, -1.2, 10, 0.95)):
        with placed((x, y, z), x, s): N.pine()
    for x, z, s, seed in ((-5.0, 14.2, 0.75, 1), (5.2, 14.0, 0.8, 2)):
        with placed((x, -1.2, z), 0, s): N.flower_bush(1.3, seed)


def sky(w, h):
    """Navy night with stars and a coral and violet aurora."""
    t = np.linspace(0, 1, h)[:, None, None]; top, low = np.array([13, 27, 54]), np.array([36, 66, 112]); a = np.repeat(top + (low - top) * np.clip(t * 1.9, 0, 1) ** 1.4, w, 1)
    im = Image.fromarray(a.astype(np.uint8)); glow = Image.new("RGB", (w, h)); d = ImageDraw.Draw(glow)
    for x0, c, lean_, tall in ((0.70, (240, 120, 105), 0.30, 0.20), (0.80, (243, 160, 130), 0.24, 0.26), (0.90, (150, 92, 190), 0.22, 0.20)):
        for i in range(70):
            k = i / 69; x = (x0 + lean_ * k) * w; y = (0.27 - 0.30 * k + 0.02 * math.sin(k * 9 + x0 * 20)) * h; f = math.sin(k * math.pi) ** 0.7 * 1.25
            d.line([(x, y), (x + 0.02 * w, y - tall * h * (0.6 + 0.4 * math.sin(i * 1.7) ** 2))], fill=tuple(int(q * f) for q in c), width=int(w / 80))
    glow = glow.filter(ImageFilter.GaussianBlur(w / 46)); im = Image.fromarray((255 - (255 - np.asarray(im, float)) * (255 - np.asarray(glow, float) * 0.85) / 255).astype(np.uint8))
    d = ImageDraw.Draw(im); r = random.Random(8)
    for _ in range(60): x, y, s, b = r.random() * w, r.random() ** 1.3 * h * 0.42, r.choice((0.6, 0.8, 1, 1.5)) * w / 1920, r.randint(120, 235); d.ellipse([x - s, y - s, x + s, y + s], fill=(b, b, min(255, b + 15)))
    for x, y in ((0.23, 0.06), (0.86, 0.045)): q = w / 240; d.polygon([(x * w + a * q, y * h + b * q) for a, b in ((0, -1), (0.16, -0.16), (1, 0), (0.16, 0.16), (0, 1), (-0.16, 0.16), (-1, 0), (-0.16, -0.16))], fill=(255, 226, 210))
    return im


def main():
    draft = "--draft" in sys.argv; w, h = (960, 540) if draft else SIZE
    reset(); scene(); sc = bpy.context.scene; world = bpy.data.worlds.new("night"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb("#6f86cf"), 1); bg.inputs[1].default_value = 0.2
    moon = bpy.data.lights.new("moon", "SUN"); moon.energy = 0.75; moon.color = srgb("#b9c6ff"); moon.angle = 0.2; o = bpy.data.objects.new("moon", moon); sc.collection.objects.link(o); o.rotation_euler = (-xyz((-20, 34, 26))).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = "HORIZONTAL"; cam.angle = math.radians(50); cam.clip_end = 500
    co.location = xyz((0, 3.4, 28)); co.rotation_euler = (xyz((0, 0.9, 0)) - co.location).to_track_quat("-Z", "Y").to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = 27; cam.dof.aperture_fstop = 0.055
    raw = os.path.join(WORK, "loader.png"); sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = raw; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    for l in bpy.data.objects:
        if l.type == "LIGHT": l.visible_glossy = False  # the lake mirrors flames and windows, not bare bulbs
    cycles(16 if draft else 64)
    with lock(): bpy.ops.render.render(write_still=True)
    im = sky(w, h).convert("RGBA"); im.alpha_composite(Image.open(raw).convert("RGBA")); im = im.convert("RGB"); a = np.asarray(im, float)
    # the lower middle darkens towards the page's navy, where the progress bar stands
    y, x = np.mgrid[0:h, 0:w]; k = np.clip((y / h - 0.60) / 0.12, 0, 1) * np.clip(1.25 - np.abs(x / w - 0.5) / 0.30, 0, 1); k = (np.clip(k, 0, 1) * 0.82)[..., None]
    Image.fromarray((a * (1 - k) + np.array([14, 31, 61]) * k).astype(np.uint8)).save(os.path.join(WORK, "loader_draft.png") if draft else OUT, quality=80, method=6)
    print("triangles", tris())


if __name__ == "__main__": main()
