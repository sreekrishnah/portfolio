"use client";
// The baked village: static groups, instanced pines, and the pieces that turn, swing and wave.
import { useLayoutEffect, useMemo, useRef, type RefObject } from "react";
import { useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import * as THREE from "three";
import type { ZoneId } from "../data/portfolioData";
import type { Nav } from "./controls";
import { clock, wave } from "./effects";
import { FACE, boardFace } from "./boards";
import { BAKED, BOARDS, LAYOUT, PADS, ZONES } from "./layout";
import type { Models } from "./models";

const PINE_HEIGHT = 5; // metres, as modelled
const rad = THREE.MathUtils.degToRad;
/** Resting angles of the robot arm (shoulder, elbow), from tools/village/models/projects.py. */
const ARM = [rad(-36), rad(75)];

function Pines({ model }: { model: THREE.Object3D }) {
  const meshes = useMemo(() => {
    const out: THREE.InstancedMesh[] = [], at = new THREE.Object3D(), m = new THREE.Matrix4();
    model.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      const inst = new THREE.InstancedMesh(o.geometry, o.material, LAYOUT.pines.length);
      LAYOUT.pines.forEach(([x, z, h], i) => {
        at.position.set(x, 0, z); at.rotation.y = i * 2.4; at.scale.setScalar(h / PINE_HEIGHT); at.updateMatrix();
        inst.setMatrixAt(i, m.multiplyMatrices(at.matrix, o.matrixWorld));
      });
      inst.frustumCulled = false; // they stand all over the village
      out.push(inst);
    });
    return out;
  }, [model]);
  return <>{meshes.map((m) => <primitive key={m.uuid} object={m} />)}</>;
}

/** Puts the moving pieces in place and returns what each does over time. */
function assemble(parts: Models["parts"]) {
  const root = new THREE.Group(), moves: Array<(t: number) => void> = [];
  const pivots: Record<string, THREE.Group> = {};
  Object.entries(parts).forEach(([name, source], i) => {
    if (name === "sign") return; // see Boards
    const { at, ry = 0 } = BAKED.parts[name], o = new THREE.Group(), model = source.clone();
    o.add(model); o.position.set(...at); o.rotation.y = ry; root.add(o); pivots[name] = o;
    if (/gear/.test(name)) moves.push((t) => { o.rotation.z = t * 0.45; });
    else if (/dish/.test(name)) moves.push((t) => { o.rotation.y = ry + Math.sin(t * 0.33 + i * 2) * 0.6; });
    else if (/trophy/.test(name)) moves.push((t) => { o.rotation.y = ry + Math.sin(t * 0.6) * 0.35; });
    else if (/star/.test(name)) moves.push((t) => { o.rotation.y = ry + Math.sin(t * 0.8) * 0.45; o.rotation.z = Math.sin(t * 1.3) * 0.09; });
    else if (/banner|flag/.test(name)) {
      const hang = /banner/.test(name), box = new THREE.Box3().setFromObject(source);
      model.traverse((m) => { if (m instanceof THREE.Mesh) wave(m.material, hang, hang ? -box.min.y : Math.max(-box.min.x, box.max.x)); });
    }
  });
  // the robot arm: the forearm hangs on the elbow of the upper arm
  const upper = pivots.crane_arm, fore = pivots.crane_fore;
  if (upper && fore) {
    const ry = upper.rotation.y;
    upper.rotation.z = ARM[0];
    root.updateMatrixWorld(true);
    upper.attach(fore);
    fore.rotation.set(0, 0, ARM[1]);
    moves.push((t) => {
      const lift = 0.5 - 0.5 * Math.cos(t * 0.5); // 0 = gripper resting on the roof; it only turns while lifted
      upper.rotation.set(0, ry + lift * Math.sin(t * 0.37) * 0.22, ARM[0] - lift * 0.08);
      fore.rotation.z = ARM[1] - lift * 0.3;
    });
  }
  return { root, moves };
}

const eye = new THREE.Vector3();
/** Soft patch under a board. The bake leaves its shadow out, because the board turns. */
const underBoard = () => {
  const el = document.createElement("canvas");
  el.width = el.height = 64;
  const c = el.getContext("2d")!, g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, "#141a33a0"); g.addColorStop(1, "#141a3300");
  c.fillStyle = g; c.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(el);
};
/** The timber boards that name the districts: life size, always turned to the visitor. */
function Boards({ frame, nav, onPick, onHover, hovered }: { frame: THREE.Object3D } & Omit<Props, "models">) {
  const all = useRef<THREE.Group>(null);
  const boards = useMemo(() => BOARDS.map((b) => ({ ...b, model: frame.clone(), face: boardFace(b.id) })), [frame]);
  const shade = useMemo(underBoard, []);
  useFrame(({ camera }) => {
    camera.getWorldPosition(eye);
    boards.forEach(({ id, at: [x, , z] }, i) => {
      const o = all.current!.children[i];
      o.rotation.y = Math.atan2(eye.x - x, eye.z - z);
      o.scale.setScalar(hovered === id ? 1.06 : 1);
    });
  });
  return (
    <group ref={all}>
      {boards.map(({ id, model, face, at }) => (
        <group key={id} position={at}>
          <primitive object={model} />
          <mesh position={[0, FACE.y, 0.075]}><planeGeometry args={[FACE.w, FACE.h]} /><meshBasicMaterial map={face} transparent /></mesh>
          {[-1.86, 0, 1.86].map((x) => <mesh key={x} rotation-x={-Math.PI / 2} position={[x, 0.03, 0]}><planeGeometry args={x ? [1.5, 1.5] : [5.4, 1.4]} /><meshBasicMaterial map={shade} transparent depthWrite={false} /></mesh>)}
          <mesh position={[0, 2, 0.1]} {...picks(id, nav, onPick, onHover)}>
            <boxGeometry args={[4.2, 3.9, 0.7]} />
            <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

/** Pointer handlers of anything that opens a district; the end of a drag is not a click. */
const picks = (id: ZoneId, nav: Props["nav"], onPick: Props["onPick"], onHover: Props["onHover"]) => ({
  onClick: (e: ThreeEvent<MouseEvent>) => { e.stopPropagation(); if (nav.current.moved < 6) onPick(id); },
  onDoubleClick: (e: ThreeEvent<MouseEvent>) => e.nativeEvent.stopPropagation(), // the first click already travels; do not zoom too
  onPointerOver: (e: ThreeEvent<PointerEvent>) => { e.stopPropagation(); onHover(id); },
  onPointerOut: () => onHover(null),
});

interface Props {
  models: Models;
  nav: RefObject<Nav>;
  onPick: (z: ZoneId) => void;
  onHover: (z: ZoneId | null) => void;
  hovered: ZoneId | null;
}

export default function Village({ models, nav, onPick, onHover, hovered }: Props) {
  const gl = useThree((s) => s.gl);
  const { root, moves } = useMemo(() => assemble(models.parts), [models]);
  useLayoutEffect(() => {
    // send every picture to the graphics card behind the loading screen, so the first flight does not stutter
    for (const o of [...models.groups, ...Object.values(models.parts), models.pine]) o?.traverse((m) => { if (m instanceof THREE.Mesh && m.material.map) gl.initTexture(m.material.map); });
  }, [gl, models]);
  useFrame(() => { for (const m of moves) m(clock.value); });
  return (
    <group>
      {models.groups.map((g) => <primitive key={g.uuid} object={g} />)}
      {models.pine && <Pines model={models.pine} />}
      <primitive object={root} />
      {models.parts.sign && <Boards frame={models.parts.sign} nav={nav} onPick={onPick} onHover={onHover} hovered={hovered} />}
      {ZONES.map((id) => (
        // invisible pick volume
        <mesh key={id} position={[PADS[id].x, 2.5, PADS[id].z]} {...picks(id, nav, onPick, onHover)}>
          <cylinderGeometry args={[PADS[id].r, PADS[id].r, 5, 20]} />
          <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
        </mesh>
      ))}
      {hovered && (
        <mesh rotation-x={-Math.PI / 2} position={[PADS[hovered].x, 0.14, PADS[hovered].z]} scale={PADS[hovered].r}>
          <ringGeometry args={[1, 1.045, 72]} />
          <meshBasicMaterial color="#ffab98" />
        </mesh>
      )}
    </group>
  );
}
