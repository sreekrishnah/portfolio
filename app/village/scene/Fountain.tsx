"use client";
// The living water of the plaza fountain. Heights and radii are those of fountain() in tools/village/models/plaza.py.
import { useMemo } from "react";
import * as THREE from "three";
import type { V3 } from "./layout";

/** Radius and height of the water in the basin, the bowl and the top cup. */
const WATER = [[1.56, 0.56], [0.88, 1.53], [0.42, 2.33]] as const;
/** Water leaving a lip: from (radius, height), thrown outwards while it falls. */
const FALLS = [{ r: 0.51, y: 2.38, out: 0.2, drop: 0.86 }, { r: 1.01, y: 1.59, out: 0.24, drop: 1.04 }];

export default function Fountain({ at, still, fall }: { at: V3; still: THREE.Texture; fall: THREE.Texture }) {
  const [discs, veils, jet] = useMemo(() => {
    const discs = WATER.map(([r, y]) => new THREE.CircleGeometry(r, 36).rotateX(-Math.PI / 2).translate(0, y, 0));
    const spin = (points: Array<[number, number]>, seg: number, repeat: number) => {
      const g = new THREE.LatheGeometry(points.map(([x, y]) => new THREE.Vector2(x, y)), seg), uv = g.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * repeat, (1 - uv.getY(i)) * 0.35);
      return g;
    };
    const veils = FALLS.map(({ r, y, out, drop }) => spin(Array.from({ length: 9 }, (_, i) => { const t = i / 8; return [r + out * t, y - drop * t * t]; }), 40, 5));
    // a low crown of water over the top cup
    const jet = spin(Array.from({ length: 11 }, (_, i) => { const t = i / 10; return [0.03 + t * 0.32, 2.6 + 0.62 * (1 - (2 * t - 0.75) ** 2 / 1.5625) - 0.4]; }), 20, 3);
    return [discs, veils, jet];
  }, []);
  return (
    <group position={at}>
      {discs.map((g, i) => <mesh key={i} geometry={g}><meshBasicMaterial map={still} color="#c8eeff" /></mesh>)}
      {[...veils, jet].map((g, i) => <mesh key={i} geometry={g} renderOrder={1}><meshBasicMaterial map={fall} color="#e2f6ff" transparent opacity={i < 2 ? 0.42 : 0.6} side={THREE.DoubleSide} depthWrite={false} /></mesh>)}
    </group>
  );
}
