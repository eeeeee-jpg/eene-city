import { useFrame } from '@react-three/fiber'
import { useMemo } from 'react'
import { CanvasTexture, Color, NearestFilter, ShaderMaterial } from 'three'
import { BILLBOARD_TEXT as T } from '../../data/spaces'

const token = (name: string) =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim()

/**
 * 전광판 화면. 신호 없는 비디오테이프의 파란 화면: 줄마다 떨림, 아래쪽 트래킹 노이즈,
 * 가끔 튀는 가로 띠, 글자 색 번짐, 주사선. 구운 전광판 글자 바로 앞에 판을 세워 덮는다.
 * at: 판 가운데 (남쪽을 본다). size: 폭과 높이 (m)
 */
export function BlueScreen({
  at,
  size,
}: {
  at: [number, number, number]
  size: [number, number]
}) {
  const mat = useMemo(
    () =>
      new ShaderMaterial({
        uniforms: {
          t: { value: 0 },
          map: { value: osd(size[0] / size[1]) },
          blue: { value: new Color(token('--vhs-blue')) },
        },
        vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        fragmentShader: FRAG,
        toneMapped: false,
      }),
    [size],
  )
  useFrame(({ clock }) => {
    mat.uniforms.t!.value = clock.elapsedTime
  })
  return (
    <mesh position={at} material={mat}>
      <planeGeometry args={size} />
    </mesh>
  )
}

/** 화면 글자. 작은 캔버스에 그려 픽셀이 보이게 늘린다 */
function osd(aspect: number) {
  const h = 150
  const w = Math.round(h * aspect)
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  const g = c.getContext('2d')!
  g.font = `bold 17px 'Lucida Console', 'Courier New', monospace`
  g.textBaseline = 'top'
  const white = token('--vhs-white')
  const green = token('--vhs-green')
  // 왼쪽 위: 테이프 그림과 모드
  g.strokeStyle = white
  g.lineWidth = 2
  g.strokeRect(42, 24, 20, 11)
  g.fillStyle = white
  g.fillRect(46, 28, 4, 4)
  g.fillRect(54, 28, 4, 4)
  g.fillStyle = green
  g.fillText(T.mode, 41, 40)
  // 오른쪽 위: 속도와 재생 표시, 시각
  g.fillStyle = white
  g.textAlign = 'right'
  g.fillText(`${T.speed} \u25B6`, w - 42, 22)
  g.fillText(T.time, w - 42, 40)
  // 오른쪽 아래: 날짜 자리에 준비 중
  g.fillText(T.note, w - 42, h - 38)
  const t = new CanvasTexture(c)
  t.magFilter = NearestFilter
  t.minFilter = NearestFilter
  t.generateMipmaps = false
  return t
}

const FRAG = /* glsl */ `
uniform float t;
uniform sampler2D map;
uniform vec3 blue;
varying vec2 vUv;
const float LINES = 240.0;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main(){
  vec2 uv = vUv;
  float line = floor(uv.y * LINES);
  // 줄마다 조금씩 떨린다
  uv.x += (h(vec2(line, floor(t * 30.0))) - 0.5) * 0.0025;
  // 아래쪽은 트래킹이 어긋나 크게 찢긴다
  float low = smoothstep(0.14, 0.0, uv.y);
  uv.x += low * (h(vec2(line, floor(t * 18.0))) - 0.5) * 0.06;
  // 가끔 가로 띠 하나가 옆으로 튄다
  float g = floor(t * 2.5);
  float band = step(0.72, h(vec2(g, 2.0))) * step(abs(uv.y - h(vec2(g, 1.0))), 0.025);
  uv.x += band * (h(vec2(line, g)) - 0.3) * 0.09;

  vec3 col = blue * (0.93 + 0.07 * h(vec2(line, floor(t * 12.0))));
  // 글자는 빨강과 파랑이 양옆으로 번진다
  vec4 o = texture2D(map, uv);
  float r = texture2D(map, uv + vec2(0.003, 0.0)).a;
  float b = texture2D(map, uv - vec2(0.003, 0.0)).a;
  col += vec3(r, 0.0, b) * 0.35 * (1.0 - o.a);
  col = mix(col, o.rgb, o.a);

  // 흰 줄무늬 잡음: 위는 드물고 아래로 갈수록 빽빽하다
  float x = floor(uv.x * 70.0 + h(vec2(line, 3.0)) * 70.0);
  float n = h(vec2(x, line) + floor(t * 24.0));
  float density = 0.002 + 0.45 * low * low + band * 0.35;
  col = mix(col, vec3(0.92, 0.92, 1.0), step(1.0 - density, n));

  // 주사선, 천천히 올라가는 밝은 띠, 깜박임
  col *= 0.88 + 0.12 * sin(vUv.y * LINES * 6.2832);
  col += 0.05 * smoothstep(0.07, 0.0, abs(fract(vUv.y - t * 0.07) - 0.5));
  col *= 0.96 + 0.04 * h(vec2(floor(t * 24.0), 7.0));
  gl_FragColor = vec4(col, 1.0);
}`
