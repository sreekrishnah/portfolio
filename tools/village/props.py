"""Small props shared by the districts. Local space: see lib.py. Keep signatures stable: every district uses these."""
import math
from lib import *


def spread(pts, step=1.6):
    """Even fence posts along a run of (x, z) points."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def arc(radius, start, end, step=1.5):
    """(x, z) points on a circle round the origin. 0 deg = +x, 90 deg = +z (towards the viewer)."""
    n = max(1, round(math.radians(abs(end - start)) * radius / step))
    return [(math.cos(math.radians(start + (end - start) * i / n)) * radius, math.sin(math.radians(start + (end - start) * i / n)) * radius) for i in range(n + 1)]


def fence(pts, y=0.0, style="wood", h=1.0):
    """Two-rail fence with snow-capped posts through (x, z) points."""
    post, rail = ("wood_dark", "wood") if style == "wood" else ("iron", "iron_light")
    t = 0.15 if style == "wood" else 0.09
    for i, (x, z) in enumerate(pts):
        box(t * 1.7, h, t * 1.7, post, (x, y, z), bevel=0.03, taper=0.9)
        snow_slab(t * 2.1, t * 2.1, 0.12, (x, y + h - 0.02, z))
        if i + 1 < len(pts):
            x2, z2 = pts[i + 1]; l = math.hypot(x2 - x, z2 - z); ry = -math.atan2(z2 - z, x2 - x)
            for k in (0.36, 0.74): box(l, t * 1.15, t * 0.75, rail, ((x + x2) / 2, y + h * k, (z + z2) / 2), (0, ry, 0), bevel=0.025)


def rim_fence(r, axis, gate=0.0, reach=70):
    """The fence every district has on its outer rim: even on both sides of axis (degrees), open for a footpath `gate` metres wide."""
    if not gate: return fence(arc(r, axis - reach, axis + reach, 1.55), h=0.88)
    a = math.degrees((gate / 2 + 0.45) / r)
    for s in (-1, 1): fence(arc(r, axis + s * a, axis + s * reach, 1.55), h=0.88)


def hedge(pts, y=0.0, h=0.8, w=0.8, kerb=True):
    """Clipped hedge of rounded leafy blocks along (x, z) points, on a stone kerb."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if kerb: box(l + 0.1, 0.16, w + 0.3, "stone_light", (mx, y, mz), (0, ry, 0), bevel=0.04)
        n = max(1, round(l / 0.7))
        for j in range(n):
            t = (j + 0.5) / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; s = i * 17 + j
            box(l / n + 0.04, h * (0.95 + (s * 37 % 10) / 80), w, "hedge" if s % 2 else "hedge_dark", (x, y + 0.1, z), (0, ry, 0), bevel=0.13, seg=3)
            for q in range(4): ball(0.17, "hedge", (x + ((s * 13 + q * 29) % 10 / 10 - 0.5) * l / n, y + h + 0.03, z + ((s * 7 + q * 41) % 10 / 10 - 0.5) * w * 0.7), (1, 0.55, 1), sub=1, jitter=0.12, seed=s + q)


def street_lamp(h=3.6, power=650):
    """Cast-iron lantern post, h metres tall."""
    with placed(s=h / 3.6):
        cyl(0.27, 0.34, 0.22, "iron", n=12); cyl(0.16, 0.25, 0.4, "iron", (0, 0.2, 0), n=12); cyl(0.075, 0.095, 1.9, "iron", (0, 0.55, 0), n=10)
        cyl(0.13, 0.13, 0.09, "iron_light", (0, 1.5, 0), n=12); cyl(0.29, 0.12, 0.2, "iron", (0, 2.4, 0), n=6)
        cyl(0.31, 0.21, 0.62, "glow", (0, 2.6, 0), n=6, bevel=0, glow=1.05, smooth=False)
        for i in range(6): a = i / 6 * math.tau; box(0.045, 0.64, 0.045, "iron", (math.cos(a) * 0.27, 2.6, math.sin(a) * 0.27), bevel=0)
        cyl(0.07, 0.42, 0.3, "iron", (0, 3.2, 0), n=6, smooth=False); ball(0.07, "iron", (0, 3.55, 0), sub=1)
        light((0, 2.45, 0.45), power, rad=0.3)


def bench(w=2.2):
    """Slatted wooden bench, seat facing +z."""
    for i in range(3): box(w, 0.09, 0.19, "wood_orange", (0, 0.5, 0.24 - i * 0.23), bevel=0.03)
    for i in range(3): box(w, 0.19, 0.08, "wood", (0, 0.68 + i * 0.24, -0.36 - i * 0.06), (-0.22, 0, 0), bevel=0.03)
    for x in (-w * 0.4, w * 0.4):
        for z in (0.24, -0.3): box(0.1, 0.5, 0.1, "iron", (x, 0, z), bevel=0.02)
        box(0.09, 1.3, 0.09, "iron", (x, 0, -0.36), (-0.16, 0, 0), bevel=0.02)


def crate(w=1.1, h=0.85, d=0.9, color="crate", lid="wood_orange"):
    """Planked box with corner posts."""
    box(w * 0.94, h, d * 0.94, "wood_dark", bevel=0.02)
    for i in range(3): box(w, h * 0.27, d, color, (0, h * (0.03 + i * 0.33), 0), bevel=0.03)
    for x in (-1, 1):
        for z in (-1, 1): box(0.11, h * 1.02, 0.11, lid, (x * w * 0.48, 0, z * d * 0.48), bevel=0.025)
    box(w * 1.05, 0.09, d * 1.05, lid, (0, h, 0), bevel=0.03)


def topiary(h=1.6):
    """Small clipped tree in a stone planter."""
    box(0.9, 0.36, 0.9, "stone_light", bevel=0.07); box(0.7, 0.06, 0.7, "wood_dark", (0, 0.33, 0), bevel=0)
    for r, y in ((0.46, 0.62), (0.37, 0.98), (0.24, 1.3)): ball(r, "leaf", (0, y * h / 1.6, 0), (1, 0.85, 1), sub=2, jitter=0.07, smooth=False, seed=int(y * 9))
