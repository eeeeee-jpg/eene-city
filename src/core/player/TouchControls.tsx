import { useRef, useState, type PointerEvent } from 'react'
import { input, stickVector } from './input'

const STICK_RADIUS = 50 // px
const TOUCH_SENSITIVITY = 0.005
/** 이보다 짧고 덜 움직인 누름은 탭으로 본다 */
const TAP_MS = 350
const TAP_PX = 10

/**
 * 탭을 조작판 아래의 것에 넘긴다. 조작판이 화면을 덮고 있어 그냥 두면 안내 단추도, 건물도, 자판기 초콜릿도 눌리지 않는다.
 * 단추면 누르고, 3D 화면이면 같은 자리에 누름·뗌·클릭을 다시 보낸다
 */
function passTap(pad: HTMLElement, x: number, y: number) {
  pad.style.pointerEvents = 'none'
  const under = document.elementFromPoint(x, y)
  pad.style.pointerEvents = ''
  if (!(under instanceof HTMLElement)) return
  if (!(under instanceof HTMLCanvasElement)) return under.click()
  const at = {
    bubbles: true,
    cancelable: true,
    clientX: x,
    clientY: y,
    pointerId: 1,
    pointerType: 'touch',
    isPrimary: true,
    button: 0,
  }
  under.dispatchEvent(new PointerEvent('pointerdown', { ...at, buttons: 1 }))
  under.dispatchEvent(new PointerEvent('pointerup', at))
  under.dispatchEvent(new MouseEvent('click', at))
}

/**
 * 모바일 조작. 화면 왼쪽 절반을 누르면 그 자리에 조이스틱이 생기고,
 * 오른쪽 절반을 끌면 시점이 돈다. 손가락 두 개를 동시에 쓸 수 있다.
 * 짧게 톡 누르면 그 자리의 단추나 건물을 누른 것으로 넘긴다.
 */
export function TouchControls() {
  const stickId = useRef<number | null>(null)
  const lookId = useRef<number | null>(null)
  const origin = useRef({ x: 0, y: 0 })
  const last = useRef({ x: 0, y: 0 })
  const taps = useRef(new Map<number, { x: number; y: number; t: number }>())
  const [stick, setStick] = useState<{
    x: number
    y: number
    dx: number
    dy: number
  } | null>(null)

  const down = (e: PointerEvent<HTMLDivElement>) => {
    if (e.pointerType === 'mouse') return
    taps.current.set(e.pointerId, { x: e.clientX, y: e.clientY, t: e.timeStamp })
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
    const tap = taps.current.get(e.pointerId)
    taps.current.delete(e.pointerId)
    if (
      tap &&
      e.type === 'pointerup' &&
      e.timeStamp - tap.t < TAP_MS &&
      Math.hypot(e.clientX - tap.x, e.clientY - tap.y) < TAP_PX
    )
      passTap(e.currentTarget, e.clientX, e.clientY)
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
