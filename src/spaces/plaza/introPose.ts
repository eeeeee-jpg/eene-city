import { EYE_HEIGHT } from '../../core/player/input'

/** 입장 인트로 길이(초). 5초를 넘기지 않는다 */
export const INTRO_SECONDS = 4.5
/** 인트로가 끝나 차에서 내렸을 때 window 에 쏘는 이벤트 이름 */
export const INTRO_DONE = 'intro-done'
/** 차에 앉은 눈높이 */
const SEAT_HEIGHT = 1.15

const smooth = (a: number, b: number, t: number) => {
  const k = Math.max(0, Math.min(1, (t - a) / (b - a)))
  return k * k * (3 - 2 * k)
}

/** (dx, dz)로 달릴 때의 yaw. 카메라는 -z가 앞이다 */
export const headingYaw = (dx: number, dz: number) => Math.atan2(-dx, -dz)

/**
 * 인트로 t(0~1)에서의 카메라. 터널 속(from)에서 차로 달려 나와 속도를 줄이고,
 * 끝에서 시작 자리(to: 발 x·y·z, yaw)로 내려선다.
 */
export function introPose(
  t: number,
  from: readonly [number, number],
  to: readonly [number, number, number, number],
) {
  // 빠르게 달리다 선다
  const p = 1 - (1 - t) ** 2.5
  const drive = headingYaw(to[0] - from[0], 0)
  // 가까운 쪽으로 돈다
  const turn = Math.atan2(Math.sin(to[3] - drive), Math.cos(to[3] - drive))
  const out = smooth(0.7, 1, t)
  return {
    x: from[0] + (to[0] - from[0]) * p,
    y: to[1] + SEAT_HEIGHT + (EYE_HEIGHT - SEAT_HEIGHT) * out,
    // 찻길을 따라오다 끝에서 내릴 자리로 붙는다
    z: from[1] + (to[2] - from[1]) * smooth(0.6, 1, t),
    yaw: drive + turn * out,
  }
}
