"use client";
// Night sky for the low shots. The overview looks down and never sees it.
import { useMemo } from "react";
import * as THREE from "three";
import { clock, viewHeight } from "./effects";
import { NAVY, rng } from "./layout";

/** Projects a direction to the far plane: infinitely far away, so everything solid covers it. */
const FAR_AWAY = "vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position * 100.0, 1.0); gl_Position = vec4(p.xy, p.w * 0.99999, p.w);";
const STARS = 520;

export default function Sky() {
  const [ball, dusk, stars, light] = useMemo(() => {
    // below the horizon plain navy, a soft glow just above it that turns the mountains into silhouettes, deeper navy overhead
    const dusk = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      uniforms: { uNavy: { value: new THREE.Color(NAVY) }, uGlow: { value: new THREE.Color("#3e5884") }, uDeep: { value: new THREE.Color("#0f1f3c") } },
      vertexShader: `varying vec3 vDir; void main() { vDir = position; ${FAR_AWAY} }`,
      fragmentShader: `
        uniform vec3 uNavy, uGlow, uDeep; varying vec3 vDir;
        void main() {
          float y = normalize(vDir).y, grain = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
          vec3 c = mix(uNavy, uGlow, smoothstep(-0.14, 0.02, y) * (1.0 - smoothstep(0.04, 0.5, y)));
          gl_FragColor = vec4(mix(c, uDeep, smoothstep(0.1, 0.6, y)), 1.0);
          #include <colorspace_fragment>
          gl_FragColor.rgb += grain / 255.0; // hides the steps of so dark a gradient
        }`,
    });
    const r = rng(7), at: number[] = [], seed: number[] = [];
    for (let i = 0; i < STARS; i++) {
      const y = 0.06 + 0.9 * r() ** 1.6, a = r() * Math.PI * 2, flat = Math.sqrt(1 - y * y); // more of them low, where the shots look
      at.push(Math.cos(a) * flat, y, Math.sin(a) * flat);
      seed.push(r(), r());
    }
    const stars = new THREE.BufferGeometry();
    stars.setAttribute("position", new THREE.Float32BufferAttribute(at, 3));
    stars.setAttribute("seed", new THREE.Float32BufferAttribute(seed, 2));
    const light = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { uTime: clock, uHeight: viewHeight },
      vertexShader: `
        uniform float uTime, uHeight; attribute vec2 seed; varying float vA;
        void main() {
          ${FAR_AWAY}
          float big = seed.x * seed.x * seed.x;
          gl_PointSize = max(1.5, (1.6 + 3.4 * big) * uHeight / 940.0);
          vA = (0.35 + 0.6 * big) * (0.8 + 0.2 * sin(uTime * (0.6 + seed.y * 1.4) + seed.y * 60.0));
        }`,
      fragmentShader: `
        varying float vA;
        void main() {
          gl_FragColor = vec4(0.86, 0.91, 1.0, vA * smoothstep(1.0, 0.3, length(gl_PointCoord - 0.5) * 2.0));
          #include <colorspace_fragment>
        }`,
    });
    return [new THREE.SphereGeometry(1, 24, 16), dusk, stars, light];
  }, []);
  return (
    <>
      {/* drawn after the solid village, so only the open sky costs anything */}
      <mesh geometry={ball} material={dusk} frustumCulled={false} renderOrder={1} />
      <points geometry={stars} material={light} frustumCulled={false} renderOrder={-1} />
    </>
  );
}
