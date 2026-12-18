import { Color, MeshStandardMaterial } from 'three'

/**
 * 바다 재질. 노멀맵 텍스처 없이 셰이더에서 파도 기울기를 계산한다(다운로드 0, 텍스처 VRAM 0).
 * 반사는 장면 환경맵(하늘)과 태양 하이라이트가 맡는다.
 * shortcut: 평면 법선만 흔든다(정점은 그대로). 가까이서 파고가 보여야 하면 정점 변위나 FFT 파도로
 */
export function makeWater(color = '#0a2433') {
  const mat = new MeshStandardMaterial({
    color: new Color(color),
    roughness: 0.06,
    metalness: 0,
  })
  const uTime = { value: 0 }
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWaterPos;')
      .replace(
        '#include <worldpos_vertex>',
        '#include <worldpos_vertex>\nvWaterPos = (modelMatrix * vec4(transformed, 1.0)).xyz;',
      )
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
varying vec3 vWaterPos;
uniform float uTime;
// 방향·파장·속도가 다른 사인파 여섯 개의 기울기 합. 반환: (dh/dx, dh/dz)
vec2 waveSlope(vec2 p, float fade) {
  vec2 s = vec2(0.0);
  const int N = 6;
  for (int i = 0; i < N; i++) {
    float fi = float(i);
    float ang = fi * 2.399 + 0.6;            // 황금각으로 방향을 흩는다
    vec2 dir = vec2(cos(ang), sin(ang));
    float k = 0.35 * pow(1.55, fi);          // 파수: 긴 너울 → 잔물결
    float amp = 0.06 / k;                    // 파장에 비례하는 높이
    float w = sqrt(9.8 * k);                 // 깊은 물 분산 관계
    float ph = dot(dir, p) * k - w * uTime + fi * 1.7;
    // 멀리 있는 잔물결은 반짝이 노이즈가 되니 거리로 줄인다
    float f = mix(1.0, fade, clamp(fi / float(N - 1), 0.0, 1.0));
    s += dir * (amp * k * cos(ph) * f);
  }
  return s;
}`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
{
  float dist = length(vWaterPos - cameraPosition);
  float fade = 1.0 - smoothstep(30.0, 250.0, dist);
  vec2 sl = waveSlope(vWaterPos.xz, fade) * 1.4;
  vec3 nWorld = normalize(vec3(-sl.x, 1.0, -sl.y));
  normal = normalize((viewMatrix * vec4(nWorld, 0.0)).xyz);
}`,
      )
  }
  return { material: mat, uTime }
}
