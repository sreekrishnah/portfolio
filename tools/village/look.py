"""Pictures of the assembled village in Cycles light, before anything is baked: python tools/village/look.py full top welcome@0 river_w ...

full = the website's overview; top = plan from above; any other name = a district or corner, with @yaw to walk round it.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from lib import *

L = json.load(open(os.path.join(B.SCENE, "layout.json")))
SPOTS = dict(gate=(*L["gate"], 17), plaza=(L["plaza"]["x"], L["plaza"]["z"], 24), **{k: (p["x"], p["z"], p["r"] * 2.9) for k, p in L["pads"].items()}, square=(0, -34, 26), waterfall=(35, -12, 26),
             river_w=(-32, 3, 34), river_e=(32, 3, 34), front_w=(-22, 27, 30), front_e=(24, 28, 30), avenue=(0, 33, 24), ridge_w=(-24, -36, 28), ridge_e=(24, -36, 28))


def main():
    t = time.time(); reset(); frame = B.assemble(L)[1]["sign"][0]; dusk()
    for x, z, ry in L["signs"].values():  # the website copies the one frame to its seven places
        for o in frame: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.matrix_world = B.place(x, 0, z, ry) @ o.matrix_world
    for o in frame: o.hide_render = True
    print("assembled", round(time.time() - t), "s, triangles", tris(), flush=True)
    for name in sys.argv[1:]:
        bpy.context.scene.render.use_border = bpy.context.scene.render.use_crop_to_border = False  # left on by B.look
        n, _, yaw = name.partition("@"); out = os.path.join(WORK, f"look_{name.replace('@', '_')}.png")
        if n == "full": shoot(out, (L["cam"]["x"], 0, 0), 81.6, int(yaw or 0), 40, (1200, 675), 20, ground=False)
        elif n == "top": shoot(out, (0, 0, 2), 100, 0, 89.9, (1200, 1200), 12, ground=False)
        else: x, z, w = SPOTS[n]; B.look(out, (x, 1.2, z), w, int(yaw or 0), 38, (640, 480), 16)
        print(name, round(time.time() - t), "s", flush=True)


main()
