import { CINEMA_TEXT as T } from '../../data/spaces/cinema'
import { Door } from '../Door'
import { CINEMA_DOORS } from './layout'

/** 광장의 영화관 문 앞. from: 지금 광장의 샌드박스 이름. z: 문이 둘일 때 다른 문의 자리 */
export function CinemaDoor({ from, z }: { from: string; z?: number }) {
  const spot = CINEMA_DOORS[from]
  return (
    <Door
      to="cinema"
      from={from}
      spot={spot && z !== undefined ? { ...spot, z } : spot}
      label={T.enter}
    />
  )
}
