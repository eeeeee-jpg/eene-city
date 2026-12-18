import { Stage } from '../../core/Stage'
import { NOON_REF } from '../../data/environment'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import { PlazaScene } from '../../spaces/plaza/PlazaScene'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'

/**
 * ?sandbox=plaza-ref — 레퍼런스 이미지(미드센추리 레트로, 야자수 대로, 산)로 세운
 * 비교용 광장 안. scripts/bake/plazaref_graybox.py 로 만든다.
 * 레퍼런스가 전부 맑은 한낮이라 기본 시간대를 한낮으로 연다. ?time=dusk 로 바꿔 볼 수 있다.
 */
if (!new URLSearchParams(location.search).has('time')) {
  useEnvironmentStore.setState({ env: NOON_REF })
}

/** 해안 산책로에서 북쪽 대로와 산을 본다 (three 좌표, 발 기준) */
const START: [number, number, number, number] = [-6, 0.15, 55, 0]

export default function PlazaRefSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(START)}>
        <PlazaScene
          url="/models/plaza-ref/plaza-ref.glb"
          lightmap="/models/plaza-ref/plaza-ref_lightmap.ktx2"
        />
        <CourtDoor from="plaza-ref" />
      </Stage>
      <CaseHud />
    </div>
  )
}
