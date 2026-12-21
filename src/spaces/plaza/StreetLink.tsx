import { Html } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import { useEffect, useState } from 'react'
import { caseOf } from '../../data/portfolio'
import { STREET_TEXT } from '../../data/spaces'
import type { PortfolioId } from '../../data/types'
import '../court/court.css'

const RADIUS = 3

/**
 * 길거리 오브젝트 앞. 가까이 서서 바라보면 안내가 뜨고 E나 클릭으로 케이스의 첫 링크를 새 탭에 연다.
 * at: 오브젝트 자리 (three 좌표 x, z). scripts/bake 에서 놓은 자리와 같아야 한다
 */
export function StreetLink({ id, at }: { id: PortfolioId; at: [number, number] }) {
  const url = caseOf(id)?.links?.[0]?.url
  const [near, setNear] = useState(false)

  useFrame(({ camera }) => {
    const dx = at[0] - camera.position.x
    const dz = at[1] - camera.position.z
    const facing =
      -Math.sin(camera.rotation.y) * dx - Math.cos(camera.rotation.y) * dz > 0
    const now = facing && Math.hypot(dx, dz) < RADIUS
    if (now !== near) setNear(now)
  })

  useEffect(() => {
    if (!near || !url) return
    const open = (e: KeyboardEvent) => {
      if (e.code === 'KeyE') window.open(url, '_blank', 'noopener')
    }
    window.addEventListener('keydown', open)
    return () => window.removeEventListener('keydown', open)
  }, [near, url])

  if (!near || !url) return null
  return (
    <Html center position={[at[0], 1.7, at[1]]}>
      <div className="court-hud court-door">
        <button
          className="court-prompt"
          onClick={() => window.open(url, '_blank', 'noopener')}
        >
          <kbd>E</kbd>
          {STREET_TEXT[id]}
        </button>
      </div>
    </Html>
  )
}
