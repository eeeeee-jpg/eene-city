import { Stage } from '../../core/Stage'
import { NOON_REF } from '../../data/environment'
import { CinemaDoor } from '../../spaces/cinema/CinemaDoor'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import { Alien } from '../../spaces/plaza/Alien'
import { Intro } from '../../spaces/plaza/EntryIntro'
import { SkyPeel } from '../../spaces/plaza/SkyPeel'
import { StreetLink } from '../../spaces/plaza/StreetLink'
import { PlazaScene } from '../../spaces/plaza/PlazaScene'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'
import { vendingBlock } from '../../spaces/vending/layout'
import { VendingHud } from '../../spaces/vending/VendingHud'
import { VendingProp } from '../../spaces/vending/VendingProp'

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
 * 대로, 미술관 앞, 해안 산책로만 걷는다 (three 좌표).
 * 그 밖은 옹벽과 언덕이다 (scripts/bake/enclose_run.py 의 plaza-ref 평지와 맞춘다)
 */
// 동서로는 터널 입구 8m 앞에서 멈춘다. 바로 앞까지 가면 막힌 상자인 게 보인다
const BOUNDS = { minX: -28, maxX: 28, minZ: -27.6, maxZ: 59.6 }
const BLOCKS = [
  { minX: -36, maxX: -12, minZ: -22.9, maxZ: 40 }, // 대로 서쪽 블록
  { minX: 12, maxX: 36, minZ: -22.9, maxZ: 36 }, // 대로 동쪽 블록 (영화관 남쪽 턱은 없앴다)
  { minX: 33, maxX: 36, minZ: 36, maxZ: 40 }, // 터널 옆 언덕
  { minX: -3.4, maxX: 3.4, minZ: -20.4, maxZ: -13.6 }, // 미술관 앞 분수대
  { minX: 10.9, maxX: 11.5, minZ: 36.9, maxZ: 38.1 }, // OFFDOT 광고판 (영화관 포스터 옆)
  { minX: -9.7, maxX: -8.7, minZ: -3.7, maxZ: 9.7 }, // 노인정 공사장 비계. 차양 밑으로는 지나간다
  { minX: -36, maxX: -18.3, minZ: -28, maxZ: -22.9 }, // 미술관 양옆
  { minX: 18.3, maxX: 36, minZ: -28, maxZ: -22.9 },
  // 법원 현관 기둥 여섯 (scripts/bake/plazaref_court.py 의 COLS)
  ...[-7.2, -4.4, -1.5, 1.5, 4.4, 7.2].map((x) => ({
    minX: x - 0.5,
    maxX: x + 0.5,
    minZ: -24.9,
    maxZ: -23.9,
  })),
  vendingBlock('plaza-ref'),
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
        {/* 서쪽 터널에서 해안도로로 나와 산책로에 내린다 */}
        <Intro from={[-48, 47]} sign={[-31, 46]} to={START} />
        <CourtDoor from="plaza-ref" />
        <CinemaDoor from="plaza-ref" />
        {/* 산책로에 내리면 길 건너 대로 입구 왼쪽에 보인다 */}
        <VendingProp from="plaza-ref" baked />
        <SkyPeel />
        <StreetLink id="gamss" at={[-8, 57]} />
      </Stage>
      <CaseHud />
      <VendingHud city />
    </div>
  )
}
