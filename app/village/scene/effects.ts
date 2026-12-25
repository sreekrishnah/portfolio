// Small shaders shared by everything that moves: the vertex work runs on the graphics card, not in useFrame.
import * as THREE from "three";

/** Written once per frame by Motion. */
export const clock = { value: 0 };
export const viewHeight = { value: 1 };

/** Makes an unlit cloth wave. hang: pinned along its top; otherwise pinned at x = 0. size = its free length. */
export function wave(m: THREE.MeshBasicMaterial, hang: boolean, size: number) {
  m.onBeforeCompile = (s) => {
    s.uniforms.uTime = clock;
    s.vertexShader = `uniform float uTime; varying float vWave;\n${s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
      float k = clamp(${hang ? "-position.y" : "abs(position.x)"} / ${size.toFixed(3)}, 0.0, 1.0);
      float a = uTime * ${hang ? "1.6" : "3.6"} - k * ${hang ? "3.0" : "5.0"} + modelMatrix[3].x;
      transformed.z += sin(a) * k * ${(size * (hang ? 0.04 : 0.11)).toFixed(3)};
      ${hang ? "" : `transformed.y += sin(a + 1.0) * k * ${(size * 0.035).toFixed(3)};`}
      vWave = cos(a) * k;`)}`;
    s.fragmentShader = `varying float vWave;\n${s.fragmentShader.replace("#include <color_fragment>", "#include <color_fragment>\n diffuseColor.rgb *= 1.0 + vWave * 0.14;")}`;
  };
  m.customProgramCacheKey = () => `wave ${hang} ${size}`;
  return m;
}

type Dots = { color: string; size: number; area?: [number, number, number]; speed?: number; sway?: number; opacity?: number; glow?: boolean };
/** Round soft points of real-world size. With speed they drift through a box (negative = falling), otherwise they glow in place. */
export function dots({ color, size, area = [0, 1, 0], speed = 0, sway = 0, opacity = 1, glow = true }: Dots) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: glow ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: { uTime: clock, uHeight: viewHeight, uColor: { value: new THREE.Color(color) }, uSize: { value: size }, uArea: { value: area }, uSpeed: { value: speed }, uSway: { value: sway }, uOpacity: { value: opacity } },
    vertexShader: `
      uniform float uTime, uHeight, uSize, uSpeed, uSway; uniform vec3 uArea; attribute vec3 seed; varying float vA;
      void main() {
        vec3 p = position;
        if (uSpeed != 0.0) {
          float life = fract(seed.y + uTime * uSpeed * (0.6 + seed.x * 0.8) / uArea.y);
          p += vec3((seed.x - 0.5) * uArea.x + sin(uTime * (0.6 + seed.z) + seed.y * 40.0) * uSway, life * uArea.y, (seed.z - 0.5) * uArea.z + cos(uTime * (0.5 + seed.x) + seed.y * 40.0) * uSway);
          vA = smoothstep(0.0, 0.12, life) * (1.0 - smoothstep(0.75, 1.0, life));
        } else vA = 0.92 + 0.08 * sin(uTime * 2.5 + position.x * 5.0);
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        ${glow ? "mv.xyz *= 1.0 - min(0.5, 0.6 / length(mv.xyz)); // in front of the lamp it belongs to" : ""}
        gl_Position = projectionMatrix * mv;
        gl_PointSize = uSize * projectionMatrix[1][1] * uHeight * 0.5 / gl_Position.w;
      }`,
    fragmentShader: `
      uniform vec3 uColor; uniform float uOpacity; varying float vA;
      void main() {
        float d = 1.0 - min(1.0, length(gl_PointCoord - 0.5) * 2.0);
        gl_FragColor = vec4(uColor, ${glow ? "d * d" : "smoothstep(0.0, 0.6, d)"} * vA * uOpacity);
        #include <colorspace_fragment>
      }`,
  });
}
