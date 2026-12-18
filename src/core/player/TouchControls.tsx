import { useRef, useState, type PointerEvent } from 'react'
import { input, stickVector } from './input'

const STICK_RADIUS = 50 // px
const TOUCH_SENSITIVITY = 0.005

/**
 * 모바일 조작. 화면 왼쪽 절반을 누르면 그 자리에 조이스틱이 생기고,
 * 오른쪽 절반을 끌면 시점이 돈다. 손가락 두 개를 동시에 쓸 수 있다.
 */
export function TouchControls() {
  const stickId = useRef<number | null>(null)
  const lookId = useRef<number | null>(null)
  const origin = useRef({ x: 0, y: 0 })
  const last = useRef({ x: 0, y: 0 })
  const [stick, setStick] = useState<{
    x: number
    y: number
    dx: number
    dy: number
  } | null>(null)

  const down = (e: PointerEvent<HTMLDivElement>) => {
    if (e.pointerType === 'mouse') return
    e.currentTarget.setPointerCapture(e.pointerId)
    if (e.clientX < window.innerWidth / 2 && stickId.current === null) {
      stickId.current = e.pointerId
      origin.current = { x: e.clientX, y: e.clientY }
      setStick({ x: e.clientX, y: e.clientY, dx: 0, dy: 0 })
    } else if (lookId.current === null) {
      lookId.current = e.pointerId
      last.current = { x: e.clientX, y: e.clientY }
    }
  }

  const move = (e: PointerEvent<HTMLDivElement>) => {
    if (e.pointerId === stickId.current) {
      const v = stickVector(
        e.clientX - origin.current.x,
        e.clientY - origin.current.y,
        STICK_RADIUS,
      )
      input.move.x = v.x
      input.move.y = v.y
      setStick({ ...origin.current, dx: v.x * STICK_RADIUS, dy: -v.y * STICK_RADIUS })
    } else if (e.pointerId === lookId.current) {
      input.look.yaw -= (e.clientX - last.current.x) * TOUCH_SENSITIVITY
      input.look.pitch -= (e.clientY - last.current.y) * TOUCH_SENSITIVITY
      last.current = { x: e.clientX, y: e.clientY }
    }
  }

  const up = (e: PointerEvent<HTMLDivElement>) => {
    if (e.pointerId === stickId.current) {
      stickId.current = null
      input.move.x = 0
      input.move.y = 0
      setStick(null)
    } else if (e.pointerId === lookId.current) {
      lookId.current = null
    }
  }

  return (
    <div
      className="touch-controls"
      onPointerDown={down}
      onPointerMove={move}
      onPointerUp={up}
      onPointerCancel={up}
    >
      {stick && (
        <div className="touch-stick" style={{ left: stick.x, top: stick.y }}>
          <div
            className="touch-stick__knob"
            style={{ transform: `translate(${stick.dx}px, ${stick.dy}px)` }}
          />
        </div>
      )}
    </div>
  )
}
