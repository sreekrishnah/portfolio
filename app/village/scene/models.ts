// Loads the baked models of public/village (made by tools/village/build.py) and turns them into unlit meshes.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { BAKED } from "./layout";

export type Models = { groups: THREE.Object3D[]; parts: Record<string, THREE.Object3D>; pine: THREE.Object3D | null };

/** The light is in the baked picture, so every surface just shows its map. */
function unlit(root: THREE.Object3D) {
  const done = new Map<THREE.Material, THREE.Material>();
  root.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    const src = o.material as THREE.MeshStandardMaterial | THREE.MeshBasicMaterial;
    let m = done.get(src);
    if (!m) {
      const map = ("emissiveMap" in src && src.emissiveMap) || src.map;
      if (map) map.anisotropy = 8;
      m = new THREE.MeshBasicMaterial({ map, color: map ? "#ffffff" : src.color, vertexColors: src.vertexColors, side: src.side, transparent: src.transparent, opacity: src.opacity, alphaTest: src.alphaTest });
      done.set(src, m);
      src.dispose();
    }
    o.material = m;
  });
  root.updateMatrixWorld(true);
  return root;
}

let pending: Promise<Models> | undefined;
let report: (done: number) => void = () => {};

/** Loads everything once. onProgress gets 0..1, measured in bytes received per file. */
export function loadModels(onProgress: (done: number) => void) {
  report = onProgress;
  return (pending ??= load().catch((e) => { pending = undefined; throw e; }));
}

async function load(): Promise<Models> {
  const loader = new GLTFLoader();
  const names = [...BAKED.groups, ...Object.keys(BAKED.parts).map((p) => `parts/${p}`), "pine"];
  const got = names.map(() => 0);
  const set = (i: number, v: number) => { got[i] = Math.max(got[i], v); report(got.reduce((a, b) => a + b, 0) / names.length); };
  const roots = await Promise.all(names.map(async (name, i) => {
    try {
      const g = await loader.loadAsync(`/village/${name}.glb`, (e) => { if (e.lengthComputable) set(i, (e.loaded / e.total) * 0.95); });
      return unlit(g.scene);
    } catch (e) {
      console.warn(`village: ${name}.glb is missing`, e); // one lost piece must not take the whole village down
      return null;
    } finally {
      set(i, 1);
    }
  }));
  if (BAKED.groups.length && roots.every((r) => !r)) throw new Error("No village model could be loaded");
  const n = BAKED.groups.length, parts: Models["parts"] = {};
  Object.keys(BAKED.parts).forEach((p, i) => { const r = roots[n + i]; if (r) parts[p] = r; });
  return { groups: roots.slice(0, n).filter((r) => r !== null), parts, pine: roots[names.length - 1] };
}
