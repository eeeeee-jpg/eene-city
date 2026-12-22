import { applySnowIn } from '../../core/materials/snow'
import { vendingBlock } from '../vending/layout'
import { useGLTF, useKTX2 } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useState } from 'react'
import {
  DoubleSide,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  type Material,
  type Object3D,
} from 'three'
import { withKTX2 } from '../../core/loaders'
import { colliders, collidersFrom, fence, type Rect } from '../../core/player/collision'
import { applyInteriorWindowsIn } from '../../core/materials/InteriorWindows'
import { makeWater } from '../../core/materials/water'
import { useEnvironmentStore } from '../../stores/environmentStore'

export const PLAZA_MODEL = '/models/plaza-ref/plaza-ref.glb'
export const PLAZA_LIGHTMAP = '/models/plaza-ref/plaza-ref_lightmap.ktx2'
/** 건물 여섯 채가 둘러싼 광장과 해안 산책로까지만 걷는다. 그 밖은 옹벽과 언덕이다 (scripts/bake/enclose.py) */
// 해안도로는 터널 입구 8m 앞에서 멈춘다
export const PLAZA_BOUNDS: Rect = { minX: -32, maxX: 38, minZ: -23.6, maxZ: 40 }
/** 광장 동서쪽 건물 줄. 언덕은 충돌이 없어 건물 사이 틈을 막는다 */
const PLAZA_BLOCKS: Rect[] = [
  { minX: -40, maxX: -22, minZ: -24, maxZ: 18 },
  { minX: 22, maxX: 46, minZ: -24, maxZ: 18 },
  vendingBlock('plaza'),
]
/** scripts/bake/plaza_lightmap.py ENCODE 와 같아야 한다 */
const LIGHTMAP_ENCODE = 2
/** 라이트맵이 하늘빛을 이미 담고 있어 환경맵은 반사 위주로만 남긴다 */
const LIGHTMAPPED_ENV = 0.25

/**
 * 광장 한 블록. scripts/bake/plaza_graybox.py → pnpm assets 로 만든 glb를 띄운다.
 * url을 바꾸면 같은 규칙(창문 extras, 그림자)으로 다른 광장 안도 띄운다.
 */
export function PlazaScene({
  url = PLAZA_MODEL,
  lightmap = PLAZA_LIGHTMAP,
  bounds = PLAZA_BOUNDS,
  blocks = PLAZA_BLOCKS,
}: {
  url?: string
  /** 구운 간접광. null이면 환경맵만 쓴다 */
  lightmap?: string | null
  /** 걸어 다닐 범위 (three 좌표) */
  bounds?: Rect
  /** 범위 안에서 못 들어가는 곳. 언덕은 충돌이 없어 건물 사이 틈을 이걸로 막는다 */
  blocks?: Rect[]
}) {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(url, false, true, withKTX2(gl))
  const sky = useEnvironmentStore((s) => s.env.fogColor)
  // 위층 창 뒤에 투영하는 방 사진 묶음
  const rooms = useKTX2('/textures/rooms.ktx2', '/basis/')
  const litRatio = useEnvironmentStore((s) => s.env.windowLitRatio)
  const daylight = useEnvironmentStore((s) => s.env.windowDaylight)

  useEffect(() => {
    scene.traverse((obj) => {
      if (obj instanceof Mesh) {
        obj.castShadow = true
        obj.receiveShadow = true
        // 때·얼룩 데칼(벽의 물자국과 먼지, 바닥의 얼룩과 웅덩이)은 그리지 않는다. 더러워 보인다는 사용자 판단 (2026-12-21)
        if (obj.userData.decal) obj.visible = false
      }
    })
    applyInteriorWindowsIn(scene, sky, litRatio, rooms, daylight)
    applySnowIn(scene)
  }, [scene, sky, litRatio, rooms, daylight])

  // 바다: 이름이 sea로 끝나는 메시 (plaza: sea, plaza-ref: ref_sea)
  const [water] = useState(makeWater)
  useFrame((_, dt) => {
    water.uTime.value += dt
  })
  useEffect(() => {
    scene.traverse((obj) => {
      if (obj instanceof Mesh && obj.name.endsWith('sea')) {
        obj.material = water.material
        obj.castShadow = false
      }
      // 터널 속: 환경광과 포그를 받으면 푸르스름한 상자로 보인다. 빛을 안 받는 검정으로 둔다
      if (obj instanceof Mesh && obj.name === 'tunnel') {
        obj.material = new MeshBasicMaterial({
          color: '#030405',
          fog: false,
          side: DoubleSide,
        })
        obj.castShadow = false
      }
    })
  }, [scene, water])

  useEffect(() => {
    colliders.splice(
      0,
      colliders.length,
      ...collidersFrom(scene),
      ...fence(bounds),
      ...blocks,
    )
    return () => {
      colliders.length = 0
    }
  }, [scene, bounds, blocks])

  return (
    <>
      <primitive object={scene} />
      {lightmap && <Lightmap url={lightmap} root={scene} />}
    </>
  )
}

/** uv1(TEXCOORD_1)이 있는 메시의 재질에 라이트맵을 건다. uv1 없는 메시와 같이 쓰는 재질은 건너뛴다 */
export function Lightmap({
  url,
  root,
  gain = 1,
}: {
  url: string
  root: Object3D
  /** 구운 밝기에 곱한다. 실내처럼 노출이 다른 공간에서 맞춘다 */
  gain?: number
}) {
  const tex = useKTX2(url, '/basis/')
  useEffect(() => {
    tex.channel = 1
    const withUv1 = new Set<Material>()
    const without = new Set<Material>()
    root.traverse((obj) => {
      if (!(obj instanceof Mesh)) return
      const mats: Material[] = Array.isArray(obj.material) ? obj.material : [obj.material]
      for (const m of mats) (obj.geometry.attributes.uv1 ? withUv1 : without).add(m)
    })
    for (const m of withUv1) {
      if (without.has(m) || !(m instanceof MeshStandardMaterial)) continue
      m.lightMap = tex
      m.lightMapIntensity = LIGHTMAP_ENCODE * Math.PI * gain
      m.envMapIntensity = LIGHTMAPPED_ENV
      m.needsUpdate = true
    }
  }, [tex, root, gain])
  return null
}
