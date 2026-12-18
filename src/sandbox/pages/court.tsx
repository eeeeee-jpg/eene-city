import { Stage } from '../../core/Stage'
import { INDOOR } from '../../data/environment'
import court from '../../spaces/court'
import { COURT_START } from '../../spaces/court/layout'
import { TrialHud } from '../../spaces/court/TrialHud'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'

/**
 * ?sandbox=court — 법원 내부. 문 앞에서 시작해 배심원석에 앉으면 연애재판이 열린다.
 * ?from=plaza-ref 처럼 들어온 광장을 주면 나갈 때 그 광장의 법원 문 앞으로 돌아간다.
 */
useEnvironmentStore.setState({ env: INDOOR })

export default function CourtSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(COURT_START)}>
        <court.Scene />
      </Stage>
      <TrialHud />
      <CaseHud />
    </div>
  )
}
