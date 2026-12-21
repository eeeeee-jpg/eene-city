/**
 * 법정 자리. three 좌표(x, y, z). scripts/bake/court.py 와 같아야 한다 (Blender (x, y, z) → 웹 (x, z, -y)).
 * 재판장석이 북쪽(-z), 출입문이 남쪽(+z).
 */
export type Vec3 = [number, number, number]

/** 인물이 서거나 앉는 자리: 발(또는 그림 아랫변) 위치와 그림 높이(m) */
export interface Spot {
  at: Vec3
  height: number
}

export const JUDGE: Spot = { at: [0, 1.3, -9.1], height: 1.9 }
// 책상 자리(앉은 높이). 책상이 아랫몸을 가려 앉은 것처럼 보인다. 말할 때는 원작처럼 일어나 법정 가운데로 걸어 나온다
export const PROSECUTOR: Spot = { at: [-5.0, 0.3, -2.7], height: 1.6 }
export const DEFENDER: Spot = { at: [5.0, 0.3, -2.7], height: 1.6 }

/**
 * 배심원 여섯(원작의 j2~j7): 앞줄 셋, 뒷줄 셋. 뒷줄의 남은 한 자리가 방문자 자리다.
 * 원작처럼 앞사람의 뒷모습 너머로 법정을 본다. 앞줄 자리는 방문자가 법대와 검사·변호인을
 * 볼 때 머리가 가리지 않는 곳으로 잡았다
 */
export const JUROR_SPOTS: Spot[] = [
  { at: [-2.65, 0.45, 2.0], height: 1.0 },
  { at: [0.5, 0.45, 2.0], height: 1.0 },
  { at: [1.9, 0.45, 2.0], height: 1.0 },
  { at: [-2.6, 0.45, 4.4], height: 1.0 },
  { at: [0.87, 0.45, 4.4], height: 1.0 },
  { at: [2.6, 0.45, 4.4], height: 1.0 },
]
/** 원작의 배심원 옷 색 (나를 뺀 여섯) */
export const JUROR_COLORS = [
  '#a0522d',
  '#e8e2d0',
  '#c9a227',
  '#4a90d9',
  '#6aa84f',
  '#8e6bbf',
]

/** 방문자가 앉는 자리의 눈 위치. 앞줄 머리 사이로 법대가 보이게 조금 높다 */
export const SEAT_EYE: Vec3 = [-0.87, 1.5, 4.35]
/** 재판 중의 화각(도). 원작 무대(3:2) 안에 검사석과 변호인석이 다 들어오게 넓힌다 */
export const TRIAL_FOV = 62
/** 이 안에 서면 "앉기"가 뜬다 (뒷줄 왼쪽 옆 통로). 일어나면 여기에 선다 */
export const SEAT_REACH = { x: -4.7, z: 4.6, radius: 2.2 }
/** 문 앞. 이 안에 서면 "나가기"가 뜬다 */
export const EXIT_REACH = { x: 0, z: 10.2, radius: 1.6 }
/** 걸어 다닐 범위: 벽 안쪽. 문은 장식이라 충돌이 없어서 문 자리로 방 밖에 나가지 않게 막는다 */
export const COURT_BOUNDS = { minX: -8, maxX: 8, minZ: -11, maxZ: 11 }
/** 들어섰을 때 서는 자리와 방향 (발, yaw) */
export const COURT_START: [number, number, number, number] = [0, 0, 9.4, 0]

/** 원작의 인물 id → 3D 자리. 방문자가 j1(배심원 이창식)이라 j1은 그리지 않는다 */
export const SPOT_OF: Record<string, Spot> = {
  judge: JUDGE,
  prosecutor: PROSECUTOR,
  defender: DEFENDER,
  ...Object.fromEntries(JUROR_SPOTS.map((spot, i) => [`j${i + 2}`, spot])),
}

/** 아무도 말하지 않을 때 보는 곳 (법대) */
export const LOOK_AHEAD: Vec3 = [0, 1.9, -9.1]
/** 원작이 재판장 클로즈업으로 넘어갈 때 보는 곳과 화각(도) */
export const LOOK_JUDGE: Vec3 = [0, 2.0, -9.1]
export const CLOSEUP_FOV = 24
