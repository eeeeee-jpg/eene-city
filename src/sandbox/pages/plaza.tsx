import { Stage } from '../../core/Stage'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import plaza, { PLAZA_START } from '../../spaces/plaza'
import { Alien } from '../../spaces/plaza/Alien'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'

/** ?sandbox=plaza — 광장 그레이박스를 1인칭으로 돌아본다. */
export default function PlazaSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(PLAZA_START)}>
        <plaza.Scene />
        <Alien />
        <CourtDoor from="plaza" />
      </Stage>
      <CaseHud />
    </div>
  )
}
