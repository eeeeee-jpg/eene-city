import { Stage } from '../../core/Stage'
import { NOON_REF } from '../../data/environment'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import { Alien } from '../../spaces/plaza/Alien'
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

/**
 * 대로, 원형 교차로, 미술관 앞, 해안 산책로만 걷는다 (three 좌표).
 * 그 밖은 옹벽과 언덕이다 (scripts/bake/enclose_run.py 의 plaza-ref 평지와 맞춘다)
 */
// 동서로는 터널 입구 8m 앞에서 멈춘다. 바로 앞까지 가면 막힌 상자인 게 보인다
const BOUNDS = { minX: -28, maxX: 28, minZ: -57.6, maxZ: 59.6 }
const BLOCKS = [
  { minX: -36, maxX: -12, minZ: -30, maxZ: 40 }, // 대로 서쪽 블록
  { minX: 12, maxX: 36, minZ: -30, maxZ: 40 }, // 대로 동쪽 블록
  { minX: -36, maxX: -18.3, minZ: -58, maxZ: -52 }, // 미술관 양옆
  { minX: 18.3, maxX: 36, minZ: -58, maxZ: -52 },
]

export default function PlazaRefSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(START)}>
        <PlazaScene
          url="/models/plaza-ref/plaza-ref.glb"
          lightmap="/models/plaza-ref/plaza-ref_lightmap.ktx2"
          bounds={BOUNDS}
          blocks={BLOCKS}
        />
        <Alien />
        <CourtDoor from="plaza-ref" />
      </Stage>
      <CaseHud />
    </div>
  )
}
