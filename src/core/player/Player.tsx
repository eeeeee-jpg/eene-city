import { useFrame, useThree } from '@react-three/fiber'
import { useEffect } from 'react'
import { colliders, resolve } from './collision'
import { EYE_HEIGHT, input, PITCH_LIMIT, step, TURN_SPEED } from './input'

const MOUSE_SENSITIVITY = 0.0022

// [앞뒤, A/D 좌우, 화살표 좌우]
const KEYS: Record<string, [number, number, number]> = {
  KeyW: [1, 0, 0],
  ArrowUp: [1, 0, 0],
  KeyS: [-1, 0, 0],
  ArrowDown: [-1, 0, 0],
  KeyA: [0, -1, 0],
  KeyD: [0, 1, 0],
  ArrowLeft: [0, 0, -1],
  ArrowRight: [0, 0, 1],
}

/**
 * 1인칭 플레이어. 데스크톱은 WASD + 마우스(캔버스 클릭하면 포인터 잠금).
 * 좌우 화살표는 늘 몸을 돌린다. A/D는 마우스로 보는 중(포인터 잠금)에만 게걸음이고,
 * 아니면 역시 몸을 돌린다. 마우스 없이 키보드만 써도 방향을 바꿀 수 있어야 해서다.
 * 모바일은 TouchControls가 같은 input에 쓴다.
 * 충돌은 공간이 채운 colliders(바닥 평면 사각형)로 막는다. 높이는 시작 높이로 고정
 */
export function Player({
  start = [0, 0, 8],
}: {
  /** 발 위치와 처음 바라보는 방향(yaw) */
  start?: [number, number, number, number?]
}) {
  const camera = useThree((s) => s.camera)
  const canvas = useThree((s) => s.gl.domElement)

  const [sx, sy, sz, yaw = 0] = start
  // 배열이 아니라 숫자로 비교한다. 부모가 다시 그려질 때마다 시작점으로 튀지 않게
  useEffect(() => {
    camera.rotation.order = 'YXZ'
    camera.position.set(sx, sy + EYE_HEIGHT, sz)
    camera.rotation.set(0, yaw, 0)
  }, [camera, sx, sy, sz, yaw])

  useEffect(() => {
    const held = new Set<string>()
    const sync = () => {
      let y = 0
      let side = 0
      let turn = 0
      for (const code of held) {
        y += KEYS[code]![0]
        side += KEYS[code]![1]
        turn += KEYS[code]![2]
      }
      input.move.y = Math.sign(y)
      input.keys.side = Math.sign(side)
      input.keys.turn = Math.sign(turn)
    }
    const down = (e: KeyboardEvent) => {
      if (!(e.code in KEYS)) return
      held.add(e.code)
      sync()
    }
    const up = (e: KeyboardEvent) => {
      held.delete(e.code)
      sync()
    }
    // 창을 벗어나면 keyup이 안 와서 계속 걷는다
    const clear = () => {
      held.clear()
      sync()
    }
    const lock = (e: PointerEvent) => {
      if (e.pointerType === 'mouse' && !input.frozen) void canvas.requestPointerLock()
    }
    const look = (e: MouseEvent) => {
      if (document.pointerLockElement !== canvas) return
      input.look.yaw -= e.movementX * MOUSE_SENSITIVITY
      input.look.pitch -= e.movementY * MOUSE_SENSITIVITY
    }
    window.addEventListener('keydown', down)
    window.addEventListener('keyup', up)
    window.addEventListener('blur', clear)
    canvas.addEventListener('pointerdown', lock)
    document.addEventListener('mousemove', look)
    return () => {
      window.removeEventListener('keydown', down)
      window.removeEventListener('keyup', up)
      window.removeEventListener('blur', clear)
      canvas.removeEventListener('pointerdown', lock)
      document.removeEventListener('mousemove', look)
      clear()
    }
  }, [canvas])

  useFrame((_, delta) => {
    // 탭이 백그라운드였다 돌아오면 delta가 커져 순간이동한다
    const dt = Math.min(delta, 0.1)
    if (input.frozen) {
      input.look.yaw = 0
      input.look.pitch = 0
      return
    }
    const locked = document.pointerLockElement === canvas
    const { side, turn } = input.keys
    const turning = Math.sign(turn + (locked ? 0 : side))
    camera.rotation.y += input.look.yaw - turning * TURN_SPEED * dt
    camera.rotation.x = Math.max(
      -PITCH_LIMIT,
      Math.min(PITCH_LIMIT, camera.rotation.x + input.look.pitch),
    )
    input.look.yaw = 0
    input.look.pitch = 0
    const next = resolve(
      ...xz(
        step(
          camera.position,
          camera.rotation.y,
          { x: input.move.x + (locked ? side : 0), y: input.move.y },
          dt,
        ),
      ),
      colliders,
    )
    camera.position.x = next.x
    camera.position.z = next.z
  })

  return null
}

const xz = (p: { x: number; z: number }) => [p.x, p.z] as const
