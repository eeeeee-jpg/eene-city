import { Html } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import { useCallback, useEffect, useState } from 'react'
import './court/court.css'
import { DOOR_RADIUS, goTo } from './court/doors'

/** 서는 자리에서 문까지. 두 광장 모두 들어가는 건물이 서쪽을 보고 있어 문은 동쪽(+x)에 있다 */
const DOOR_AHEAD = 2.5

export type DoorSpot = { x: number; z: number; yaw: number }

/**
 * 광장의 건물 문 앞. 가까이 서면 안내가 뜨고 E로 들어간다.
 * spot: 문 앞에 서는 자리. to: 들어갈 샌드박스. from: 지금 광장. 나올 때 이 광장의 같은 자리로 돌아온다
 */
export function Door(p: {
  to: string
  from: string
  spot?: DoorSpot
  label: string
  /** 안내가 뜨는 거리. 옆에 다른 안내가 붙어 있으면 줄인다 */
  radius?: number
  /** 서는 자리에서 문까지 (x, z). 기본은 동쪽 */
  ahead?: [number, number]
  /** 있으면 공간을 옮기지 않고 이걸 부른다 */
  onEnter?: () => void
}) {
  const { to, from, spot, label, radius = DOOR_RADIUS } = p
  const [ax, az] = p.ahead ?? [DOOR_AHEAD, 0]
  const { onEnter } = p
  const enter = useCallback(
    () => (onEnter ? onEnter() : goTo(to, { from })),
    [onEnter, to, from],
  )
  const [near, setNear] = useState(false)

  useFrame(({ camera }) => {
    if (!spot) return
    const dx = spot.x + ax - camera.position.x
    const dz = spot.z + az - camera.position.z
    // 문을 등지고 있으면 띄우지 않는다. 등 뒤의 안내가 화면 앞에 뒤집혀 보인다
    const facing =
      -Math.sin(camera.rotation.y) * dx - Math.cos(camera.rotation.y) * dz > 0
    const now = facing && Math.hypot(dx - ax, dz - az) < radius
    if (now !== near) setNear(now)
  })

  useEffect(() => {
    if (!near) return
    const key = (e: KeyboardEvent) => {
      if (e.code === 'KeyE') enter()
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [near, enter])

  if (!near || !spot) return null
  return (
    <Html center position={[spot.x + ax, 1.5, spot.z + az]}>
      <div className="court-hud court-door">
        <button className="court-prompt" onClick={enter}>
          <kbd>E</kbd>
          {label}
        </button>
      </div>
    </Html>
  )
}

/** 건물에서 나와 들어온 광장의 문 앞으로 돌아간다 */
export function leaveTo(doors: Record<string, DoorSpot>, from: string) {
  // 주소로 건물에 바로 들어온 경우에는 배포 버전 광장으로 나간다
  const door = doors[from] ?? doors['plaza-ref']!
  goTo(from in doors ? from : 'plaza-ref', { at: `${door.x},${door.z},${door.yaw}` })
}
