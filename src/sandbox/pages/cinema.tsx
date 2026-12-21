import { Stage } from '../../core/Stage'
import { INDOOR } from '../../data/environment'
import cinema from '../../spaces/cinema'
import { CinemaHud } from '../../spaces/cinema/CinemaHud'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'

/**
 * ?sandbox=cinema — 영화관 상영관. 자리에 앉아 스크린을 본다.
 * ?from=plaza-ref 처럼 들어온 광장을 주면 나갈 때 그 광장의 영화관 문 앞으로 돌아간다.
 */
useEnvironmentStore.setState({ env: INDOOR })

export default function CinemaSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage>
        <cinema.Scene />
      </Stage>
      <CinemaHud />
      <CaseHud />
    </div>
  )
}
