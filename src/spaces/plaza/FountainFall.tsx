import { useFrame } from '@react-three/fiber'
import { useMemo } from 'react'
import { CanvasTexture, DoubleSide, RepeatWrapping } from 'three'

/**
 * 3단 분수대의 수반에서 아래 수반으로 떨어지는 물줄기. 가는 줄무늬가 흘러내리는 열린 원통 셋.
 * [원통 반지름, 윗면 높이, 아랫면 높이]. scripts/bake/plazaref_dress.py 의 분수대 수반과 맞춘다
 */
const FALLS: [number, number, number][] = [
  [0.85, 3.88, 3.0],
  [1.4, 2.98, 1.7],
  [2.1, 1.68, 0.7],
]
const SPEED = 1.6

export function FountainFall({ at }: { at: [number, number] }) {
  const streaks = useMemo(() => {
    const c = document.createElement('canvas')
    c.width = 256
    c.height = 64
    const g = c.getContext('2d')!
    // 고정된 난수: 줄기마다 굵기와 끊긴 자리가 다르다
    let seed = 7
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    for (let x = 0; x < 256; x += 4) {
      g.fillStyle = `rgba(255,255,255,${0.25 + rnd() * 0.6})`
      g.fillRect(x, 0, 1 + rnd() * 2, 64)
      g.clearRect(x, rnd() * 64, 4, 4 + rnd() * 10)
    }
    const t = new CanvasTexture(c)
    t.wrapS = t.wrapT = RepeatWrapping
    t.repeat.set(4, 1)
    return t
  }, [])
  useFrame((_, dt) => {
    streaks.offset.y += dt * SPEED
  })

  return (
    <group position={[at[0], 0, at[1]]}>
      {FALLS.map(([r, top, bottom]) => (
        <mesh key={r} position={[0, (top + bottom) / 2, 0]}>
          <cylinderGeometry args={[r, r * 1.04, top - bottom, 48, 1, true]} />
          <meshBasicMaterial
            map={streaks}
            color="#e8f5ff"
            transparent
            opacity={0.7}
            depthWrite={false}
            side={DoubleSide}
          />
        </mesh>
      ))}
    </group>
  )
}
