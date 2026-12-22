import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useRef, useState } from 'react'
import { Mesh, MeshStandardMaterial, type Object3D } from 'three'
import { useOutlineStore } from '../../stores/outlineStore'

/** 간판 불의 밝기. 1보다 밝아야 블룸이 번진다 */
const GLOW = 4
/** 이만큼 정면에 두고 봐야 켜진다 (시선과 방향의 내적) */
const FACING = 0.8
/** 켜지는 거리 = 가장 긴 변의 이만큼. 벽에서 잰다. 전체가 화면에 들어오되 너무 멀리서는 켜지지 않는 거리다 */
const REACH = 0.8
/** 작은 물건도 이 거리에서는 켜진다 (m) */
const MIN_REACH = 10
/** 가장 가까운 신호보다 이만큼 넘게 먼 것은 켜지 않는다 (m). 앞의 자판기를 두고 뒤의 카페가 빛나지 않게 */
const BEHIND = 4

/** 지금 켜질 조건이 되는 신호들의 거리. 서로 견줘 가까운 것만 켠다 */
const candidates = new Map<object, number>()

/**
 * 열 수 있는 자리의 신호. 건물이나 물건 전체가 화면에 들어오는 거리에서 바라보면,
 * 실루엣을 따라 밝은 선이 켜져 깜빡이고(후처리 외곽선) 간판이 노랗게 빛난다.
 * box: 자리와 크기 [x0, y0, z0, x1, y1, z1]. parts: 실루엣을 이루는 도시 모델의 메시 이름.
 * parts 를 주지 않으면 box 자체가 실루엣이다 (법원처럼 건물이 너무 커서 문만 빛낼 때).
 * signs: 불을 켤 메시 이름. lights: 불을 켤 재질 이름.
 * front: 정면이 보는 방향 [x, z]. 주면 정면 쪽에 서 있을 때만 켜진다 (옆벽 앞의 자판기를 볼 때 건물이 같이 켜지지 않게)
 */
export function Beacon({
  box,
  parts,
  signs,
  lights,
  front,
  far,
}: {
  box: [number, number, number, number, number, number]
  parts?: RegExp
  signs?: string[]
  lights?: RegExp
  front?: [number, number]
  /** 켜지는 거리를 직접 정한다 (m) */
  far?: number
}) {
  const [x0, y0, z0, x1, y1, z1] = box
  const cx = (x0 + x1) / 2
  const cz = (z0 + z1) / 2
  const reach = far ?? Math.max(MIN_REACH, Math.max(x1 - x0, y1 - y0, z1 - z0) * REACH)

  const [on, setOn] = useState(false)
  const [self] = useState(() => ({}))
  useEffect(() => () => void candidates.delete(self), [self])
  useFrame(({ camera }) => {
    const dx = cx - camera.position.x
    const dz = cz - camera.position.z
    const facing =
      (-Math.sin(camera.rotation.y) * dx - Math.cos(camera.rotation.y) * dz) /
      (Math.hypot(dx, dz) || 1)
    // 가운데가 아니라 가장 가까운 벽까지의 거리
    const d = Math.hypot(
      Math.max(x0 - camera.position.x, 0, camera.position.x - x1),
      Math.max(z0 - camera.position.z, 0, camera.position.z - z1),
    )
    // 정면 벽보다 바깥에 서 있는가
    const ahead =
      !front ||
      (camera.position.x - cx) * front[0] + (camera.position.z - cz) * front[1] >
        (Math.abs(front[0]) * (x1 - x0) + Math.abs(front[1]) * (z1 - z0)) / 2
    if (d < reach && facing > FACING && ahead) candidates.set(self, d)
    else candidates.delete(self)
    const now = candidates.has(self) && d <= Math.min(...candidates.values()) + BEHIND
    if (now !== on) setOn(now)
  })

  const scene = useThree((s) => s.scene)
  const own = useRef<Mesh>(null)
  useEffect(() => {
    if (!on) return
    const list: Object3D[] = []
    if (!parts && own.current) list.push(own.current)
    else
      scene.traverse((o) => {
        if (o instanceof Mesh && o.visible && parts?.test(o.name)) list.push(o)
      })
    const { add, remove } = useOutlineStore.getState()
    add(list)
    return () => remove(list)
  }, [on, parts, scene])

  // 간판: 노란 불이 확 들어온다. signs 는 메시 이름으로(재질을 여럿이 같이 써서 처음 켤 때 복제한다),
  // lights 는 실루엣 메시 안의 재질 이름으로 고른다(한 메시에 간판과 벽이 같이 있을 때)
  useEffect(() => {
    const mats = new Set<MeshStandardMaterial>()
    scene.traverse((o) => {
      if (!(o instanceof Mesh) || !(o.material instanceof MeshStandardMaterial)) return
      if (signs?.includes(o.name)) {
        if (!o.userData.beacon) {
          o.material = o.material.clone()
          o.userData.beacon = true
        }
        mats.add(o.material)
      } else if (lights && parts?.test(o.name) && lights.test(o.material.name))
        mats.add(o.material)
    })
    for (const m of mats) {
      // 원래 빛(네온 등)을 기억해 두고 끌 때 되돌린다
      m.userData.unlit ??= { color: m.emissive.clone(), intensity: m.emissiveIntensity }
      if (on) {
        m.emissive.set(
          getComputedStyle(document.documentElement).getPropertyValue('--beacon').trim(),
        )
        m.emissiveIntensity = GLOW
      } else {
        m.emissive.copy(m.userData.unlit.color)
        m.emissiveIntensity = m.userData.unlit.intensity
      }
    }
  }, [on, signs, lights, parts, scene])

  // 보이지 않는 상자. 외곽선 후처리만 이 모양을 읽는다
  return parts ? null : (
    <mesh ref={own} position={[cx, (y0 + y1) / 2, cz]}>
      <boxGeometry args={[x1 - x0, y1 - y0, z1 - z0]} />
      <meshBasicMaterial colorWrite={false} depthWrite={false} />
    </mesh>
  )
}
