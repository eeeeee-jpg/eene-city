import { CINEMA_TEXT as T } from '../../data/spaces/cinema'
import { Door } from '../Door'
import { CINEMA_DOORS } from './layout'

/** 광장의 영화관 문 앞. from: 지금 광장의 샌드박스 이름 */
export function CinemaDoor({ from }: { from: string }) {
  return <Door to="cinema" from={from} spot={CINEMA_DOORS[from]} label={T.enter} />
}
