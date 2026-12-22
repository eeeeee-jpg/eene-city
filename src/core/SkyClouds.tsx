import { useFrame } from '@react-three/fiber'
import { useMemo, useRef } from 'react'
import { BackSide, Color, Mesh, ShaderMaterial, Vector3 } from 'three'

const VERT = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`

// 구름은 하늘 평면에 투영한 프랙탈 노이즈다. 가장자리를 넓게 풀어 솜뭉치가 아니라 흩어진 구름으로 보이게 한다
const FRAG = /* glsl */ `
uniform vec3 uSun;
uniform vec3 uSunColor;
uniform float uTime;
varying vec3 vDir;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
  float a = 0.5, s = 0.0;
  for (int i = 0; i < 6; i++) { s += a * noise(p); p = p * 2.03 + vec2(17.3, 9.1); a *= 0.5; }
  return s;
}
float density(vec2 uv) {
  vec2 warp = vec2(fbm(uv * 0.7 + 3.1), fbm(uv * 0.7 - 5.7));
  float n = fbm(uv + warp * 1.4);
  float big = fbm(uv * 0.23 + 11.0);  // 구름이 몰린 곳과 빈 하늘
  return smoothstep(0.44, 0.72, n * 0.7 + big * 0.62);
}
void main() {
  vec3 d = normalize(vDir);
  float sd = max(dot(d, uSun), 0.0);
  // 해: 작은 원반과 넓게 퍼지는 빛무리. 원반은 블룸이 번지게 밝게 둔다
  vec3 glow = uSunColor * (pow(sd, 1800.0) * 30.0 + pow(sd, 90.0) * 0.9 + pow(sd, 12.0) * 0.18 + pow(sd, 3.0) * 0.03);
  float a = 0.0;
  vec3 col = vec3(0.0);
  if (d.y > 0.0) {
    vec2 uv = d.xz / (d.y + 0.08) * 0.55 + uTime * vec2(0.006, 0.002);
    float den = density(uv);
    float toSun = density(uv + normalize(uSun.xz + 1e-4) * 0.12);  // 해 쪽이 두꺼우면 그늘진다
    float lit = exp(-toSun * 1.1);
    col = mix(vec3(0.66, 0.71, 0.8), vec3(1.0, 0.99, 0.96), lit) * 1.25;
    col += uSunColor * pow(sd, 6.0) * 0.5 * (1.0 - den * 0.6);  // 해 가까운 구름의 밝은 테
    a = min(den * 1.3, 0.97) * smoothstep(0.01, 0.07, d.y);
    // 지평선으로 갈수록 대기에 묻힌다
    col = mix(vec3(0.8, 0.85, 0.92), col, smoothstep(-0.05, 0.14, d.y));
  }
  gl_FragColor = vec4(col * a + glow * (1.0 - a * 0.85), a);
}`

/**
 * 계산한 하늘(Sky) 위에 얹는 구름과 해. 카메라를 따라다니는 큰 구의 안쪽에 그린다.
 * HDRI 하늘은 구름과 해가 사진에 들어 있어 쓰지 않는다.
 */
export function SkyClouds({
  sun,
  sunColor,
}: {
  sun: [number, number, number]
  sunColor: string
}) {
  const mesh = useRef<Mesh>(null)
  const material = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG,
        uniforms: {
          uSun: { value: new Vector3(...sun).normalize() },
          uSunColor: { value: new Color(sunColor) },
          uTime: { value: 0 },
        },
        side: BackSide,
        transparent: true,
        premultipliedAlpha: true,
        depthWrite: false,
        fog: false,
      }),
    [sun, sunColor],
  )
  useFrame(({ camera, clock }) => {
    mesh.current?.position.copy(camera.position)
    material.uniforms.uTime!.value = clock.elapsedTime
  })
  return (
    // 카메라 far(1500) 안쪽. 먼 산보다 뒤에 그려진다
    <mesh ref={mesh} material={material} frustumCulled={false} renderOrder={-1}>
      <sphereGeometry args={[1400, 32, 16]} />
    </mesh>
  )
}
