import { type Material, MeshStandardMaterial, type Object3D, Mesh } from 'three'

/** 눈을 얹는 재질: 가까운 암반 언덕과 먼 산 (scripts/bake/enclose.py, 두 도시의 hill·mountain) */
const SNOWY = ['mat_terrain_rock', 'mat_hill', 'ref_mountain_tex']
/** 눈이 시작하는 높이와 다 덮이는 높이(m) */
const LINE: [number, number] = [1.5, 7]

/**
 * 산을 설산으로. 위를 보는 면은 눈으로 덮고, 가파른 면은 바위가 드러난다.
 * 텍스처를 다시 굽지 않고 셰이더에서 높이와 기울기로 섞는다. 구운 빛(라이트맵)은 그대로 받는다.
 * shortcut: 눈의 두께가 없다(면 색만 바뀐다). 가까이서 볼 산이 생기면 눈 텍스처와 노멀을 얹는다
 */
export function applySnowIn(root: Object3D) {
  const done = new Set<Material>()
  root.traverse((obj) => {
    if (!(obj instanceof Mesh)) return
    for (const m of [obj.material].flat() as Material[]) {
      if (done.has(m) || !(m instanceof MeshStandardMaterial) || !SNOWY.includes(m.name))
        continue
      done.add(m)
      m.onBeforeCompile = (shader) => {
        shader.vertexShader = shader.vertexShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vSnowPos;')
          .replace(
            '#include <worldpos_vertex>',
            '#include <worldpos_vertex>\nvSnowPos = (modelMatrix * vec4(transformed, 1.0)).xyz;',
          )
        shader.fragmentShader = shader.fragmentShader
          .replace(
            '#include <common>',
            '#include <common>\nvarying vec3 vSnowPos;\nfloat snowAmt;',
          )
          .replace(
            '#include <map_fragment>',
            `#include <map_fragment>
{
  vec3 up = inverseTransformDirection(normalize(vNormal), viewMatrix);
  // 눈 경계가 일직선이 되지 않게 높이를 흔든다
  float wobble = sin(vSnowPos.x * 0.21) * cos(vSnowPos.z * 0.17) * 2.0 + sin(vSnowPos.x * 0.9 + vSnowPos.z * 1.3) * 0.5;
  // 색 텍스처의 어두운 틈(바위 골)에는 눈이 덜 쌓인다
  float crack = dot(diffuseColor.rgb, vec3(0.33));
  snowAmt = smoothstep(${LINE[0].toFixed(1)}, ${LINE[1].toFixed(1)}, vSnowPos.y + wobble)
    * smoothstep(0.3, 0.62, up.y + crack * 0.25);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.86, 0.9, 0.96), snowAmt);
}`,
          )
          .replace(
            '#include <roughnessmap_fragment>',
            '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.6, snowAmt);',
          )
      }
      m.customProgramCacheKey = () => 'snow'
      m.needsUpdate = true
    }
  })
}
