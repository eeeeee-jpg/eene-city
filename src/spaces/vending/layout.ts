/**
 * 자판기 자리. three 좌표(x, y, z). scripts/bake/vending.py 와 같아야 한다 (Blender (x, y, z) → 웹 (x, z, -y)).
 * 자판기 앞면이 z=0 이고 +z 쪽에서 본다.
 */
export const MACHINE = { width: 1.28, height: 2.2 }
/** 초콜릿 한 개: 폭, 높이, 두께 */
export const BAR = { w: 0.17, h: 0.3, d: 0.02 }
/** 선반 높이(위에서 아래로)와 층마다 놓는 수 */
export const ROWS = [1.47, 1.1, 0.73]
export const PER_ROW = [3, 3, 3]
/** 초콜릿 간격, 유리 뒤 깊이 */
export const SLOT = { gap: 0.205, z: -0.14 }
/** 유리창: 가운데와 크기 */
export const WINDOW = { x: -0.1925, y: 1.28, w: 0.65, h: 1.16 }
export const DIAL: [number, number, number] = [0.3625, 0.93, 0.03]
/** 배출구 안: 초콜릿이 누워 떨어지는 자리 */
export const TRAY: [number, number, number] = [-0.19, 0.295, -0.1]
export const FOV = 30
/** 자판기가 화면에서 차지하는 비율 */
export const FILL = 0.88

/** i번째 초콜릿의 자리. 층마다 가운데로 모은다 */
export function slotOf(i: number): [number, number, number] {
  let row = 0
  while (i >= (PER_ROW[row] ?? Infinity)) i -= PER_ROW[row++] ?? 0
  const n = PER_ROW[row] ?? 1
  return [WINDOW.x + (i - (n - 1) / 2) * SLOT.gap, (ROWS[row] ?? 0) + BAR.h / 2, SLOT.z]
}

/** 길에 세운 자판기. at: 발밑(three 좌표), turn: 앞면이 +z 에서 돌아간 각(라디안), scale: 크기 배율(기본 1) */
export const VENDING_SPOTS: Record<
  string,
  { at: [number, number, number]; turn: number; scale?: number }
> = {
  // 차에서 내리면 왼쪽 앞, 광장 남쪽 끝
  plaza: { at: [-10, 0.15, 16.3], turn: -0.6 },
  // 카페 남쪽 옆벽 앞 인도, 가로등과 같은 줄(z 36.5). 벽에 붙이면 카페에 묻혀 눈에 안 띈다. 광고판 오른쪽이 자판기다. 2배로 키웠다
  'plaza-ref': { at: [-15.4, 0.15, 37.15], turn: 0, scale: 2 },
}
/** 자판기 앞에 서는 거리 */
const STAND = 2.5
const DEPTH = 0.7

/** 자판기 앞에 서는 자리와, 거기서 자판기까지의 방향. yaw(도)는 자판기를 보는 방향 */
export function vendingDoor(name: string) {
  const { at, turn } = VENDING_SPOTS[name] ?? VENDING_SPOTS.plaza!
  const front: [number, number] = [Math.sin(turn), Math.cos(turn)]
  return {
    spot: {
      x: at[0] + front[0] * STAND,
      z: at[2] + front[1] * STAND,
      yaw: (turn * 180) / Math.PI,
    },
    ahead: [-front[0] * STAND, -front[1] * STAND] as [number, number],
  }
}

/** 걸어서 뚫지 못하게 막는 네모. 돌려 세운 자판기를 감싸는 축 정렬 상자다 */
export function vendingBlock(name: string) {
  const { at, turn, scale = 1 } = VENDING_SPOTS[name] ?? VENDING_SPOTS.plaza!
  const half = (MACHINE.width / 2) * scale
  const depth = DEPTH * scale
  const xs: number[] = []
  const zs: number[] = []
  for (const [x, z] of [
    [-half, 0],
    [half, 0],
    [-half, -depth],
    [half, -depth],
  ] as const) {
    xs.push(at[0] + x * Math.cos(turn) + z * Math.sin(turn))
    zs.push(at[2] - x * Math.sin(turn) + z * Math.cos(turn))
  }
  return {
    minX: Math.min(...xs),
    maxX: Math.max(...xs),
    minZ: Math.min(...zs),
    maxZ: Math.max(...zs),
  }
}
