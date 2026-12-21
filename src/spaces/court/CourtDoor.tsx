import { COURT_TEXT as T } from '../../data/spaces/court'
import { Door } from '../Door'
import { COURT_DOORS } from './doors'

/** 광장의 법원 문 앞. from: 지금 광장의 샌드박스 이름 */
export function CourtDoor({ from }: { from: string }) {
  const spot = COURT_DOORS[from]
  return <Door to="court" from={from} spot={spot} ahead={spot?.ahead} label={T.enter} />
}
