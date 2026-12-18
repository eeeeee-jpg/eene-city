import { Html } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import { useEffect, useState } from 'react'
import { COURT_TEXT as T } from '../../data/spaces/court'
import './court.css'
import { COURT_DOORS, DOOR_RADIUS, goTo } from './doors'

/** 서는 자리에서 문까지. 두 광장 모두 법원이 서쪽을 보고 있어 문은 동쪽(+x)에 있다 */
const DOOR_AHEAD = 2.5

/**
 * 광장의 법원 문 앞. 가까이 서면 "들어가기"가 뜨고 E로 들어간다.
 * from: 지금 광장의 샌드박스 이름. 법원에서 나올 때 이 광장의 문 앞으로 돌아온다
 */
export function CourtDoor({ from }: { from: string }) {
  const door = COURT_DOORS[from]
  const [near, setNear] = useState(false)

  useFrame(({ camera }) => {
    if (!door) return
    const dx = door.x + DOOR_AHEAD - camera.position.x
    const dz = door.z - camera.position.z
    // 문을 등지고 있으면 띄우지 않는다. 등 뒤의 안내가 화면 앞에 뒤집혀 보인다
    const facing =
      -Math.sin(camera.rotation.y) * dx - Math.cos(camera.rotation.y) * dz > 0
    const now = facing && Math.hypot(dx - DOOR_AHEAD, dz) < DOOR_RADIUS
    if (now !== near) setNear(now)
  })

  useEffect(() => {
    if (!near) return
    const enter = (e: KeyboardEvent) => {
      if (e.code === 'KeyE') goTo('court', { from })
    }
    window.addEventListener('keydown', enter)
    return () => window.removeEventListener('keydown', enter)
  }, [near, from])

  if (!near) return null
  return (
    <Html center position={[door!.x + DOOR_AHEAD, 1.5, door!.z]}>
      <div className="court-hud court-door">
        <button className="court-prompt" onClick={() => goTo('court', { from })}>
          <kbd>E</kbd>
          {T.enter}
        </button>
      </div>
    </Html>
  )
}
