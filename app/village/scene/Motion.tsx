"use client";
// Live effects on top of the baked models: water, waterfall, snow, fire, cloth and lamp halos.
import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { clock, dots, viewHeight, wave } from "./effects";
import Fountain from "./Fountain";
import { BAKED, LAYOUT, rng, type V2, type V3 } from "./layout";

const WATER_Y = 0.04; // surface of rivers and pool, a little above the river beds of ground.py
const FALL = { w: 3.95, h: 6.6 }; // gap and lip of waterfall() in nature.py
/** Quiet water near the banks where a few lily pads float. */
const LILIES: V2[] = [[-34.9, 2.5], [-30, 19.6], [-20.4, 28.4], [33.4, 3.4], [32.6, 22], [38.4, -14.7]];

// ── Water ────────────────────────────────────────────────────────────────────
/** Painted water, brighter in the middle, with streaks along the flow. Tiles from top to bottom. */
function waterTexture() {
  const el = document.createElement("canvas");
  el.width = 256; el.height = 512;
  const c = el.getContext("2d")!, r = rng(4), g = c.createLinearGradient(0, 0, 256, 0);
  g.addColorStop(0, "#2377b4"); g.addColorStop(0.22, "#2b97d4"); g.addColorStop(0.5, "#35a9e2"); g.addColorStop(0.78, "#2b97d4"); g.addColorStop(1, "#2377b4");
  c.fillStyle = g; c.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 64; i++) {
    const x = r() * 256, y = r() * 512, h = 30 + r() * 110, w = 2 + r() * 8;
    c.fillStyle = ["#6fd0ff66", "#b4ecff55", "#1f7cbd66"][i % 3];
    for (const dy of [-512, 0, 512]) { c.beginPath(); c.ellipse(x, y + dy, w, h / 2, (r() - 0.5) * 0.25, 0, 7); c.fill(); }
  }
  const t = new THREE.CanvasTexture(el);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  return t;
}
/** Strip of water along a river's course. */
function ribbon(pts: V2[], width: number, y: number) {
  const c = new THREE.CatmullRomCurve3(pts.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, "centripetal");
  const n = pts.length * 8, len = c.getLength(), pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= n; i++) {
    const p = c.getPointAt(i / n), t = c.getTangentAt(i / n), w = width / 2, v = (i / n) * (len / 9);
    pos.push(p.x + t.z * w, y, p.z - t.x * w, p.x - t.z * w, y, p.z + t.x * w);
    uv.push(0, v, 1, v);
    if (i < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

function Water() {
  const m = useMemo(() => {
    const flow = waterTexture(), fall = flow.clone(), still = flow.clone();
    fall.repeat.set(1, 0.6);
    const pool = new THREE.ShapeGeometry(new THREE.Shape(new THREE.CatmullRomCurve3(LAYOUT.pool.map(([x, z]) => new THREE.Vector3(x, -z, 0)), true).getPoints(48).map((p) => new THREE.Vector2(p.x, p.y))));
    pool.rotateX(-Math.PI / 2).translate(0, WATER_Y + 0.02, 0);
    const uv = pool.attributes.uv; // shape uvs are metres
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i) / 14, uv.getX(i) / 10);
    // the sheet runs level over the cliff, bends at the lip, then drops into the pool
    const sheet = new THREE.PlaneGeometry(FALL.w, 1, 6, 24), p = sheet.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const t = p.getY(i) + 0.5, x = p.getX(i), s = Math.min(1, t / 0.65);
      p.setXYZ(i, x, FALL.h * (1 - (1 - s) ** 1.8), -0.7 * s ** 3 - Math.max(0, t - 0.65) * 10.8 + Math.sin(x * 4) * 0.05);
    }
    return { flow, fall, still, pool, sheet, rivers: LAYOUT.rivers.map((r, i) => ribbon(r.pts, r.w, WATER_Y + i * 0.01)) };
  }, []);
  useFrame((_, dt) => { const d = Math.min(dt, 0.1); m.flow.offset.y -= d * 0.1; m.still.offset.y -= d * 0.02; m.fall.offset.y += d * 0.6; });
  const [fx, fz] = LAYOUT.waterfall, fountain = BAKED.anchors.fountain;
  return (
    <group>
      {m.rivers.map((g, i) => <mesh key={i} geometry={g}><meshBasicMaterial map={m.flow} side={THREE.DoubleSide} /></mesh>)}
      <mesh geometry={m.pool}><meshBasicMaterial map={m.still} side={THREE.DoubleSide} /></mesh>
      <mesh geometry={m.sheet} position={[fx, WATER_Y, fz]}><meshBasicMaterial map={m.fall} color="#d9f3ff" side={THREE.DoubleSide} /></mesh>
      <Drift count={90} area={[FALL.w + 0.6, 1.3, 1.3]} at={[fx, WATER_Y, fz + 0.5]} speed={0.9} size={0.75} color="#e9f8ff" opacity={0.7} sway={0.15} />
      {fountain && (
        <>
          <Fountain at={fountain} still={m.still} fall={m.fall} />
          <Drift count={70} area={[2.4, 0.5, 2.4]} at={[fountain[0], fountain[1] + 0.55, fountain[2]]} speed={0.45} size={0.16} color="#eefaff" opacity={0.6} sway={0.05} />
          <Halos at={[[fountain[0], fountain[1] + 1.3, fountain[2]]]} size={5} color="#6fb8f0" opacity={0.32} />
        </>
      )}
    </group>
  );
}

/** Small notched pads lying flat in loose groups, with a pale flower or two: one draw call each. */
function Lilies() {
  const [pads, flowers] = useMemo(() => {
    const r = rng(11), at = new THREE.Object3D(), green = ["#2f6e58", "#3a7d5c", "#28614f"].map((c) => new THREE.Color(c));
    const pad = new THREE.CircleGeometry(1, 18, 0.3, Math.PI * 2 - 0.6).rotateX(-Math.PI / 2);
    // pointed petals round a centre, slightly raised at the tips
    const petal = (n: number, size: number, y: number, turn: number) => Array.from({ length: n }, (_, i) => {
      const a = turn + (i / n) * Math.PI * 2, tip = (d: number, l: number, h: number) => [Math.cos(a + d) * l * size, h, Math.sin(a + d) * l * size];
      return [...tip(0, 0.1, y), ...tip(0.32, 0.6, y + 0.04), ...tip(-0.32, 0.6, y + 0.04), ...tip(0.32, 0.6, y + 0.04), ...tip(0, 1, y + 0.09), ...tip(-0.32, 0.6, y + 0.04)];
    }).flat();
    const bloom = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute([...petal(7, 0.24, 0.02, 0), ...petal(5, 0.14, 0.07, 0.4)], 3));
    const pads = new THREE.InstancedMesh(pad, new THREE.MeshBasicMaterial(), LILIES.length * 4), flowers = new THREE.InstancedMesh(bloom, new THREE.MeshBasicMaterial({ color: "#f6dbe2", side: THREE.DoubleSide }), LILIES.length);
    LILIES.forEach(([x, z], g) => {
      for (let i = 0; i < 4; i++) {
        const a = i * 1.7 + g, d = i ? 0.42 + r() * 0.3 : 0;
        at.position.set(x + Math.cos(a) * d, i * 0.004, z + Math.sin(a) * d); at.rotation.y = r() * 6.3; at.scale.setScalar(0.2 + r() * 0.12); at.updateMatrix();
        pads.setMatrixAt(g * 4 + i, at.matrix); pads.setColorAt(g * 4 + i, green[(g + i) % 3]);
      }
      at.position.set(x + 0.1, 0.02, z); at.scale.setScalar(g % 2 ? 0.8 : 1); at.updateMatrix();
      flowers.setMatrixAt(g, at.matrix);
    });
    pads.frustumCulled = flowers.frustumCulled = false; // they float all over the village
    return [pads, flowers];
  }, []);
  const ref = useRef<THREE.Group>(null);
  useFrame(() => { ref.current!.position.y = WATER_Y + 0.05 + Math.sin(clock.value) * 0.012; });
  return <group ref={ref}><primitive object={pads} /><primitive object={flowers} /></group>;
}

// ── Particles ────────────────────────────────────────────────────────────────
interface DriftProps { count: number; area: V3; at: V3; speed: number; size: number; color: string; opacity?: number; sway?: number; glow?: boolean }
/** Looping particles in a box: positive speed rises, negative falls. */
function Drift({ count, area, at, speed, size, color, opacity = 0.8, sway = 0.25, glow = false }: DriftProps) {
  const [geo, mat] = useMemo(() => {
    const r = rng(count), g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
    g.setAttribute("seed", new THREE.BufferAttribute(Float32Array.from({ length: count * 3 }, r), 3));
    return [g, dots({ color, size, area, speed, sway, opacity, glow })];
  // eslint-disable-next-line react-hooks/exhaustive-deps -- fixed settings
  }, []);
  return <points geometry={geo} material={mat} position={at} frustumCulled={false} />;
}
/** Soft light round every given point: one draw call instead of a bloom pass. */
function Halos({ at, size, color, opacity }: { at: V3[]; size: number; color: string; opacity: number }) {
  const [geo, mat] = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(at.flat(), 3));
    return [g, dots({ color, size, opacity })];
  // eslint-disable-next-line react-hooks/exhaustive-deps -- fixed settings
  }, []);
  return at.length ? <points geometry={geo} material={mat} frustumCulled={false} renderOrder={3} /> : null;
}

const FLAMES = [[0.38, 1.3, "#ff7420"], [0.26, 0.95, "#ffb032"], [0.14, 0.6, "#fff0a8"]] as const;
function Fire({ at }: { at: V3 }) {
  const flames = useRef<THREE.Group>(null);
  const cones = useMemo(() => FLAMES.map(([r, h]) => new THREE.ConeGeometry(r, h, 7).translate(0, h / 2, 0)), []);
  useFrame(() => {
    const t = clock.value;
    flames.current!.children.forEach((f, i) => { f.scale.set(1 + Math.sin(t * 9 + i * 2) * 0.12, 1 + Math.sin(t * 12 + i * 1.7) * 0.22, 1); f.rotation.y = t * (0.7 + i * 0.2); });
  });
  return (
    <group position={at}>
      <group ref={flames}>{FLAMES.map(([, , c], i) => <mesh key={c} geometry={cones[i]} renderOrder={i}><meshBasicMaterial color={c} depthWrite={false} transparent opacity={0.92} /></mesh>)}</group>
      <Drift count={24} area={[0.7, 2.8, 0.7]} at={[0, 0.4, 0]} speed={1.1} size={0.16} color="#ffb347" sway={0.14} glow />
      <Halos at={[[0, 0.7, 0]]} size={5.5} color="#ff7a2a" opacity={0.55} />
    </group>
  );
}

/** Cream "</>" on red, drawn with strokes so that it does not wait for a font. */
function codeMark() {
  const el = document.createElement("canvas");
  el.width = 256; el.height = 166;
  const c = el.getContext("2d")!;
  c.fillStyle = FLAG_RED; c.fillRect(0, 0, 256, 166);
  c.strokeStyle = "#fff0dc"; c.lineWidth = 13; c.lineCap = c.lineJoin = "round";
  for (const line of [[[82, 52], [48, 83], [82, 114]], [[122, 44], [98, 122]], [[138, 52], [172, 83], [138, 114]]]) { c.beginPath(); line.forEach(([x, y]) => c.lineTo(x, y)); c.stroke(); }
  const t = new THREE.CanvasTexture(el);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
const FLAG_RED = "#ea5748";
/** Coral-red swallow-tail flag flying from its upper inner corner. mark: the Introduction's, turned towards that stop's camera. */
function Flag({ at, mark }: { at: V3; mark: boolean }) {
  const [geo, mat] = useMemo(() => {
    const w = 1.7, h = 1.1, g = new THREE.PlaneGeometry(w, h, 12, 4).translate(w / 2, -h / 2, 0), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) if (p.getX(i) > w - 0.01) p.setX(i, w - (1 - Math.abs(p.getY(i) + h / 2) / (h / 2)) * 0.4);
    return [g, wave(new THREE.MeshBasicMaterial({ ...(mark ? { map: codeMark() } : { color: FLAG_RED }), side: THREE.DoubleSide }), false, w)];
  }, [mark]);
  return <mesh geometry={geo} material={mat} position={at} rotation-y={mark ? 0.6 : 0} />;
}

const named = (re: RegExp) => Object.entries(BAKED.anchors).filter(([k]) => re.test(k)).map(([, p]) => p);

export default function Motion() {
  // one clock for every shader and moving part
  useFrame((s, dt) => { clock.value += Math.min(dt, 0.1); viewHeight.value = s.gl.domElement.height; });
  const at = useMemo(() => ({ fire: named(/fire/), flags: Object.entries(BAKED.anchors).filter(([k]) => k.startsWith("flag")), glows: named(/glow|lantern|star|light/) }), []);
  return (
    <group>
      <Water />
      <Lilies />
      {at.fire.map((p, i) => <Fire key={i} at={p} />)}
      {at.flags.map(([name, p]) => <Flag key={name} at={p} mark={name === "flag_intro"} />)}
      <Halos at={BAKED.lamps} size={2.6} color="#ffa94d" opacity={0.6} />
      <Halos at={at.glows} size={3.2} color="#ffb45a" opacity={0.45} />
      <Drift count={460} area={[90, 30, 80]} at={[0, 0, -2]} speed={-1.3} size={0.22} color="#ffffff" opacity={0.7} sway={0.7} />
    </group>
  );
}
