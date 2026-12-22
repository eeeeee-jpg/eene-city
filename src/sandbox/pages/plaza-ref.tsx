import { Stage } from '../../core/Stage'
import { NOON_REF } from '../../data/environment'
import { CinemaDoor } from '../../spaces/cinema/CinemaDoor'
import { CourtDoor } from '../../spaces/court/CourtDoor'
import { Alien } from '../../spaces/plaza/Alien'
import { Beacon } from '../../spaces/plaza/Beacon'
import { BlueScreen } from '../../spaces/plaza/BlueScreen'
import { Intro } from '../../spaces/plaza/EntryIntro'
import { FountainFall } from '../../spaces/plaza/FountainFall'
import { StreetLink } from '../../spaces/plaza/StreetLink'
import { PlazaScene } from '../../spaces/plaza/PlazaScene'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'
import { TourMap } from '../../ui/hud/TourMap'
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
  // 대로 서쪽 블록. 카페 남쪽 벽(z 32)까지만 막는다: 그 앞 인도에 자판기와 광고판이 있어 걸어 들어간다
  { minX: -36, maxX: -12, minZ: -22.9, maxZ: 32 },
  { minX: 12, maxX: 36, minZ: -22.9, maxZ: 36 }, // 대로 동쪽 블록 (영화관 남쪽 턱은 없앴다)
  { minX: 33, maxX: 36, minZ: 36, maxZ: 40 }, // 터널 옆 언덕
  { minX: -3.4, maxX: 3.4, minZ: -20.4, maxZ: -13.6 }, // 미술관 앞 분수대
  { minX: -21.3, maxX: -18.7, minZ: 36.2, maxZ: 36.8 }, // OFFDOT 광고판 (자판기 서쪽 옆)
  { minX: 12, maxX: 32, minZ: 36, maxZ: 37.1 }, // 전광판 (영화관 남쪽 옆벽 전체)
  { minX: 11, maxX: 12, minZ: 34, maxZ: 34.6 }, // 감쓰
  { minX: -9.7, maxX: -8.7, minZ: -3.7, maxZ: 9.7 }, // 노인정 공사장 비계. 차양 밑으로는 지나간다
  { minX: -36, maxX: -18.3, minZ: -28, maxZ: -22.9 }, // 미술관 양옆
  { minX: 18.3, maxX: 36, minZ: -28, maxZ: -22.9 },
  // 법원 현관 기둥 여섯 (scripts/bake/plazaref_court.py 의 COLS)
  ...[-7.2, -4.4, 4.4, 7.2].map((x) => ({
    minX: x - 0.7,
    maxX: x + 0.7,
    minZ: -25.1,
    maxZ: -23.7,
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
        {/* 매표소 북쪽 문. 문이 둘인데 안내는 남쪽 문에만 떴다 */}
        <CinemaDoor from="plaza-ref" z={22.5} />
        {/* 산책로에 내리면 길 건너 대로 입구 왼쪽에 보인다 */}
        <VendingProp from="plaza-ref" baked />
        <FountainFall at={[0, -17]} />
        {/* 열 수 있는 자리: 전체가 보이는 거리에서 바라보면 실루엣이 깜빡이고 간판이 켜진다. 상자와 이름은 scripts/bake 와 같아야 한다 */}
        {/* 법원은 너무 커서 들어가는 문만 빛낸다 (scripts/bake/plazaref_court.py 의 문) */}
        <Beacon box={[-1.1, 0.5, -28, 1.1, 3.55, -27.55]} far={24} />
        <Beacon
          box={[8.9, 0.2, 14, 32, 8.5, 36]}
          parts={/^(bld_cinema_roof|cinema_front|front_bld_cinema|billboard_)/}
          lights={/^cin_sign_white$/}
        />
        <Beacon
          box={[-30, 0.2, 14, -9.8, 8.1, 32]}
          parts={
            /^(bld_cafe|front_bld_cafe|det_cafe|sb_|glass_bld_cafe|win_bld_cafe|room_bld_cafe)/
          }
          signs={['sb_logo', 'sb_sign']}
          front={[1, 0]}
        />
        <Beacon box={[-16.7, 0.15, 35.75, -14.1, 4.55, 37.25]} parts={/^vend_/} />
        <Beacon
          box={[-21.3, 0.2, 36.2, -18.7, 5.5, 36.8]}
          parts={/^ad_offdot/}
          signs={['ad_offdot_dot_1', 'ad_offdot_dot_-1']}
        />
        {/* 링크는 src/data/portfolio.ts 의 links 에 넣으면 켜진다 */}
        <StreetLink
          id="offdot"
          at={[-20, 36.8]}
          radius={4}
          box={[-21.3, 0.2, 36.2, -18.7, 5.5, 36.8]}
        />
        {/* 감쓰: 영화관 앞벽, COMING SOON 포스터 오른쪽 (scripts/bake/gamss.py 의 AT) */}
        <Beacon box={[11, 0.15, 34, 11.6, 1.45, 34.6]} parts={/^gamss/} />
        <StreetLink id="gamss" at={[11.3, 34.3]} radius={3.5} />
        {/* 전광판은 팻말 대신 화면이 준비 중을 알린다 */}
        <BlueScreen at={[22, 4.2, 37.12]} size={[19.14, 7.4]} />
        {/* 미술관 문 앞. 작업물이 아직 없어 준비 중으로 뜬다 */}
        <StreetLink
          id="godok"
          at={[11.9, -5.5]}
          radius={6}
          sign={[11.85, 2, -5.5, -Math.PI / 2]}
        />
        {/* 카페 문 앞: 들어가지 않고 프로젝트만 연다. 노인정은 준비 중 */}
        <StreetLink
          id="starbucks-ux"
          at={[-12, 23]}
          radius={8}
          sign={[-9.7, 2.7, 23, Math.PI / 2]}
          box={[-12.2, 0.2, 14.5, -9.8, 8.1, 31.5]}
        />
        {/* 가상 회사(KIM & FUTURE GLOBAL): 들어가지 않고 Sign 케이스를 연다 */}
        <StreetLink
          id="no-such-company"
          at={[-12, -15]}
          radius={8}
          sign={[-9.7, 2.7, -15, Math.PI / 2]}
          box={[-12.2, 0.2, -22, -9.8, 8.1, -8]}
        />
        <StreetLink
          id="senior-club"
          at={[-12, 3]}
          radius={7}
          sign={[-8.6, 2.2, 3, Math.PI / 2]}
        />
        <StreetLink
          id="detour"
          at={[27, 46]}
          radius={7}
          sign={[25.9, 2.4, 46, -Math.PI / 2]}
        />
      </Stage>
      <CaseHud />
      <TourMap />
      <VendingHud city />
    </div>
  )
}
