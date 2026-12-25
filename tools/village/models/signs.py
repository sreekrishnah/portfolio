"""The timber board of every district, after the Welcome Camp picture: one frame, a PART that the website copies to each spot of layout.json.

The website draws the face itself (scene/boards.ts): crisp letters in the page's own font. Boards stand on open ground, 18 cm below the paving.
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from lib import *
from welcome import warm, TIMBER, RAIL, ROPE, SNOW, PEACH, NAVY


def board():
    X, BAR, W, SH, LOW, TIP = 1.86, 3.4, 1.62, 3.1, 1.36, 0.78   # W, SH, LOW, TIP: outline of the face, the same in scene/boards.ts
    top = lambda x, y=0.0: y + 0.2 * (1 - (x / X) ** 2)
    for s in (-1, 1):
        o = s * X
        cyl(0.155, 0.19, 3.86, TIMBER, (o, 0, 0), n=10, bevel=0.03, seg=1); cyl(0.12, 0.17, 0.1, SNOW, (o, 3.84, 0), n=10, bevel=0.035); cyl(0.23, 0.29, 0.13, "stone_dark", (o, 0, 0), n=9, bevel=0.04, seg=1)
        for d in (-1, 1): tube([(o - 0.15, BAR - d * 0.17, 0.18), (o - 0.07, BAR - d * 0.08, 0.265), (o + 0.07, BAR + d * 0.08, 0.265), (o + 0.15, BAR + d * 0.17, 0.18), (o + 0.11, BAR + d * 0.17, -0.15), (o - 0.11, BAR - d * 0.17, -0.15)], 0.03, ROPE, n=6, closed=True)
        for y in (1.6, 2.86): box(0.26, 0.09, 0.1, PEACH, (s * (W + 0.07), y, 0), bevel=0.025)
    xs = [-X - 0.27 + i * (2 * X + 0.54) / 10 for i in range(11)]
    tube([(x, top(x, BAR), 0.12) for x in xs], 0.125, RAIL, n=12); tube([(x, top(x, BAR) + 0.085, 0.12) for x in xs[1:-1]], 0.075, SNOW, n=8)
    shield = [(-W, LOW), (0, TIP), (W, LOW), (W, SH)] + [(x, SH + 0.24 * (1 - (x / W) ** 2)) for x in (1.08, 0.54, 0, -0.54, -1.08)] + [(-W, SH)]
    prism(shield, 0.12, warm(PEACH, 0.4), bevel=0.02)


def build(): pass
PARTS = [dict(name="sign", build=board, at=(0, -0.18, 0), ry=0.0)]
ANCHORS = {}

if __name__ == "__main__":
    reset(); board(); print("triangles", tris()); shoot(os.path.join(WORK, "signs.png"), (0, 1.9, 0), 6, 0, 12, (640, 560), 16)
