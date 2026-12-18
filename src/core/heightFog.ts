import { ShaderChunk } from 'three'
import type { EnvironmentState } from '../data/environment'

/**
 * three의 FogExp2를 높이 포그로 바꾼다. 모든 머티리얼에 한 번에 걸린다.
 *
 * - 낮을수록 짙다. 지면에 깔리고 건물 위쪽과 하늘은 맑게 남는다
 * - 태양 쪽을 볼 때 포그가 태양 색으로 번진다. 해질녘 공기감의 핵심이다
 *
 * 색과 기본 밀도는 three의 fog 유니폼을 그대로 쓰므로 실시간으로 바뀐다.
 * 태양 방향·높이 감쇠·산란 세기는 상수로 박혀서 셰이더 컴파일 전에 한 번 깔아야 한다.
 * shortcut: 상수가 바뀌면 머티리얼을 다시 컴파일해야 한다. 날씨·시간대를 실시간으로 돌릴 때 유니폼으로 바꾼다
 */
const f = (n: number) => n.toFixed(5)

export function installHeightFog(env: EnvironmentState) {
  const [x, y, z] = env.sunDirection
  const len = Math.hypot(x, y, z)

  ShaderChunk.fog_pars_vertex = /* glsl */ `
#ifdef USE_FOG
  varying float vFogDepth;
  varying vec3 vFogWorldPosition;
#endif
`
  // mvPosition에는 인스턴싱·스키닝이 이미 반영돼 있다. 뷰 행렬의 회전은 직교라 전치가 역행렬이다
  ShaderChunk.fog_vertex = /* glsl */ `
#ifdef USE_FOG
  vFogDepth = - mvPosition.z;
  vFogWorldPosition = ( mvPosition.xyz - viewMatrix[ 3 ].xyz ) * mat3( viewMatrix );
#endif
`
  ShaderChunk.fog_pars_fragment = /* glsl */ `
#ifdef USE_FOG
  uniform vec3 fogColor;
  varying float vFogDepth;
  varying vec3 vFogWorldPosition;
  #ifdef FOG_EXP2
    uniform float fogDensity;
    const vec3 FOG_SUN_DIR = vec3( ${f(x / len)}, ${f(y / len)}, ${f(z / len)} );
    const vec3 FOG_SUN_COLOR = vec3( ${hexToLinear(env.sunColor).map(f).join(', ')} );
    const float FOG_FALLOFF = ${f(env.fogHeightFalloff)};
    const float FOG_SUN_SCATTER = ${f(env.fogSunScatter)};
  #else
    uniform float fogNear;
    uniform float fogFar;
  #endif
#endif
`
  ShaderChunk.fog_fragment = /* glsl */ `
#ifdef USE_FOG
  #ifdef FOG_EXP2
    // 높이 지수 포그를 시선 방향으로 적분한 값. 높이 0에서의 밀도가 fogDensity다
    vec3 fogRay = vFogWorldPosition - cameraPosition;
    float fogDist = length( fogRay );
    float fogDy = fogRay.y * FOG_FALLOFF;
    float fogHeight = abs( fogDy ) > 1e-4 ? ( 1.0 - exp( - fogDy ) ) / fogDy : 1.0;
    float fogAmount = fogDensity * exp( - FOG_FALLOFF * cameraPosition.y ) * fogDist * fogHeight;
    float fogFactor = 1.0 - exp( - fogAmount );
    float fogSun = pow( max( dot( fogRay / max( fogDist, 1e-4 ), FOG_SUN_DIR ), 0.0 ), 8.0 );
    vec3 fogTint = mix( fogColor, FOG_SUN_COLOR, fogSun * FOG_SUN_SCATTER );
  #else
    float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
    vec3 fogTint = fogColor;
  #endif
  gl_FragColor.rgb = mix( gl_FragColor.rgb, fogTint, fogFactor );
#endif
`
}

function toLinear(c: number) {
  const s = c / 255
  return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
}

/** '#ffb27a' → 선형 RGB. three의 fogColor 유니폼도 선형이라 맞춰야 한다 */
export function hexToLinear(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16)
  return [toLinear((n >> 16) & 255), toLinear((n >> 8) & 255), toLinear(n & 255)]
}
