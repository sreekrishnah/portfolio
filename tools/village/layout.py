"""The plan of the village: writes app/village/scene/layout.json, which both Blender and the website use.

Everything follows a rule, nothing is dropped in by hand:
- one axis (x = 0): arch, avenue, fountain, Christmas tree, Achievements, cottage square; the other districts stand in mirrored pairs;
- seven roads run straight from the plaza to the districts; footpaths run on over a bridge to a lookout on the far bank;
- lamps stand in pairs across every road, eight equal garden beds fill the gaps round the plaza;
- rocks stand in four groups; fences follow the river banks; trees stand only along the avenue, the far banks and the northern edge.
The script stops if two things touch. Run: python tools/village/layout.py
"""
import json, math, os
r2 = lambda v: round(v, 2)
H = math.hypot
CAM = dict(fov=24, pitch=40, dist=108.0, x=-5.4)

# ── districts and roads ──────────────────────────────────────────────────────
PLAZA = dict(x=0.0, z=0.6, r=5.91); GATE = [0.0, 22.6]
PADS = dict(welcome=dict(x=-13.4, z=14.6, r=4.7), expertise=dict(x=-15.8, z=2.0, r=5.83), experience=dict(x=-14.9, z=-13.0, r=6.63), achievements=dict(x=0.0, z=-19.2, r=5.93),
            certifications=dict(x=14.9, z=-13.0, r=6.79), projects=dict(x=15.8, z=2.0, r=5.56), contact=dict(x=13.4, z=14.6, r=4.91))
def along(a, b, k): l = H(b[0] - a[0], b[1] - a[1]); return [r2(a[0] + (b[0] - a[0]) / l * k), r2(a[1] + (b[1] - a[1]) / l * k)]
def link(a, b, ra, rb, w): l = H(b[0] - a[0], b[1] - a[1]); return dict(a=along(a, b, ra), b=along(a, b, l - rb), w=w)
at = lambda p: (p["x"], p["z"])
roads = {k: link(at(PLAZA), at(p), PLAZA["r"] - 0.4, p["r"] - 0.4, 2.5) for k, p in PADS.items()}
roads["gate"] = dict(a=[0.0, r2(PLAZA["z"] + PLAZA["r"] - 0.4)], b=[0.0, r2(GATE[1] - 3.5)], w=3.2)
avenue = dict(a=[0.0, r2(GATE[1] - 4)], b=[0.0, r2(GATE[1] + 26)], w=5.2)

# ── rivers, bridges on their footpaths, lookouts ─────────────────────────────
rivers = [dict(w=3.6, pts=[[-36.5, -27], [-35, -21], [-33.4, -17], [-33, -13], [-33, -9], [-34.2, -2], [-34, 5], [-31.8, 10.5], [-31.4, 14.6], [-30.8, 18.5], [-27.5, 23.5], [-22, 27], [-16, 29.5], [-12.6, 34], [-12, 42], [-14, 60]]),
          dict(w=3.6, pts=[[34.9, -14.4], [34.6, -12.2], [33.7, -8.2], [32.9, -3.5], [34.2, 1.5], [34, 6], [31.8, 10.5], [31.4, 14.6], [31.4, 18.5], [32.6, 25], [34.6, 34], [34.6, 46], [33, 62]])]
pool = [[30.2, -15.2], [32.4, -13], [35.3, -12.4], [38.4, -13], [40.6, -15.2], [38.6, -16.9], [35.4, -17.4], [32.2, -16.9]]
waterfall = [35.4, -16.2]
CROSSINGS = [("welcome", (-31.4, 14.6)), ("contact", (31.4, 14.6)), ("experience", (-33.0, -13.0)), ("certifications", (33.75, -8.4))]
SPAN = 3.35                                                    # half a bridge, with its last plank
bridges, paths, lookouts = [], [], {}
for k, c in CROSSINGS:
    p = PADS[k]; l = H(c[0] - p["x"], c[1] - p["z"]); end = along(at(p), c, l + SPAN + 4.0)
    bridges.append([*c, r2(-math.atan2(c[1] - p["z"], c[0] - p["x"]) if c[0] > p["x"] else -math.atan2(p["z"] - c[1], p["x"] - c[0]))])
    lookouts["over_" + k] = dict(x=end[0], z=end[1], r=2.3)
    paths += [dict(a=along(at(p), c, p["r"] - 0.4), b=along(at(p), c, l - SPAN), w=1.9), dict(a=along(at(p), c, l + SPAN), b=along(at(p), end, l + SPAN + 4.0 - 1.9), w=1.9)]
# cottages round a small square north of Achievements
SQUARE = dict(x=0.0, z=-32.6, r=2.9); lookouts["square"] = SQUARE
cottages = [[0.0, -39.2, 0.0], [-9.4, -34.4, 0.62], [9.4, -34.4, -0.62]]
paths.append(link(at(PADS["achievements"]), at(SQUARE), PADS["achievements"]["r"] - 0.4, 2.5, 1.9))
for x, z, _ in cottages[1:]: paths.append(link(at(SQUARE), (x, z), 2.5, 2.75, 1.5))
discs = [*PADS.values(), PLAZA, *lookouts.values()]

# ── measuring ────────────────────────────────────────────────────────────────
def seg(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return H(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)
ways = [*roads.values(), avenue, *paths]
def free(x, z):
    """Metres of open ground round a point: to paving, water, arch, bridges and rocks of the waterfall."""
    p = (x, z); out = [H(x - c["x"], z - c["z"]) - c["r"] - 0.75 for c in discs] + [seg(p, w["a"], w["b"]) - w["w"] / 2 - 0.45 for w in ways]
    out += [seg(p, a, b) - 2.55 for r in rivers for a, b in zip(r["pts"], r["pts"][1:])] + [min(seg(p, a, b) for a, b in zip(pool, pool[1:] + pool[:1])) - 0.8]
    out += [max(abs(x) - 7.4, abs(z - GATE[1]) - 2.0), H(x - 35.4, z + 21) - 7.5] + [H(x - a, z - b) - 2.9 for a, b, _ in cottages]
    for bx, bz, ry in bridges: u, v = (x - bx) * math.cos(ry) - (z - bz) * math.sin(ry), (x - bx) * math.sin(ry) + (z - bz) * math.cos(ry); out.append(max(abs(u) - SPAN - 0.3, abs(v) - 1.7))
    return min(out)
taken = []                                                     # (x, z, radius, name)
def put(name, x, z, r, must=True):
    """Claims a round spot. must: it is part of the design, so a clash is an error; otherwise the place in the row stays empty."""
    clash = next((t for t in taken if H(x - t[0], z - t[1]) < r + t[2]), None); gap = free(x, z) - r
    if clash or gap < 0:
        assert not must, f"{name} at {x:.1f}, {z:.1f}: " + (f"touches {clash}" if clash else f"{-gap:.2f} m into paving, water or a building")
        return False
    taken.append((x, z, r, name)); return True
def mirrored(*items): return [q for x, *rest in items for q in ([x, *rest], [-x, *rest])]
def bank(river, side, off, step, start=0.0):
    """Points along a river at a fixed distance from its middle. side: -1 = village side, 1 = far side."""
    pts = river["pts"]; out, s, nxt = [], 0.0, start
    for a, b in zip(pts, pts[1:]):
        l = H(b[0] - a[0], b[1] - a[1]); nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
        if (nx * (a[0] + b[0])) * side < 0: nx, nz = -nx, -nz
        while nxt <= s + l: t = (nxt - s) / l; out.append((a[0] + (b[0] - a[0]) * t + nx * off, a[1] + (b[1] - a[1]) * t + nz * off)); nxt += step
        s += l
    return out

# ── lamps in pairs ───────────────────────────────────────────────────────────
lamps = []
def pair(w, t, h, off=0.85):
    (ax, az), (bx, bz) = w["a"], w["b"]; l = H(bx - ax, bz - az); nx, nz = (bz - az) / l, -(bx - ax) / l; d = w["w"] / 2 + off
    for s in (-1, 1): x, z = ax + (bx - ax) * t + nx * d * s, az + (bz - az) * t + nz * d * s; put("lamp", x, z, 0.3); lamps.append([r2(x), r2(z), h])
for k, p in PADS.items():                                      # one pair at the entrance of every district: they frame it instead of standing before the camera
    w = roads[k]; l = H(w["b"][0] - w["a"][0], w["b"][1] - w["a"][1]); pair(w, (H(p["x"], p["z"] - PLAZA["z"]) - p["r"] - 0.8 - PLAZA["r"] + 0.4) / l, 3.4)
pair(roads["gate"], 0.5, 3.4)
for z in (28.6, 36.6, 44.6): pair(dict(a=[0, z], b=[0, z + 1], w=5.2), 0, 3.8, 1.0)
for w in paths[:8:2]: pair(w, 0.8, 3.1)                         # before the bridge
pair(paths[8], 0.5, 3.1)

# ── eight equal garden beds round the plaza ──────────────────────────────────
angle = lambda w: math.atan2(w["b"][1] - PLAZA["z"], w["b"][0] - PLAZA["x"]) % math.tau
turns = sorted(angle(w) for w in roads.values()); beds = [(a + b) / 2 for a, b in zip(turns, [*turns[1:], turns[0] + math.tau])]
BED = 8.35                                                      # hedge radius; plaza.py sweeps the hedges themselves
shrubs, flowers = [], []
polar = lambda a, r: (PLAZA["x"] + math.cos(a) * r, PLAZA["z"] + math.sin(a) * r)
for i, a in enumerate(beds):
    x, z = polar(a, BED); put("hedge", x, z, 0.9)
    x, z = polar(a, 10.1); put("flower bush", x, z, 0.7); flowers.append([r2(x), r2(z), 1.5])

# ── entrance: hedges and flower beds in front of the arch ────────────────────
hedges = []
for s in (-1, 1):
    hedges.append([s * 7.9, GATE[1], s * 11.6, GATE[1]]); hedges.append([s * 5.3, 30.2, s * 5.3, 35.0]); hedges.append([s * 5.3, 38.2, s * 5.3, 43.0])
    for z in (22.6,): [taken.append((s * x, z, 0.6, "hedge")) for x in (8.4, 9.8, 11.2)]
    [taken.append((s * 5.3, z, 0.6, "hedge")) for z in (30.6, 32.6, 34.6, 38.6, 40.6, 42.6)]
    for x, z in ((3.3, 13.4), (4.3, -30.0), (12.6, 22.6)): put("cypress", s * x, z, 0.5); shrubs.append([s * x, z, 2.4, "cypress"])   # pairs at both ends of the axis
    put("flower bush", s * 5.6, 26.4, 0.9); flowers.append([s * 5.6, 26.4, 1.9])

# ── boards: beside each building in its own shot, out of the others, clear in the overview; third value: turn towards that shot ──
SHOTS = dict(welcome=(18, 7.65, 76), expertise=(50, 12, 59), experience=(48, 16.7, 53), achievements=(0, 13.2, 56), certifications=(-48, 14.2, 60), projects=(13, 13.2, 58), contact=(25, 12.2, 57))
SI, CO = math.sin(math.radians(40)), math.cos(math.radians(40)); FOC = 941 / 2 / math.tan(math.radians(12))
def shot(x, y, z, w, h):
    vx, vy, vz = x - CAM["x"], y - CAM["dist"] * SI, z - CAM["dist"] * CO; d = -(vy * SI + vz * CO); u, v, k = 836 + vx / d * FOC, 470.5 - (vy * CO - vz * SI) / d * FOC, FOC / d; return (u - w * k / 2, v - h * k * CO, u + w * k / 2, v + 4)
over = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
houses = {k: shot(p["x"], .2, p["z"] + p["r"] * .35, p["r"] * 1.15, dict(experience=13, welcome=3.3, contact=4.2).get(k, 5)) for k, p in PADS.items()}
fixed = [(0, 0, 420, 325), (1340, 0, 1672, 70), (1290, 790, 1672, 941), shot(*GATE[:1], 0, GATE[1] + 1, 13, 7)]
WIDE = dict(welcome=2.6, expertise=3.3, experience=3.5, achievements=4.2, certifications=5.2, projects=4.3, contact=3.0)   # half the width of what stands on the pad, as its own shot sees it
def in_front(k, x, z):
    """Would a board at (x, z) stand between the camera and the building in the shot of district k?"""
    p = PADS[k]; fr, dist, fov = SHOTS[k]; a = math.radians(fr); dx, dz = x - p["x"] - dist * math.sin(a), z - p["z"] - dist * math.cos(a)
    dep = -dx * math.sin(a) - dz * math.cos(a); side = dx * math.cos(a) - dz * math.sin(a)
    return 0 < dep < dist and abs(side) - 2.1 < dep * math.tan(math.radians(fov / 2)) * 1.06
EYE = dict(welcome=3.4, expertise=4.7, experience=5.4, achievements=4.8, certifications=5, projects=5, contact=4.6)   # camera heights, as in journey.ts
posts = {k: [] for k in PADS}                                   # lamps in every shot: (distance, sideways, height)
for k, p in PADS.items():
    for x, z, h in lamps: fr, dist, _ = SHOTS[k]; a = math.radians(fr); dx, dz = x - p["x"] - dist * math.sin(a), z - p["z"] - dist * math.cos(a); posts[k].append((-dx * math.sin(a) - dz * math.cos(a), dx * math.cos(a) - dz * math.sin(a), h))
spots = {}
for k, p in PADS.items():                                      # every spot that suits one district: [(cost, x, z, picture in the overview, turn)]
    fr, dist, fov = SHOTS[k]; a = math.radians(fr); cam = (p["x"] + dist * math.sin(a), p["z"] + dist * math.cos(a)); f = (-math.sin(a), -math.cos(a)); rt = (-f[1], f[0]); half = math.tan(math.radians(fov / 2)) * 1.06; spots[k] = []
    for deg in range(0, 360, 3):
        for r in (p["r"] + 2 + q * 0.5 for q in range(14)):   # as close to the pad as the shot allows
            x, z = p["x"] + math.cos(math.radians(deg)) * r, p["z"] + math.sin(math.radians(deg)) * r; dx, dz = x - cam[0], z - cam[1]; dep = dx * f[0] + dz * f[1]
            if dep < 5.5 or free(x, z) < 1.1 or any(H(x - t[0], z - t[1]) < 1.9 + t[2] for t in taken) or any(in_front(q, x, z) for q in PADS if q != k): continue
            nx = (dx * rt[0] + dz * rt[1]) / dep / half; hw = 2.1 / dep / half
            if abs(nx) + hw > 0.92 or (dep > dist - 3 and abs(nx * half * dist) - 1.9 * dist / dep < WIDE[k]) or (dep <= dist - 3 and abs(nx) < .45): continue
            lamp = sum(0.5 < q[0] < dep and EYE[k] - (EYE[k] - q[2]) * dep / q[0] > 1.2 and abs(q[1] / q[0] - nx * half) < 1.9 / dep + 0.3 / q[0] for q in posts[k])   # lamps in front of it: only where there is no better spot
            R = shot(x, 0, z, 4.8, 4.4); area = (R[2] - R[0]) * (R[3] - R[1])
            if any(over(R, h) > 0.2 * area for q, h in houses.items() if PADS[q]["z"] > z) or any(over(R, q) for q in fixed) or R[0] < 8 or R[2] > 1664 or R[1] < 8: continue   # hidden by nothing, inside the window
            spots[k].append((lamp * 2 + 1.6 * sum(over(R, h) for h in houses.values()) / area + max(0, dep - dist) * 0.05 + (r - p["r"]) * 0.12, x, z, R, math.atan2(-dx, -dz)))
    spots[k].sort(key=lambda q: q[0])
def covers(k, a, b):
    """Does another board b show at the board a of district k in its shot, before or closely behind it?"""
    p = PADS[k]; fr, dist, _ = SHOTS[k]; t = math.radians(fr); u = []
    for c in (a, b): dx, dz = c[1] - p["x"] - dist * math.sin(t), c[2] - p["z"] - dist * math.cos(t); dep = -dx * math.sin(t) - dz * math.cos(t); u.append((dep, (dx * math.cos(t) - dz * math.sin(t)) / max(dep, .1), 2.15 / max(dep, .1)))
    return 0 < u[1][0] < u[0][0] * 2.2 and abs(u[0][1] - u[1][1]) < u[0][2] + u[1][2]
apart = lambda k, a, q, b: not over(a[3], b[3]) and H(a[1] - b[1], a[2] - b[2]) > 4 and not covers(k, a, b) and not covers(q, b, a)
def choose(left, got, cost):
    """Best set of seven spots whose boards do not cover each other in the overview."""
    global best
    if not left: best = (cost, got); return
    k = left[0]
    for c in spots[k]:
        if cost + c[0] + sum(spots[q][0][0] for q in left[1:]) >= best[0]: break
        if all(apart(k, c, q, o) for q, o in got.items()): choose(left[1:], {**got, k: c}, cost + c[0])
best = (1e9, None); assert all(spots.values()), f"no place for a board: { {k: len(v) for k, v in spots.items()} }"
choose(sorted(spots, key=lambda k: len(spots[k])), {}, 0); assert best[1], f"the boards do not fit side by side: { {k: len(v) for k, v in spots.items()} }"
signs = {k: [r2(best[1][k][1]), r2(best[1][k][2]), r2(best[1][k][4])] for k in PADS}
taken += [(x, z, 1.7, "board") for x, z, _ in signs.values()]

# ── rocks only in groups: two ridges in the north, two in the foreground ────
rocks = []
def rock(x, z, w):
    put("rock", x, z, w * 0.52); rocks.append([r2(x), r2(z), w])
for x, z, w in ((-26.6, -33.5, 5.4), (-21.6, -38, 6.2), (-31.8, -37.5, 5.2), (-26.5, -42.5, 5), (24, -33.5, 5.4), (20.6, -39, 6.2), (26.5, -41, 5), (16.4, -44.5, 4.4), (-16.2, -44.5, 4.4),
                (-33.6, 27, 5.4), (-28.2, 31.6, 6.4), (-21.6, 33.8, 5), (-34.5, 33.2, 4.6), (38.8, 26.6, 5.4), (27.6, 32.6, 6), (22.4, 36.4, 4.6), (40.6, 33.4, 4.6)): rock(x, z, w)

# ── fences along the village side of both rivers, open at the footpaths ──────
fences = []
for i, r in enumerate(rivers):
    run = []
    for x, z in bank(r, -1, 3.35, 1.7, 0.4):
        ok = -10.5 < z < 19.5 and free(x, z) > 0.05 and all(H(x - t[0], z - t[1]) > t[2] + 0.25 for t in taken)
        if ok: run.append([r2(x), r2(z)])
        if not ok or z > 19.5:
            if len(run) > 4: fences.append(run)
            run = []
    if len(run) > 4: fences.append(run)
taken += [(x, z, 0.3, "fence") for f in fences for x, z in f]

# ── trees in rows ────────────────────────────────────────────────────────────
autumn = [[x, z, h] for x, z, h in ((-41.4, 19.6, 4.4), (41.4, 19.6, 4.4)) if put("autumn tree", x, z, h * 0.4)]
pines = []
def pine(x, z, h): put("pine", x, z, h * 0.32 + 0.1); pines.append([r2(x), r2(z), h])
for s in (-1, 1):                                              # all in mirrored rows on the outside; inside the rivers the village stays open
    for z in (29, 38, 47): pine(s * 8.0, z, 4.7)                                                          # avenue
    pine(s * 12.4, -29.2, 4.2)                                                                            # either side of Achievements
    for x, z in ((41.8, 1.4), (40.6, 8.4)): pine(s * x, z, 5.0)                            # far banks
for j in range(-3, 4): pine(j * 6.6, -48.5 + abs(j) * 0.4, 5.0)                                            # northern tree line

out = dict(cam=CAM, plaza=PLAZA, pads=PADS, gate=GATE, roads=roads, avenue=avenue, paths=paths, lookouts=lookouts, beds=[round(a, 4) for a in beds], bed=BED, rivers=rivers, pool=pool, waterfall=waterfall,
           bridges=bridges, cottages=cottages, signs=signs, lamps=lamps, hedges=hedges, shrubs=shrubs, flowers=flowers, rocks=rocks, autumn=autumn, pines=pines, fences=fences)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "..", "app", "village", "scene", "layout.json"), "w"), separators=(",", ":"))
print({k: len(v) for k, v in out.items() if isinstance(v, list)}, "\nsigns", signs, "\nbridges", bridges)
