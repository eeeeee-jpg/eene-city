import { useEnvironment, useGLTF } from '@react-three/drei'
import { type ThreeEvent, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  type Group,
  MathUtils,
  Mesh,
  MeshStandardMaterial,
  type Object3D,
  type PerspectiveCamera,
  type Texture,
} from 'three'
import { withKTX2 } from '../../core/loaders'
import { SHELF } from '../../data/spaces/vending'
import type { PortfolioId } from '../../data/types'
import { Lightmap } from '../plaza/PlazaScene'
import { BAR, DIAL, FILL, FOV, MACHINE, PER_ROW, slotOf, WINDOW } from './layout'
import { barPose, handPose } from './pose'
import { DURATION, elapsed, useVendingStore } from './store'
import {
  FOIL_COLOR,
  foilTexture,
  sleevePaper,
  soldTexture,
  wrapperTexture,
} from './wrappers'

/** 선반의 칸 수 */
const SLOTS = PER_ROW.reduce((a, b) => a + b, 0)

export const VENDING_MODEL = '/models/vending/vending.glb'
export const VENDING_LIGHTMAP = '/models/vending/vending_lightmap.ktx2'
/** 후처리 노출이 바깥 햇빛에 맞춰져 있어 구운 실내등이 그대로면 하얗게 뜬다 */
const LIGHT_GAIN = 0.45
/** 주변 반사 세기 */
const LETTER_GLOW = '#7a0a05'
const SIGN_GLOW = 0.85
const CHROME_ENV = 1.0
const ENAMEL_ENV = 0.35
const ENAMEL = [
  'vend_teal',
  'vend_salmon',
  'vend_shell',
  'vend_steel',
  'vend_red',
  'vend_white',
]
const ROOM_HDRI = '/models/vending/comfy_cafe_1k.hdr'
// 아래 안내 글 자리를 비우려고 조금 낮게 본다
export const EYE_Y = MACHINE.height / 2 - 0.05

const pointer = (on: boolean) => () => (document.body.style.cursor = on ? 'pointer' : '')

/** 자판기 재질 손질: 때 데칼, 간판 글자. 주변이 비쳐야 하는 재질(크롬, 에나멜 칠)을 돌려준다 */
export function dress(scene: Object3D): MeshStandardMaterial[] {
  const shiny = new Set<MeshStandardMaterial>()
  scene.traverse((obj) => {
    if (!(obj instanceof Mesh)) return
    obj.receiveShadow = obj.castShadow = false
    for (const m of [obj.material].flat()) {
      if (!(m instanceof MeshStandardMaterial)) continue
      if (m.metalness > 0.5 || ENAMEL.includes(m.name)) shiny.add(m)
      // 간판 글자: 불 켜진 판 앞에서도 붉게 보이게 스스로 빛난다
      if (m.name === 'vend_letter') m.emissive.set(LETTER_GLOW)
      // 간판 판이 너무 밝으면 빛 번짐이 글자색을 씻는다
      if (m.name === 'vend_sign') m.emissiveIntensity = SIGN_GLOW
      // 때 데칼은 그리지 않는다 (도시와 같은 결정)
      if (obj.userData.decal) obj.visible = false
    }
  })
  return [...shiny]
}

/**
 * 초콜릿 자판기. scripts/bake/vending.py 로 만든 자판기를 정면에서 본다.
 * 초콜릿을 고르고 다이얼을 돌리면 떨어져 나오고, 나온 초콜릿이 프로젝트 페이지(VendingHud)를 연다.
 */
export function VendingScene() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(VENDING_MODEL, false, true, withKTX2(gl))
  // 크롬과 에나멜 칠은 실내가 비쳐야 금속으로 보인다. 방 사진(HDRI)을 반사에만 쓴다
  const room = useEnvironment({ files: ROOM_HDRI })
  const shiny = useMemo(() => dress(scene), [scene])
  useFrame(() => {
    useVendingStore.getState().tick()
    // Lightmap 이 낮춘 반사를 되돌린다
    for (const m of shiny) {
      m.envMap = room
      m.envMapIntensity = m.metalness > 0.5 ? CHROME_ENV : ENAMEL_ENV
    }
  })

  return (
    <>
      <primitive object={scene} />
      <Lightmap url={VENDING_LIGHTMAP} root={scene} gain={LIGHT_GAIN} />
      <Shelf env={room} />
      <Eye />
    </>
  )
}

/** 선반의 초콜릿, 다이얼, 유리. 자판기 좌표 그대로라 자판기를 옮기면 같이 묶어 옮긴다 */
/** env: 다이얼과 유리에 비칠 주변. 없으면 하늘이 비친다 */
export function Shelf({ inert = false, env }: { inert?: boolean; env?: Texture }) {
  return (
    <>
      {SHELF.map((id, i) => (
        <Bar key={id} id={id} index={i} inert={inert} />
      ))}
      {Array.from({ length: SLOTS - SHELF.length }, (_, i) => (
        <SoldOut key={i} index={SHELF.length + i} />
      ))}
      <Dial inert={inert} env={env} />
      {/* 유리. 클릭은 뒤의 초콜릿으로 지나간다 */}
      <mesh position={[WINDOW.x, WINDOW.y, -0.004]} raycast={() => null}>
        <planeGeometry args={[WINDOW.w, WINDOW.h]} />
        <meshStandardMaterial
          color="#1c2a2a"
          transparent
          opacity={0.07}
          roughness={0.02}
          metalness={1}
          envMap={env ?? null}
          envMapIntensity={0.5}
        />
      </mesh>
    </>
  )
}

/** 고정 카메라. 자판기가 화면 높이(세로 화면에서는 폭)의 FILL 을 채우는 거리에 선다 */
export function eyeDistance(aspect: number) {
  const half = Math.tan(MathUtils.degToRad(FOV) / 2)
  return Math.max(MACHINE.height / 2 / half, MACHINE.width / 2 / (half * aspect)) / FILL
}

function Eye() {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const aspect = useThree((s) => s.size.width / s.size.height)
  useEffect(() => {
    camera.fov = FOV
    camera.position.set(0, EYE_Y, eyeDistance(aspect))
    camera.rotation.set(0, 0, 0)
    camera.updateProjectionMatrix()
  }, [camera, aspect])
  return null
}

/** 빈 칸: 살짝 기울여 건 SOLD OUT 표 */
function SoldOut({ index }: { index: number }) {
  const map = useMemo(soldTexture, [])
  const [x, y, z] = slotOf(index)
  return (
    <mesh position={[x, y, z]} rotation={[0, 0, -0.12]} raycast={() => null}>
      <planeGeometry args={[BAR.w * 0.95, BAR.w * 0.95 * (280 / 600)]} />
      <meshBasicMaterial map={map} transparent toneMapped={false} />
    </mesh>
  )
}

const FOIL_INSET = 0.96
/** 띠지: 높이는 몸통의 72/90 (템플릿과 같다) */
const SLEEVE = { w: BAR.w + 0.004, h: BAR.h * 0.8, d: BAR.d + 0.004 }

function Bar({ id, index, inert }: { id: PortfolioId; index: number; inert: boolean }) {
  const ref = useRef<Group>(null)
  const map = useMemo(() => wrapperTexture(id), [id])
  const foil = useMemo(foilTexture, [])
  const paper = useMemo(sleevePaper, [])
  const aspect = useThree((s) => s.size.width / s.size.height)
  const slot = useMemo(() => slotOf(index), [index])
  const hand = useMemo(
    () => handPose([0, EYE_Y, eyeDistance(aspect)], FOV, aspect),
    [aspect],
  )

  useFrame((_, dt) => {
    const g = ref.current
    if (!g) return
    const { picked, phase } = useVendingStore.getState()
    if (picked !== id) {
      // 선반으로 돌아간다
      const k = 1 - Math.exp(-dt * 10)
      g.position.lerp({ x: slot[0], y: slot[1], z: slot[2] }, k)
      g.rotation.set(0, 0, 0)
      g.scale.setScalar(MathUtils.lerp(g.scale.x, 1, k))
      return
    }
    const p = barPose(phase, elapsed(), slot, hand)
    if (phase === 'idle') {
      g.position.lerp(
        { x: p.position[0], y: p.position[1], z: p.position[2] },
        1 - Math.exp(-dt * 12),
      )
    } else g.position.set(...p.position)
    g.rotation.set(0, p.spin, p.roll)
    g.scale.setScalar(p.scale)
  })

  const pick = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation()
    useVendingStore.getState().pick(id)
  }
  return (
    <group
      ref={ref}
      position={slot}
      onClick={inert ? undefined : pick}
      onPointerOver={pointer(true)}
      onPointerOut={pointer(false)}
    >
      {/* 은박에 싼 몸통. 앞면 그림의 둥근 모서리 밖으로 상자가 비치지 않게 조금 작다 */}
      <mesh>
        <boxGeometry args={[BAR.w * FOIL_INSET, BAR.h * FOIL_INSET, BAR.d]} />
        <meshStandardMaterial color={FOIL_COLOR} roughness={0.5} />
      </mesh>
      {/* 선반 등 아래라 스스로 밝다. 실시간 조명이 없어 그림을 빛으로도 쓴다 */}
      <mesh position={[0, 0, BAR.d / 2 + 0.0005]}>
        <planeGeometry args={[BAR.w, BAR.h]} />
        <meshStandardMaterial
          map={foil}
          emissive="#fff"
          emissiveMap={foil}
          emissiveIntensity={0.22}
          roughness={0.45}
          alphaTest={0.5}
        />
      </mesh>
      {/* 몸통을 감싼 종이 띠지: 몸통보다 살짝 넓고 두껍다. 위아래로 은박이 보인다 */}
      <mesh>
        <boxGeometry args={[SLEEVE.w, SLEEVE.h, SLEEVE.d]} />
        <meshStandardMaterial color={paper} roughness={0.8} />
      </mesh>
      <mesh position={[0, 0, SLEEVE.d / 2 + 0.0005]}>
        <planeGeometry args={[SLEEVE.w, SLEEVE.h]} />
        <meshStandardMaterial
          map={map}
          emissive="#fff"
          emissiveMap={map}
          emissiveIntensity={0.22}
          roughness={0.6}
        />
      </mesh>
    </group>
  )
}

/** 다이얼. 초콜릿을 고른 뒤 누르면 한 바퀴 가까이 돌고 초콜릿이 떨어진다 */
function Dial({ inert, env }: { inert: boolean; env?: Texture }) {
  const ref = useRef<Group>(null)
  useFrame(() => {
    const { phase } = useVendingStore.getState()
    const k =
      phase === 'turning'
        ? MathUtils.smoothstep(elapsed() / DURATION.turning, 0, 1)
        : phase === 'idle'
          ? 0
          : 1
    if (ref.current) ref.current.rotation.z = -k * Math.PI * 1.5
  })
  return (
    <group
      ref={ref}
      position={DIAL}
      onClick={
        inert
          ? undefined
          : (e) => {
              e.stopPropagation()
              useVendingStore.getState().turn()
            }
      }
      onPointerOver={pointer(true)}
      onPointerOut={pointer(false)}
    >
      {/* 겹친 원판 손잡이와 가리킴 홈 */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.07, 0.078, 0.03, 64]} />
        <meshStandardMaterial
          color="#d6d3cb"
          roughness={0.22}
          metalness={0.8}
          envMap={env ?? null}
          envMapIntensity={CHROME_ENV}
        />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0, 0.022]}>
        <cylinderGeometry args={[0.04, 0.048, 0.02, 48]} />
        <meshStandardMaterial
          color="#e8e5dc"
          roughness={0.3}
          metalness={0.8}
          envMap={env ?? null}
          envMapIntensity={CHROME_ENV}
        />
      </mesh>
      <mesh position={[0, 0.055, 0.017]}>
        <boxGeometry args={[0.01, 0.03, 0.006]} />
        <meshStandardMaterial color="#b3140c" roughness={0.4} />
      </mesh>
    </group>
  )
}
