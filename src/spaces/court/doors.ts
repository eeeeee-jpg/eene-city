/**
 * 광장에서 법원으로 들어가는 문 앞 자리. 샌드박스 이름별 (three 좌표, 발 x·z).
 * scripts/bake/plaza_layout.py, plazaref_fronts.py 의 bld_court 정면 가운데에서 2.5m 앞이다.
 * yaw(도)는 문을 등지고 나왔을 때 보는 방향: 90 = 서쪽
 */
export const COURT_DOORS: Record<
  string,
  { x: number; z: number; yaw: number; ahead?: [number, number] }
> = {
  plaza: { x: 19.5, z: 6.5, yaw: 90 },
  // 대로 끝(옛 미술관 자리)의 법원. 문은 북쪽에 있고 나오면 남쪽을 본다 (scripts/bake/plazaref_court.py)
  'plaza-ref': { x: 0, z: -22.5, yaw: 180, ahead: [0, -3] },
}
export const DOOR_RADIUS = 3

/**
 * shortcut: 공간을 바꿀 때 페이지를 새로 연다. 광장 모델(60MB)은 브라우저 캐시에서 다시 읽는다.
 * 전체 도시 셸(App)이 공간을 갈아 끼우게 되면 useCityStore.enter 로 바꾼다
 */
export function goTo(sandbox: string, params: Record<string, string> = {}) {
  location.search = new URLSearchParams({ sandbox, ...params }).toString()
}
