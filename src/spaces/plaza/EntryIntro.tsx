import { startedAt } from '../../sandbox/start'
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { CanvasTexture, SRGBColorSpace } from 'three'
import { input } from '../../core/player/input'
import { WELCOME_SIGN } from '../../data/spaces'
import { headingYaw, INTRO_DONE, INTRO_SECONDS, introPose } from './introPose'

const BOARD = { width: 9, height: 2.4, y: 5.9 }
const POST = 0.3

function signTexture() {
  const c = document.createElement('canvas')
  c.width = 1024
  c.height = Math.round((1024 * BOARD.height) / BOARD.width)
  const g = c.getContext('2d')!
  g.fillStyle = '#12675f'
  g.fillRect(0, 0, c.width, c.height)
  g.strokeStyle = '#f4efe2'
  g.lineWidth = 10
  g.strokeRect(14, 14, c.width - 28, c.height - 28)
  g.fillStyle = '#f4efe2'
  g.textAlign = 'center'
  g.font = '600 54px "Arial Narrow", Arial, sans-serif'
  g.fillText(WELCOME_SIGN.small, c.width / 2, 92)
  g.font = '800 128px "Arial Black", Arial, sans-serif'
  g.fillText(WELCOME_SIGN.big, c.width / 2, 218)
  const t = new CanvasTexture(c)
  t.colorSpace = SRGBColorSpace
  t.anisotropy = 8
  return t
}

/** 찻길을 가로지르는 환영 표지판. 걷는 범위 밖에 세워서 충돌체는 없다 */
function WelcomeSign({
  at,
  yaw,
  span,
}: {
  at: [number, number]
  yaw: number
  span: number
}) {
  const map = useMemo(signTexture, [])
  useEffect(() => () => map.dispose(), [map])
  const top = BOARD.y + BOARD.height / 2
  return (
    <group position={[at[0], 0, at[1]]} rotation-y={yaw}>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[(s * span) / 2, top / 2, 0]} castShadow>
          <boxGeometry args={[POST, top, POST]} />
          <meshStandardMaterial color="#3b4042" roughness={0.6} metalness={0.6} />
        </mesh>
      ))}
      <mesh position={[0, BOARD.y, 0]} castShadow>
        <boxGeometry args={[span, 0.2, 0.2]} />
        <meshStandardMaterial color="#3b4042" roughness={0.6} metalness={0.6} />
      </mesh>
      <mesh position={[0, BOARD.y, 0.12]}>
        <planeGeometry args={[BOARD.width, BOARD.height]} />
        {/* 해질녘에도 읽히게 살짝 스스로 빛난다 */}
        <meshStandardMaterial
          map={map}
          emissiveMap={map}
          emissive="#ffffff"
          emissiveIntensity={0.3}
          roughness={0.7}
        />
      </mesh>
    </group>
  )
}

/**
 * 입장 인트로: 터널에서 차로 달려 나와 환영 표지판 밑을 지나 시작 자리에 내린다.
 * 아무 키나 클릭으로 건너뛴다. ?at= 로 자리를 정해 들어오면(법원에서 나올 때 포함) 틀지 않는다.
 */
export function Intro({
  from,
  sign,
  span = 13,
  to,
}: {
  /** 출발: 터널 속 찻길 위 (x, z) */
  from: [number, number]
  /** 표지판이 서는 찻길 가운데 (x, z) */
  sign: [number, number]
  /** 표지판 기둥 사이 거리 */
  span?: number
  /** 도착: 플레이어 시작 자리 (발 x·y·z, yaw) */
  to: [number, number, number, number]
}) {
  const camera = useThree((s) => s.camera)
  const skip = startedAt || matchMedia('(prefers-reduced-motion: reduce)').matches
  // 1이면 끝
  const t = useRef(skip ? 1 : 0)

  useEffect(() => {
    if (t.current >= 1) return
    input.frozen = true
    const end = () => {
      if (t.current < 1) t.current = 0.9999
    }
    window.addEventListener('keydown', end)
    window.addEventListener('pointerdown', end)
    return () => {
      input.frozen = false
      window.removeEventListener('keydown', end)
      window.removeEventListener('pointerdown', end)
    }
  }, [])

  useFrame((_, delta) => {
    if (t.current >= 1) return
    t.current = Math.min(1, t.current + Math.min(delta, 0.1) / INTRO_SECONDS)
    const p = introPose(t.current, from, to)
    camera.position.set(p.x, p.y, p.z)
    camera.rotation.set(0, p.yaw, 0)
    if (t.current >= 1) {
      input.frozen = false
      // 차에서 내린 뒤에 투어 맵이 뜬다 (TourMap 이 듣는다)
      window.dispatchEvent(new Event(INTRO_DONE))
    }
  })

  return <WelcomeSign at={sign} yaw={headingYaw(to[0] - from[0], 0)} span={span} />
}
