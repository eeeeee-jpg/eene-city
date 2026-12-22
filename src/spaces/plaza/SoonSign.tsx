import { useFrame } from '@react-three/fiber'
import { useMemo, useRef } from 'react'
import { CanvasTexture, SRGBColorSpace, type Group } from 'three'
import { PENDING_SIGN } from '../../data/spaces'

/** 팻말 크기 (m) 와 매단 끈 길이 */
const W = 1.5
const H = 0.84
const CORD = 0.35

/**
 * 준비 중 팻말 (text 를 주면 다른 글). 끈에 매달려 늘 걸려 있고, sway 가 켜지면(가까이 오면) 살짝 흔들린다.
 * 색과 글꼴은 tokens.css 의 --sign-*, --font-* 를 읽어 캔버스에 그린다
 */
export function SoonSign({
  pose,
  sway,
  text = PENDING_SIGN,
}: {
  pose: [number, number, number, number]
  sway: boolean
  text?: { small: string; big: string }
}) {
  const map = useMemo(() => draw(text), [text])
  const swing = useRef<Group>(null)

  useFrame(({ clock }, dt) => {
    const g = swing.current
    if (!g) return
    const want = sway ? Math.sin(clock.elapsedTime * 1.6) * 0.05 : 0
    g.rotation.z += (want - g.rotation.z) * Math.min(1, dt * 4)
  })

  return (
    // 끈을 건 못이 회전축이다
    <group position={[pose[0], pose[1] + H / 2 + CORD, pose[2]]} rotation-y={pose[3]}>
      <group ref={swing}>
        <mesh position-y={-CORD / 2}>
          <boxGeometry args={[0.015, CORD, 0.015]} />
          <meshBasicMaterial color={token('--sign-rivet')} />
        </mesh>
        <mesh position-y={-CORD - H / 2}>
          <planeGeometry args={[W, H]} />
          <meshBasicMaterial map={map} transparent />
        </mesh>
      </group>
    </group>
  )
}

const token = (name: string) =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim()

function draw(text: { small: string; big: string }) {
  const w = 750
  const h = 420
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  const g = c.getContext('2d')!
  g.fillStyle = token('--sign-paper')
  g.beginPath()
  g.roundRect(0, 0, w, h, 14)
  g.fill()
  g.fillStyle = token('--sign-rivet')
  const rivets: [number, number][] = [
    [22, 22],
    [w - 22, 22],
    [22, h - 22],
    [w - 22, h - 22],
  ]
  for (const [x, y] of rivets) {
    g.beginPath()
    g.arc(x, y, 7, 0, Math.PI * 2)
    g.fill()
  }
  g.strokeStyle = token('--sign-red')
  g.lineWidth = 9
  g.beginPath()
  g.roundRect(26, 26, w - 52, h - 52, 34)
  g.stroke()
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  g.fillStyle = token('--sign-blue')
  g.font = `92px ${token('--font-script')}`
  g.fillText(text.small, w / 2, 140)
  g.fillStyle = token('--sign-red')
  g.font = `italic 128px ${token('--font-poster')}`
  g.fillText(text.big, w / 2, 272, w - 110)
  const t = new CanvasTexture(c)
  t.colorSpace = SRGBColorSpace
  t.anisotropy = 8
  return t
}
