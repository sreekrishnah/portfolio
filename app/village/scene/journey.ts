// Camera maths, free of React and the DOM so journey.check.ts can prove it.
// The scroll journey: overview -> gate -> through the arch -> plaza -> seven districts -> overview.
import * as THREE from "three";
import type { ZoneId } from "../data/portfolioData";
import { BOARDS, CAM, DESIGN_ASPECT, GATE, LAYOUT, PADS, PLAZA, type V3 } from "./layout";

export type Stop = ZoneId | "overview" | "gate" | "plaza" | "end";
/** over: 1 = the whole village in view. panel: 1 = detail panel open. */
type Shot = { pos: V3; look: V3; fov: number; stop?: Stop; over?: number; panel?: number };
const { lerp, clamp, degToRad, radToDeg, smoothstep } = THREE.MathUtils;
const [gx, gz] = GATE;

/**
 * Shot of a district, low and close so that it stands before the mountains and the sky: compass direction (degrees, 0 = from the
 * south, 90 = from the east) and distance from the pad centre, camera height, height of the point looked at.
 */
const at = (id: ZoneId, from: number, dist: number, y: number, lookY: number, fov: number): Shot => {
  const p = PADS[id], a = degToRad(from);
  return { pos: [p.x + dist * Math.sin(a), y, p.z + dist * Math.cos(a)], look: [p.x, lookY, p.z], fov, stop: id, panel: 1 };
};
const pitch = degToRad(CAM.pitch);
const OVERVIEW: Shot = { pos: [CAM.x, CAM.dist * Math.sin(pitch), CAM.dist * Math.cos(pitch)], look: [CAM.x, 0, 0], fov: CAM.fov, over: 1 };

const SHOTS: Shot[] = [
  { ...OVERVIEW, stop: "overview" },
  { pos: [gx - 0.6, 24, gz + 38], look: [gx, 2.5, gz - 4], fov: 34 },
  { pos: [gx, 3.2, gz + 17], look: [gx, 3.6, gz - 4], fov: 46, stop: "gate" },
  { pos: [gx, 2.6, gz + 1], look: [gx + 0.6, 2.4, gz - 12], fov: 50 },
  { pos: [PLAZA.x - 0.5, 5.4, PLAZA.z + 13.4], look: [PLAZA.x, 2.2, PLAZA.z], fov: 46, stop: "plaza" },
  { pos: [-6.4, 4.8, 17.4], look: [-11, 2, 10], fov: 62 }, // round the lamp and the gate
  at("welcome", 18, 7.65, 3.4, 1.15, 76),
  { pos: [-5.6, 4.8, 15.4], look: [-14.6, 2, 8], fov: 65, panel: 1 },
  at("expertise", 50, 12, 4.7, 1.7, 59),
  at("experience", 48, 16.7, 5.4, 3.4, 53),
  { pos: [-3.2, 5.6, -4.6], look: [-6.5, 2.8, -17.5], fov: 56, panel: 1 }, // round the Christmas tree
  at("achievements", 0, 13.2, 4.8, 2.2, 56),
  at("certifications", -48, 14.2, 5, 2, 60),
  { pos: [15.8, 8.8, 8.6], look: [15.4, 2.2, -1], fov: 55, panel: 1 }, // over the roof of Contact
  at("projects", 13, 13.2, 5, 2.2, 58),
  { pos: [16.6, 5.4, 20], look: [14.5, 2.2, 8], fov: 53, panel: 1 }, // between the station and the pines
  at("contact", 25, 12.2, 4.6, 1.8, 57),
  { pos: [2, 34, 58], look: [0, 0, 4], fov: 32 },
  { ...OVERVIEW, stop: "end" },
];

/** Indices into SHOTS where the scroll rests. */
const REST = SHOTS.flatMap((s, i) => (s.stop ? [i] : []));
export const STOPS = REST.map((i) => SHOTS[i].stop!);
export const LAST = REST.length - 1;
export const stopIndex = (id: Stop) => STOPS.indexOf(id);
/** The stop being shown at p, or null while travelling. */
export const restingAt = (p: number) => (Math.abs(p - Math.round(p)) < 0.36 ? STOPS[Math.round(p)] : null);

const curve = (pick: (s: Shot) => V3) => new THREE.CatmullRomCurve3(SHOTS.map((s) => new THREE.Vector3(...pick(s))), false, "catmullrom", 0.35);
const posCurve = curve((s) => s.pos), lookCurve = curve((s) => s.look);

export const newPose = () => ({ pos: new THREE.Vector3(), look: new THREE.Vector3(), pivot: new THREE.Vector3(), fov: 24, over: 1, panel: 0 });
type Pose = ReturnType<typeof newPose>;

/** Holds still around each stop, eases in between. */
const dwell = (f: number) => THREE.MathUtils.smootherstep(f, 0.16, 0.84);

/** Camera at scroll position p (0..LAST, in stops). */
export function sample(p: number, out: Pose) {
  const q = clamp(p, 0, LAST - 1e-6), i = Math.floor(q);
  const s = REST[i] + dwell(q - i) * (REST[i + 1] - REST[i]), u = s / (SHOTS.length - 1);
  posCurve.getPoint(u, out.pos);
  lookCurve.getPoint(u, out.look);
  out.pos.y = Math.max(MIN_Y, out.pos.y);
  const a = SHOTS[Math.floor(s)], b = SHOTS[Math.min(SHOTS.length - 1, Math.floor(s) + 1)], k = s % 1;
  out.fov = lerp(a.fov, b.fov, k);
  out.over = lerp(a.over ?? 0, b.over ?? 0, k);
  out.panel = lerp(a.panel ?? 0, b.panel ?? 0, k);
  // the overview looks a little beside the plaza, to leave room for the header, but turns round the plaza itself
  out.pivot.set(PLAZA.x - CAM.x, 0, PLAZA.z).multiplyScalar(out.over).add(out.look);
  return out;
}

// ── Things the camera must not enter ─────────────────────────────────────────
const MIN_Y = 1.8;
type Solid = { x: number; z: number; r: number; h: number };
export const BUILDINGS: Array<Solid & { id: ZoneId }> = (Object.keys(PADS) as ZoneId[]).map((id) => ({ id, x: PADS[id].x, z: PADS[id].z, r: PADS[id].r * 0.6, h: id === "experience" ? 9 : 6 }));
export const PIERS: Solid[] = [-1, 1].map((s) => ({ x: gx + s * 4.75, z: gz, r: 1.9, h: 7 }));
export const NATURE: Solid[] = [
  { x: PLAZA.x, z: PLAZA.z - 3.75, r: 1.7, h: 5.5 }, // tree and fountain
  { x: PLAZA.x, z: PLAZA.z, r: 2.2, h: 3.2 },
  ...BOARDS.map(({ at: [x, , z] }) => ({ x, z, r: 1.9, h: 3.9 })),
  { x: LAYOUT.waterfall[0], z: LAYOUT.waterfall[1] - 5, r: 8, h: 12.4 },
  ...LAYOUT.pines.map(([x, z, h]) => ({ x, z, r: h * 0.3, h })),
  ...LAYOUT.autumn.map(([x, z, h]) => ({ x, z, r: h * 0.4, h })),
  ...LAYOUT.shrubs.map(([x, z, h]) => ({ x, z, r: 0.5, h })),
  ...LAYOUT.rocks.map(([x, z, w]) => ({ x, z, r: w * 0.55, h: w * 0.75 })),
  ...LAYOUT.cottages.map(([x, z]) => ({ x, z, r: 2.8, h: 5 })),
  ...LAYOUT.lamps.map(([x, z, h]) => ({ x, z, r: 0.4, h })),
];
/** The mountains on the horizon stand in a ring round the village: nature.py, skyline(). */
export const RING = { from: 58, to: 85, h: 18 };
const SOLIDS: Solid[] = [...BUILDINGS, ...PIERS, ...NATURE];
/** Lowest height the camera may have at (x, z): over a solid, sloping down to nothing around it. */
export function roof(x: number, z: number) {
  const c = Math.hypot(x, z);
  let y = (RING.h + 1.5) * (1 - smoothstep(Math.max(RING.from - c, c - RING.to), 0, 5));
  for (const s of SOLIDS) {
    const d = Math.hypot(x - s.x, z - s.z) - s.r;
    if (d < 4) y = Math.max(y, (s.h + 1.5) * (1 - smoothstep(d, 1.5, 4)));
  }
  return y;
}

// ── Looking around ───────────────────────────────────────────────────────────
/** What the visitor added to the journey's own camera: turn, tilt (radians) and ln(distance factor). */
export type Look = { yaw: number; pitch: number; zoom: number };

/** How far tilt and zoom may go from this pose. */
export function limits({ pos, pivot, over }: Pose) {
  const d = pos.distanceTo(pivot), base = Math.asin(clamp((pos.y - pivot.y) / d, -1, 1));
  return { d, lo: Math.min(0, lerp(0.09, 0.3, over) - base), hi: Math.max(0, 1.45 - base), near: Math.log(lerp(0.55, 0.24, over)), far: Math.log(lerp(1.6, 1.15, over)) };
}

const spin = new THREE.Quaternion(), axis = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
/** Turns, tilts and zooms the pose about its pivot. Nothing changes when v is all zero (or whole turns). */
export function orbit(pose: Pose, v: Look) {
  const { pos, look, pivot } = pose, m = limits(pose);
  const tilt = clamp(v.pitch, m.lo, m.hi), touched = Math.min(1, (2 * Math.abs(Math.sin(v.yaw / 2)) + Math.abs(v.pitch) + Math.abs(v.zoom)) / 0.12);
  if (touched < 1e-4) return pose;
  pos.sub(pivot); look.sub(pivot);
  const az = Math.atan2(pos.x, pos.z);
  spin.setFromAxisAngle(axis.set(Math.cos(az), 0, -Math.sin(az)), -tilt);
  pos.applyQuaternion(spin); look.applyQuaternion(spin);
  spin.setFromAxisAngle(UP, v.yaw);
  pos.applyQuaternion(spin); look.applyQuaternion(spin);
  // zooming in stops at the wall of the building in the middle
  let near = Math.max(5.5, m.d * Math.exp(m.near));
  const up = pos.y / m.d, out = Math.hypot(pos.x, pos.z) / m.d;
  for (const b of BUILDINGS) if (Math.hypot(b.x - pivot.x, b.z - pivot.z) < 1) near = Math.max(near, Math.min((b.r + 1.5) / Math.max(out, 1e-3), (b.h + 1.5 - pivot.y) / Math.max(up, 1e-3)));
  const f = clamp(m.d * Math.exp(v.zoom), Math.min(near, m.d), m.d * Math.exp(m.far)) / m.d;
  pos.multiplyScalar(f).add(pivot); look.multiplyScalar(f).add(pivot);
  pos.y = Math.max(pos.y, MIN_Y, roof(pos.x, pos.z) * touched);
  return pose;
}

// ── Fitting the window ───────────────────────────────────────────────────────
/** Width of the section card in CSS pixels: --card in globals.css has the same value. */
export const panelWidth = (w: number) => clamp(w * 0.385, 420, 760);

/** Shape of what the card leaves free in the design's window: the district shots are framed for it. */
const FREE_ASPECT = 1.06;
/** Field of view (degrees) and sideways shift (px) that keep the subject in the free part of the window. */
export function lens({ fov, over, panel }: Pose, w: number, h: number) {
  const taken = panel * (panelWidth(w) + w * 0.02);
  const need = over * DESIGN_ASPECT + panel * FREE_ASPECT + (1 - over - panel) * 1.6;
  const small = over * clamp((1500 - w) / 476, 0, 1); // the header cannot shrink with the window: make room for it
  const k = clamp(need / ((w - taken) / h), 1, 2) * (1 + 0.05 * small);
  return { fov: radToDeg(2 * Math.atan(Math.tan(degToRad(fov / 2)) * k)), shift: taken / 2 - w * 0.03 * small };
}
