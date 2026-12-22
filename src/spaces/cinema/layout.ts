import type { DoorSpot } from '../Door'

/**
 * 상영관의 자리들 (three 좌표). scripts/bake/cinema.py 와 같아야 한다 (Blender (x, y, z) → (x, z, -y)).
 */
type Vec3 = [number, number, number]

/** 스크린: 가운데와 크기(16:9). 구운 빈 막 바로 앞에 영상이 선다 */
export const SCREEN = { center: [0, 3.825, -9.53] as Vec3, width: 8.8, height: 4.95 }
/** 앉은 눈. 가운데 블록 한가운데 자리, 뒤에서 둘째 줄. 객석이 계단식이라 바닥이 0.78m 높다 */
export const SEAT_EYE: Vec3 = [0, 1.98, 6.25]
/** 스크린이 화면 폭에서 차지하는 비율. 객석 가운데 뒤쪽에 앉아 앞줄들 너머로 보는 크기다 (사용자 요청, 앞서는 60%) */
export const SCREEN_FILL = 0.46
/** 스크린 위 끝과 화면 위 끝 사이 여백 (화면 높이 대비). 아래로 앞줄 의자가 보이게 스크린을 위로 붙인다 */
export const TOP_MARGIN = 0.1
/** 입장하고 예고편이 시작되기까지 (초) */
export const TRAILER_DELAY = 2

/**
 * 광장에서 영화관으로 들어가는 문 앞 자리. scripts/bake/cinema_front.py 의 오른쪽 문에서 2.5m 앞이다.
 * yaw(도)는 문을 등지고 나왔을 때 보는 방향: 90 = 서쪽
 */
export const CINEMA_DOORS: Record<string, DoorSpot> = {
  plaza: { x: 19.5, z: -12.3, yaw: 90 },
  'plaza-ref': { x: 9.5, z: 27.5, yaw: 90 },
}
