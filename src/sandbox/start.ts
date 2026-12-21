type Start = [number, number, number, number]

// 주소의 ?at 은 한 번만 읽고 지운다. 건물에서 나온 뒤 새로고침하면 처음 자리(인트로)부터 시작한다
const url = new URL(location.href)
const AT = url.searchParams.get('at')?.split(',').map(Number)
if (AT) {
  url.searchParams.delete('at')
  history.replaceState(null, '', url)
}

/** 이번 진입이 ?at 으로 자리를 정해 들어온 것인가. 그러면 인트로를 건너뛴다 */
export const startedAt = AT !== undefined

/** 샌드박스 시작 위치. ?at=x,z,yaw(도) 로 바꿔 같은 자리에서 스크린샷을 비교한다. */
export function startFrom(fallback: Start): Start {
  const at = AT ?? []
  const [x, z, yaw = 0] = at
  if (x === undefined || z === undefined || at.some(Number.isNaN)) return fallback
  return [x, fallback[1], z, (yaw * Math.PI) / 180]
}
