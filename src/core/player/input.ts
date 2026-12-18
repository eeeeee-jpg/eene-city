/**
 * 플레이어 입력. 키보드·마우스·터치가 여기에 쓰고 Player가 매 프레임 읽는다.
 * 프레임마다 바뀌는 값이라 React 상태가 아니라 평범한 객체로 둔다.
 */
export const input = {
  /** 이동. x 오른쪽, y 앞. 길이 1 이하 */
  move: { x: 0, y: 0 },
  /** 이번 프레임까지 쌓인 시점 회전(라디안). Player가 읽고 0으로 비운다 */
  look: { yaw: 0, pitch: 0 },
  /** 키보드 좌우. side는 A/D, turn은 화살표. -1 왼쪽, 1 오른쪽 */
  keys: { side: 0, turn: 0 },
  /** 공간이 카메라를 직접 잡는 동안 true (법정에 앉아 있을 때). Player는 움직이지 않는다 */
  frozen: false,
}

export const TURN_SPEED = 1.8 // rad/s. 키보드로 돌 때
export const WALK_SPEED = 6 // m/s. 걷는 속도(3)는 도시를 돌기에 느려서 2배로 올렸다
export const EYE_HEIGHT = 1.65
export const PITCH_LIMIT = (85 * Math.PI) / 180

/** 조이스틱 끌기 거리를 반지름 안의 -1~1 벡터로. 화면 좌표라 y는 위가 앞이 되게 뒤집는다 */
export function stickVector(dx: number, dy: number, radius: number) {
  const len = Math.hypot(dx, dy)
  const k = len > radius ? 1 / len : 1 / radius
  return { x: dx * k, y: -dy * k }
}

/** yaw 방향 기준으로 이동한 다음 위치(x, z). three 카메라는 -z가 앞이다 */
export function step(
  pos: { x: number; z: number },
  yaw: number,
  move: { x: number; y: number },
  dt: number,
  speed = WALK_SPEED,
) {
  const len = Math.hypot(move.x, move.y)
  if (len === 0) return { x: pos.x, z: pos.z }
  // 대각선이 더 빠르지 않게 길이를 1로 묶는다
  const s = (speed * dt) / Math.max(len, 1)
  const sin = Math.sin(yaw)
  const cos = Math.cos(yaw)
  return {
    x: pos.x + (move.x * cos - move.y * sin) * s,
    z: pos.z + (-move.x * sin - move.y * cos) * s,
  }
}
