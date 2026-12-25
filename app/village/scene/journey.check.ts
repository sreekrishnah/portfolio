// Proves the camera path, the framing and the places of the boards. Run: npx tsx app/village/scene/journey.check.ts
import assert from "node:assert/strict";
import * as THREE from "three";
import { BUILDINGS, LAST, NATURE, PIERS, RING, STOPS, lens, limits, newPose, orbit, panelWidth, sample, stopIndex } from "./journey";
import { BOARDS, GATE, PADS, ZONES } from "./layout";

/** Among the mountains on the horizon. */
const inRing = (p: THREE.Vector3) => { const c = Math.hypot(p.x, p.z); return c > RING.from && c < RING.to && p.y < RING.h + 1; };
const deg = (r: number) => ((r * 180) / Math.PI).toFixed(0);
/** Distance from a point to a standing cylinder; negative = inside. */
const gap = (p: THREE.Vector3, s: { x: number; z: number; r: number; h: number }) => {
  const side = Math.hypot(p.x - s.x, p.z - s.z) - s.r, top = p.y - s.h;
  return side > 0 && top > 0 ? Math.hypot(side, top) : Math.max(side, top);
};

// 1. the journey itself
const pose = newPose(), last = new THREE.Vector3();
let nearest = 99, gate = 0;
for (let i = 0; i <= LAST * 1000; i++) {
  const p = i / 1000;
  sample(p, pose);
  assert(pose.pos.y >= 1.8, `below 1.8 m at ${p}`);
  if (i) assert(last.distanceTo(pose.pos) < 1, `jump at ${p}`);
  last.copy(pose.pos);
  for (const s of [...BUILDINGS, ...PIERS]) { const g = gap(pose.pos, s); nearest = Math.min(nearest, g); assert(g >= 1.5, `${g.toFixed(2)} m from the solid at ${s.x},${s.z} at stop ${p} (${pose.pos.toArray().map((v) => v.toFixed(1))})`); }
  for (const s of NATURE) assert(gap(pose.pos, s) >= 0.5, `through nature at ${s.x},${s.z} at stop ${p} (${pose.pos.toArray().map((v) => v.toFixed(1))})`);
  assert(!inRing(pose.pos), `in the mountains at ${p}`);
  if (p < stopIndex("plaza") && Math.abs(pose.pos.z - GATE[1]) < 2.5) {
    gate++;
    assert(Math.abs(pose.pos.x - GATE[0]) <= 1.8 && pose.pos.y >= 2 && pose.pos.y <= 3.5, `misses the gate opening: ${pose.pos.toArray()}`);
  }
}
assert(gate > 10, "never passes the gate");
console.log(`path ok: ${STOPS.length} stops, nearest wall ${nearest.toFixed(2)} m, ${gate} samples inside the gate`);

// the district shots are low: the ground of the pad is seen from 15 to 24 degrees above
for (const b of BUILDINGS) {
  sample(stopIndex(b.id), pose);
  const up = (Math.atan2(pose.pos.y, Math.hypot(pose.pos.x - b.x, pose.pos.z - b.z)) * 180) / Math.PI;
  assert(up >= 15 && up <= 24.5, `${b.id} is seen from ${up.toFixed(1)} degrees`);
}

// 2. looking around from every stop, and half-way between them
let views = 0;
for (let p = 0; p <= LAST; p += 0.5) for (let yaw = 0; yaw < 360; yaw += 10) for (let pitch = -1.5; pitch <= 1.5; pitch += 0.15) for (const zoom of [-2, -1, -0.5, 0, 0.3, 1]) {
  sample(p, pose);
  orbit(pose, { yaw: (yaw * Math.PI) / 180, pitch, zoom });
  views++;
  const where = `stop ${p}, yaw ${yaw}, pitch ${deg(pitch)}, zoom ${zoom}: ${pose.pos.toArray().map((v) => v.toFixed(1))}`;
  assert(pose.pos.y >= 1.8 && pose.pos.toArray().every(Number.isFinite), `under ground at ${where}`);
  for (const s of [...BUILDINGS, ...PIERS, ...NATURE]) assert(gap(pose.pos, s) > 0.2, `inside ${s.x},${s.z} at ${where}`);
  assert(!inRing(pose.pos), `in the mountains at ${where}`);
}
// a whole number of turns is the journey's own view again, so scrolling can always unwind to it
sample(3.2, pose); const own = pose.pos.clone(); orbit(pose, { yaw: Math.PI * 4, pitch: 0, zoom: 0 });
assert(own.distanceTo(pose.pos) < 1e-6);
sample(0, pose); const m = limits(pose); assert(m.lo < 0 && m.hi > 0);
console.log(`orbit ok: ${views} views outside every solid`);

// 3. every window: districts in frame, boards readable, apart and clear of the header
const cam = new THREE.PerspectiveCamera();
const aim = (w: number, h: number) => {
  const l = lens(pose, w, h);
  cam.fov = l.fov; cam.aspect = w / h; cam.position.copy(pose.pos); cam.lookAt(pose.look); cam.setViewOffset(w, h, l.shift, 0, w, h); cam.updateMatrixWorld();
};
const px = (v: THREE.Vector3, w: number, h: number) => { v.project(cam); return [((v.x + 1) / 2) * w, ((1 - v.y) / 2) * h]; };
/** Screen rectangle of a board that faces the camera. */
const board = ([x, y, z]: number[], w: number, h: number) => {
  const at = new THREE.Vector3(x, y, z), side = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(2.1);
  const [l, b] = px(at.clone().sub(side), w, h), [r] = px(at.clone().add(side), w, h), [, t] = px(at.clone().setY(y + 3.95), w, h);
  return [l, t, r, b];
};
for (const [W, H] of [[1024, 640], [1280, 720], [1366, 768], [1440, 900], [1672, 941], [1847, 852], [1920, 1080], [2560, 1440], [3440, 1440], [1024, 768], [1100, 560], [1920, 900], [1280, 1024]]) {
  sample(0, pose); aim(W, H);
  const u = Math.min(W * 0.01, H * 0.0178);
  const header = [0, 0, Math.max(52, 5.26 * u) + Math.max(235, 17.5 * u), 2.1 * u + Math.max(190, 15 * u)], guide = [W - Math.min(420, Math.max(310, W * 0.205)) - W * 0.013, H - 140 - Math.max(14, H * 0.036), W, H]; // the CSS sizes of globals.css
  const rects = BOARDS.map((b) => { const r = board(b.at, W, H); return { id: b.id, r }; });
  for (const [i, { id, r }] of rects.entries()) {
    assert(r[0] > 0 && r[2] < W && r[1] > 0 && r[3] < H, `${W}x${H}: the board of ${id} leaves the window (${r.map(Math.round)})`);
    for (const [name, o] of [["header", header], ["guide", guide], ...rects.slice(0, i).map((q) => [q.id, q.r])] as Array<[string, number[]]>)
      assert(r[2] < o[0] || o[2] < r[0] || r[3] < o[1] || o[3] < r[1], `${W}x${H}: the board of ${id} covers ${name}`);
  }
  const smallest = Math.min(...rects.map(({ r }) => r[2] - r[0]));
  for (const id of ZONES) { const [x, y] = px(new THREE.Vector3(PADS[id].x, 0, PADS[id].z), W, H); assert(x > 0 && x < W && y > 0 && y < H, `${W}x${H}: ${id} out of frame`); }
  // close-ups: the whole pad with its kerb, and the building on it, in the part the card leaves free
  for (const b of BUILDINGS) {
    sample(stopIndex(b.id), pose); aim(W, H);
    const free = W - panelWidth(W) - W * 0.011, edge = PADS[b.id].r + 0.5, right = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(b.r);
    const rim = Array.from({ length: 48 }, (_, i) => new THREE.Vector3(b.x + Math.cos(i * 0.131) * edge, 0, b.z + Math.sin(i * 0.131) * edge));
    const xs: number[] = [];
    for (const point of [...rim, new THREE.Vector3(b.x, 0, b.z).add(right), new THREE.Vector3(b.x, 0, b.z).sub(right), new THREE.Vector3(b.x, b.h, b.z)]) {
      const [x, y] = px(point, W, H);
      xs.push(x);
      assert(x > 0 && x < free && y > 0 && y < H, `${W}x${H}: ${b.id} is cut off (${x.toFixed(0)}, ${y.toFixed(0)})`);
    }
    // the district's own board shows beside the building, not behind it or behind the card
    const own = BOARDS.find((q) => q.id === b.id)!, r = board(own.at, W, H), eye = pose.pos;
    assert(r[0] > 0 && r[2] < free && r[1] > 0, `${W}x${H}: the board is cut off at ${b.id} (${r.map(Math.round)}, free ${Math.round(free)})`);
    const dx = own.at[0] - eye.x, dz = own.at[2] - eye.z, d = Math.hypot(dx, dz), along = ((b.x - eye.x) * dx + (b.z - eye.z) * dz) / d, aside = Math.abs((b.x - eye.x) * dz - (b.z - eye.z) * dx) / d;
    assert(along > d || aside > b.r * 0.75, `the board of ${b.id} stands behind its building`);
    // and no other board stands in front of it
    for (const q of BOARDS) {
      const [x, , z] = q.at, near = ((b.x - eye.x) * (x - eye.x) + (b.z - eye.z) * (z - eye.z)) / Math.hypot(b.x - eye.x, b.z - eye.z);
      if (q.id === b.id || near < 1 || near > Math.hypot(b.x - eye.x, b.z - eye.z)) continue;
      const o = board(q.at, W, H);
      assert(o[2] < Math.min(...xs) || o[0] > Math.max(...xs), `${W}x${H}: the board of ${q.id} stands in front of ${b.id} (${o.map(Math.round)})`);
    }
  }
  console.log(`${W}x${H} ok: boards at least ${smallest.toFixed(0)} px wide in the overview`);
}
