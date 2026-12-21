import { Stage } from '../../core/Stage'
import { CinemaDoor } from '../../spaces/cinema/CinemaDoor'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import plaza, { PLAZA_START } from '../../spaces/plaza'
import { Alien } from '../../spaces/plaza/Alien'
import { Intro } from '../../spaces/plaza/EntryIntro'
import { VendingHud } from '../../spaces/vending/VendingHud'
import { VendingProp } from '../../spaces/vending/VendingProp'
import { StreetLink } from '../../spaces/plaza/StreetLink'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'

/** ?sandbox=plaza — 광장 그레이박스를 1인칭으로 돌아본다. */
export default function PlazaSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(PLAZA_START)}>
        <plaza.Scene />
        <Alien />
        {/* 서쪽 터널에서 해안도로로 나와 택시 앞에 내린다 */}
        <Intro from={[-50, 24]} sign={[-36, 25]} to={PLAZA_START} />
        <CourtDoor from="plaza" />
        <CinemaDoor from="plaza" />
        {/* 차에서 내리면 왼쪽 앞, 광장 남쪽 끝에 보인다 */}
        <VendingProp from="plaza" />
        <StreetLink id="gamss" at={[21.5, -9.75]} />
      </Stage>
      <CaseHud />
      <VendingHud city />
    </div>
  )
}
