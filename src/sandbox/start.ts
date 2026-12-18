type Start = [number, number, number, number]

/** 샌드박스 시작 위치. ?at=x,z,yaw(도) 로 바꿔 같은 자리에서 스크린샷을 비교한다. */
export function startFrom(fallback: Start): Start {
  const at = new URLSearchParams(location.search).get('at')?.split(',').map(Number) ?? []
  const [x, z, yaw = 0] = at
  if (x === undefined || z === undefined || at.some(Number.isNaN)) return fallback
  return [x, fallback[1], z, (yaw * Math.PI) / 180]
}
