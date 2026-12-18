import { useEffect, useRef } from 'react'
import {
  AdditiveBlending,
  DoubleSide,
  Mesh,
  MeshPhysicalMaterial,
  ShaderMaterial,
  UniformsLib,
  UniformsUtils,
  Vector2,
  Vector3,
  type Object3D,
  type Texture,
} from 'three'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { hexToLinear } from '../heightFog'

/**
 * 창문 속 가짜 방 (interior mapping).
 *
 * 평면 하나에 창문 격자를 그리고, 창마다 뒤에 직육면체 방이 있는 것처럼
 * 시선을 방 안으로 쏴서 벽·바닥·천장을 그린다. 지오메트리는 사각형 하나라
 * 드로우콜 1이다. 불 켜진 방은 HDR로 나와 블룸에 걸린다.
 *
 * 방 그림(rooms)을 주면 벽·바닥·천장에 Blender로 렌더한 방 사진 8장 중 하나를 투영한다
 * (scripts/bake/room_atlas.py). 안 주면 색만으로 그린다. 점포(shop)는 늘 색으로 그린다.
 *
 * 건물 파사드 앞 0.5~1cm에 붙인 평면에 쓴다. 평면의 UV에서 방향을 읽는다:
 * u는 바깥에서 볼 때 오른쪽, v는 위. 그래서 Blender에서 만든 평면에도 그대로 붙는다.
 * 계산은 월드 공간에서 한다. glTF 양자화로 오브젝트 공간 단위가 미터가 아닐 수 있어서다.
 */

// 방 조명 색. docs/style-bible.md의 간판 조명 색과 같다 (전구색, 백색)
const WARM = hexToLinear('#ffb27a')
const WHITE = hexToLinear('#f2f5ff')

const vertexShader = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
uniform vec3 uAxisU;
uniform vec3 uAxisV;
uniform vec3 uAxisN;
uniform float uFlipV;
varying vec2 vUv;
varying vec3 vRay;
void main() {
  vUv = uFlipV > 0.5 ? vec2( uv.x, 1.0 - uv.y ) : uv;
  // 카메라 → 이 점을 창 기준 축(오른쪽, 위, 바깥)으로 바꾼다. 단위는 미터
  vec3 r = ( modelMatrix * vec4( position, 1.0 ) ).xyz - cameraPosition;
  vRay = vec3( dot( r, uAxisU ), dot( r, uAxisV ), dot( r, uAxisN ) );
  vec4 mvPosition = modelViewMatrix * vec4( position, 1.0 );
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
`

const fragmentShader = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
uniform vec2 uGrid;      // 창 개수 (가로, 세로)
uniform vec3 uCell;      // 창 하나 크기와 방 깊이 (m)
uniform float uSeed;
uniform float uLitRatio;
uniform float uDaylight;
uniform float uWhiteRatio;
uniform float uShop;     // 1이면 점포 진열창: 항상 불 켜짐, 블라인드와 창틀 없음
uniform vec3 uWarm;
uniform vec3 uWhite;
uniform vec3 uSky;
uniform sampler2D uRooms; // 방 사진 4x2장
uniform float uHasRooms;
varying vec2 vUv;
varying vec3 vRay;

float hash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }

void main() {
  vec2 p = vUv * uGrid;
  vec2 cell = floor( p );
  vec2 local = fract( p );
  vec3 d = vRay / uCell; // 방 하나가 1x1x1이 되는 단위로
  d.z = -abs( d.z ); // 보는 쪽은 늘 바깥이다. 평면 법선이 어느 쪽이든 방은 안으로 판다

  float h1 = hash( cell + uSeed );
  float h2 = hash( cell + uSeed + 17.0 );
  float h3 = hash( cell + uSeed + 41.0 );
  bool lit = uShop > 0.5 || h1 < uLitRatio;
  vec3 lightCol = h2 < uWhiteRatio ? uWhite : uWarm;

  // 방 안 광선 교차. 앞면 z=0, 뒷벽 z=-1
  float tx = d.x > 0.0 ? ( 1.0 - local.x ) / d.x : -local.x / min( d.x, -1e-5 );
  float ty = d.y > 0.0 ? ( 1.0 - local.y ) / d.y : -local.y / min( d.y, -1e-5 );
  float tz = 1.0 / max( -d.z, 1e-5 );
  float t = min( min( tx, ty ), tz );
  vec3 hit = vec3( local, 0.0 ) + d * t;

  vec3 wall = mix( vec3( 0.55, 0.5, 0.45 ), vec3( 0.75, 0.74, 0.72 ), h3 );
  vec3 albedo;
  float emissive = 0.0;
  if ( t == ty && d.y > 0.0 ) {
    // 천장: 가운데 조명 패널
    albedo = vec3( 0.8 );
    vec2 q = abs( hit.xz - vec2( 0.5, -0.5 ) );
    emissive = lit ? step( q.x, 0.18 ) * step( q.y, 0.12 ) * 4.0 : 0.0;
  } else if ( t == ty ) {
    albedo = vec3( 0.25, 0.2, 0.17 ); // 바닥
  } else {
    albedo = wall;
  }

  // 방 사진: 창 가운데에서 방 깊이만큼 물러나 찍은 그림이라 뒷벽이 가운데 절반에 온다 (room_atlas.py)
  bool photo = uHasRooms > 0.5 && uShop < 0.5;
  if ( photo ) {
    vec2 q = 0.5 + ( hit.xy - 0.5 ) / ( 1.0 - hit.z );
    if ( h2 > 0.5 ) q.x = 1.0 - q.x; // 절반은 좌우를 뒤집어 같은 방이 덜 겹쳐 보이게
    q = clamp( q, 0.004, 0.996 );
    float k = floor( hash( cell + uSeed + 5.0 ) * 8.0 );
    // 그림의 첫 줄이 위쪽이라 v를 뒤집는다
    albedo = texture2D( uRooms, ( vec2( mod( k, 4.0 ), floor( k / 4.0 ) ) + vec2( q.x, 1.0 - q.y ) ) / vec2( 4.0, 2.0 ) ).rgb;
    emissive = 0.0;
  }

  // 점포: 뒷벽에 진열 선반과 물건, 바닥은 타일, 방 중간에 계산대
  if ( uShop > 0.5 ) {
    if ( t == tz ) {
      vec2 q = vec2( hit.x * 9.0, hit.y * 5.0 );
      vec2 id = floor( q );
      vec2 f = fract( q );
      float item = step( 0.12, f.x ) * step( f.x, 0.88 ) * step( 0.1, f.y ) * step( f.y, 0.35 + 0.55 * hash( id + cell + uSeed ) );
      vec3 ic = 0.2 + 0.6 * vec3( hash( id + 1.3 + uSeed ), hash( id + 7.1 + uSeed ), hash( id + 3.7 + uSeed ) );
      albedo = mix( wall * 0.7, ic, item );
      if ( f.y < 0.1 ) albedo = vec3( 0.22, 0.15, 0.1 ); // 선반 널
      if ( hit.y > 0.8 ) albedo = wall * 0.8;
    } else if ( t == tx ) {
      float fy = fract( hit.y * 5.0 );
      albedo = fy < 0.1 ? vec3( 0.22, 0.15, 0.1 ) : wall * ( hit.y < 0.8 && fract( hit.z * 7.0 ) > 0.2 && fy < 0.6 ? 0.45 : 0.75 );
    } else if ( t == ty && d.y < 0.0 ) {
      vec2 tile = floor( vec2( hit.x * 6.0, hit.z * 12.0 ) );
      albedo = mod( tile.x + tile.y, 2.0 ) < 0.5 ? vec3( 0.32, 0.3, 0.27 ) : vec3( 0.16, 0.15, 0.14 );
    }
    // 계산대: z=-0.45에 선 낮은 상자의 앞면
    float tc = 0.45 / max( -d.z, 1e-5 );
    vec3 hc = vec3( local, 0.0 ) + d * tc;
    if ( tc < t && hc.y < 0.36 && hc.x > 0.12 && hc.x < 0.75 && hc.x > 0.0 ) {
      hit = hc;
      albedo = hc.y > 0.33 ? vec3( 0.5, 0.45, 0.4 ) : vec3( 0.18, 0.12, 0.08 );
      emissive = 0.0;
    }
  }

  // 조명이 천장에 있으니 위쪽이 밝고, 창에서 멀수록 조금 어둡다
  float light = lit ? ( 0.35 + 0.65 * hit.y ) * ( 1.0 - 0.35 * -hit.z ) * ( uShop > 0.5 ? 0.6 : 1.4 ) : 0.025;
  // 사진에는 조명이 이미 들어 있다. 불 꺼진 방도 낮에는 창으로 든 빛에 어렴풋이 보인다
  // 불 꺼진 방은 창으로 든 낮빛만 받는다. 안쪽으로 갈수록 어둡다
  if ( photo ) light = lit ? 1.05 : uDaylight * ( 1.0 + 0.6 * hit.z );
  // 방마다 밝기가 다르다. 전부 같으면 판지처럼 보인다
  light *= 0.55 + 0.9 * h3;
  vec3 room = albedo * light * ( lit ? lightCol : ( photo ? mix( uSky, vec3( 1.0 ), 0.5 ) : uSky ) ) + emissive * lightCol;
  // 뒷벽 가구 그림자: 방마다 높이가 다른 어두운 덩어리 (책장, 소파 등받이)
  if ( uShop < 0.5 && !photo && t == tz ) {
    float fx = fract( hit.x * 2.0 + h2 );
    float top = 0.25 + 0.4 * hash( cell + floor( hit.x * 2.0 + h2 ) + uSeed );
    if ( hit.y < top && fx > 0.08 ) room *= 0.45;
  }
  // 커튼: 창 양옆. 창 구멍은 칸(3m 모듈)의 가운데 70%쯤이라 그만큼 안쪽에서 시작한다
  if ( uShop < 0.5 && h2 > 0.35 ) {
    float cw = 0.2 + 0.1 * h1;
    if ( min( local.x, 1.0 - local.x ) < cw ) room = ( lit ? lightCol * 0.35 : vec3( 0.02 ) ) * ( 0.7 + 0.3 * sin( local.x * 180.0 ) );
  }

  // 블라인드: 방마다 내려온 정도가 다르다. 불 켜진 방은 블라인드가 뒤에서 비친다
  float blind = uShop < 0.5 && h3 > 0.6 ? ( h3 - 0.6 ) * 2.0 : 0.0;
  if ( local.y > 1.0 - blind ) room = lit ? lightCol * 0.55 : vec3( 0.03 );

  // 유리 반사: 비스듬히 볼수록 하늘이 비친다
  float cosV = abs( normalize( vRay ).z );
  float fresnel = 0.04 + 0.96 * pow( 1.0 - cosV, 5.0 );
  vec3 col = mix( room, uSky, fresnel );

  // 창틀
  vec2 edge = min( local, 1.0 - local );
  if ( uShop < 0.5 && min( edge.x, edge.y ) < 0.05 ) col = vec3( 0.03 );

  gl_FragColor = vec4( col, 1.0 );
  #include <fog_fragment>
}
`

export interface InteriorOptions {
  /** 창 개수 (가로, 세로) */
  cols: number
  rows: number
  /** 방 깊이 (m) */
  depth?: number
  /** 불 켜진 방 비율 */
  litRatio?: number
  /** 불 켜진 방 중 백색 조명 비율. 나머지는 전구색 */
  whiteRatio?: number
  /** 점포 진열창. 항상 불이 켜져 있고 블라인드와 창틀을 그리지 않는다 (틀은 모델에 있다) */
  shop?: boolean
  /** 같은 건물이 반복돼 보이지 않게 건물마다 다르게 준다 */
  seed?: number
  /** 어두운 방과 유리에 비치는 하늘 색 (hex) */
  sky: string
  /** 방 사진 묶음 (/textures/rooms.ktx2). 없으면 색만으로 그린다 */
  rooms?: Texture
  /** 불 꺼진 방의 밝기. 기본 0.12(해질녘) */
  daylight?: number
}

/** 평면 메시의 월드 공간 축을 UV에서 읽는다. 길이는 UV 0→1의 실제 거리(m) */
function planeAxes(mesh: Mesh) {
  mesh.updateWorldMatrix(true, false)
  const pos = mesh.geometry.getAttribute('position')
  const uv = mesh.geometry.getAttribute('uv')
  const index = mesh.geometry.getIndex()
  const [i0, i1, i2] = index ? [index.getX(0), index.getX(1), index.getX(2)] : [0, 1, 2]
  // getX/getY는 양자화된(normalized) 속성도 실제 값으로 돌려준다
  const p = [i0, i1, i2].map((i) =>
    new Vector3(pos.getX(i), pos.getY(i), pos.getZ(i)).applyMatrix4(mesh.matrixWorld),
  )
  const t = [i0, i1, i2].map((i) => new Vector2(uv.getX(i), uv.getY(i)))
  const [p0, p1, p2] = p as [Vector3, Vector3, Vector3]
  const [t0, t1, t2] = t as [Vector2, Vector2, Vector2]
  const e1 = p1.clone().sub(p0)
  const e2 = p2.clone().sub(p0)
  const d1 = t1.clone().sub(t0)
  const d2 = t2.clone().sub(t0)
  const r = 1 / (d1.x * d2.y - d2.x * d1.y)
  const u = e1
    .clone()
    .multiplyScalar(d2.y)
    .sub(e2.clone().multiplyScalar(d1.y))
    .multiplyScalar(r)
  const v = e2
    .clone()
    .multiplyScalar(d1.x)
    .sub(e1.clone().multiplyScalar(d2.x))
    .multiplyScalar(r)
  return { u, v, n: u.clone().cross(v).normalize() }
}

/** 평면 메시에 가짜 방 머티리얼을 입힌다. 이전 머티리얼은 해제한다. */
export function applyInteriorWindows(mesh: Mesh, o: InteriorOptions) {
  const { u, v, n } = planeAxes(mesh)
  // glTF는 UV의 v가 아래로 자란다. 그대로 두면 방이 뒤집혀 바닥이 천장에 온다
  const flipV = v.y < 0
  if (flipV) v.negate()
  const material = new ShaderMaterial({
    vertexShader,
    fragmentShader,
    fog: true,
    uniforms: UniformsUtils.merge([
      UniformsLib.fog,
      {
        uGrid: { value: new Vector2(o.cols, o.rows) },
        uCell: {
          value: new Vector3(u.length() / o.cols, v.length() / o.rows, o.depth ?? 4),
        },
        uAxisU: { value: u.clone().normalize() },
        uAxisV: { value: v.clone().normalize() },
        uAxisN: { value: n },
        uFlipV: { value: flipV ? 1 : 0 },
        uSeed: { value: o.seed ?? 0 },
        uLitRatio: { value: o.litRatio ?? 0.6 },
        uDaylight: { value: o.daylight ?? 0.12 },
        uWhiteRatio: { value: o.whiteRatio ?? 0.3 },
        uShop: { value: o.shop ? 1 : 0 },
        uWarm: { value: new Vector3(...WARM) },
        uWhite: { value: new Vector3(...WHITE) },
        uSky: { value: new Vector3(...hexToLinear(o.sky)) },
        uHasRooms: { value: o.rooms ? 1 : 0 },
      },
    ]),
  })
  // merge는 값을 복제한다. 텍스처는 복제하지 않고 같은 것을 가리키게 뒤에 넣는다
  material.uniforms.uRooms = { value: o.rooms ?? null }
  const old = mesh.material
  ;(Array.isArray(old) ? old : [old]).forEach((m) => m.dispose())
  mesh.material = material
  mesh.castShadow = false
}

/**
 * 유리. 검은 바탕을 더하기로 섞어서 뒤의 방은 그대로 두고 하늘·태양 반사만 얹는다.
 * 유리가 없으면 창이 뚫린 구멍으로 보인다.
 */
const glass = new MeshPhysicalMaterial({
  color: 0x000000,
  roughness: 0.03,
  ior: 1.6,
  transparent: true,
  blending: AdditiveBlending,
  depthWrite: false,
  side: DoubleSide,
  polygonOffset: true,
  polygonOffsetFactor: -2,
  polygonOffsetUnits: -2,
})

/**
 * glTF 장면에서 extras.window가 있는 평면을 찾아 가짜 방을 입힌다.
 * extras.glass가 있는 평면은 진짜 방 앞의 유리다. 가짜 방 창에도 같은 유리를 한 겹 덧댄다.
 * extras: cols, rows, seed (scripts/bake/plaza_graybox.py가 넣는다)
 */
export function applyInteriorWindowsIn(
  root: Object3D,
  sky: string,
  litRatio?: number,
  rooms?: Texture,
  daylight?: number,
) {
  root.traverse((obj) => {
    const e = obj.userData
    if (!(obj instanceof Mesh)) return
    if (e.glass) {
      obj.material = glass
      // 그림자를 드리우면 방 안으로 해가 못 들어온다
      obj.castShadow = false
      obj.receiveShadow = false
      return
    }
    if (!e.window) return
    if (!e.glazed) {
      e.glazed = true
      const pane = new Mesh(obj.geometry, glass)
      pane.renderOrder = 1
      obj.add(pane)
    }
    applyInteriorWindows(obj, {
      cols: e.cols,
      rows: e.rows,
      seed: e.seed,
      shop: e.shop,
      depth: e.shop ? 4.5 : undefined,
      sky,
      litRatio,
      rooms,
      daylight,
    })
  })
}

interface Props extends Omit<InteriorOptions, 'cols' | 'rows' | 'sky'> {
  width: number
  height: number
  /** 창 개수 (가로, 세로) */
  grid: [number, number]
  position?: [number, number, number]
  rotation?: [number, number, number]
}

/** 코드로 세우는 창 평면. 샌드박스와 glb가 없는 곳에서 쓴다 */
export function InteriorWindows({
  width,
  height,
  grid,
  position,
  rotation,
  ...o
}: Props) {
  const fogColor = useEnvironmentStore((s) => s.env.fogColor)
  const ref = useRef<Mesh>(null)
  const [cols, rows] = grid
  const { depth, litRatio, whiteRatio, seed } = o
  useEffect(() => {
    const mesh = ref.current
    if (!mesh) return
    applyInteriorWindows(mesh, {
      cols,
      rows,
      depth,
      litRatio,
      whiteRatio,
      seed,
      sky: fogColor,
    })
    return () => (mesh.material as ShaderMaterial).dispose()
  }, [width, height, cols, rows, depth, litRatio, whiteRatio, seed, fogColor])

  return (
    <mesh ref={ref} position={position} rotation={rotation}>
      <planeGeometry args={[width, height]} />
    </mesh>
  )
}
