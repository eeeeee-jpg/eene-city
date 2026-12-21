import { useGLTF } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect } from 'react'
import { withKTX2 } from '../../core/loaders'
import { paintIn } from '../../core/materials/paint'
import { Stage } from '../../core/Stage'
import { NOON_REF } from '../../data/environment'
import plaza, { PLAZA_START } from '../../spaces/plaza'
import { PLAZA_MODEL } from '../../spaces/plaza/PlazaScene'
import { useEnvironmentStore } from '../../stores/environmentStore'
import { CaseHud } from '../../ui/hud/CaseHud'
import { startFrom } from '../start'

/**
 * ?sandbox=plaza-mix — 시험판. 광장 버전의 건물과 바닥에 레퍼런스 버전의 색과 빛(파스텔 칠, 맑은 한낮)을 입힌다.
 * shortcut: 빛을 다시 굽지 않았다(구운 간접광은 해질녘 그대로). 이 방향으로 가면 한낮으로 다시 굽는다
 */
useEnvironmentStore.setState({ env: NOON_REF })

/** 재질 이름 → 칠 색. 레퍼런스 버전의 분홍, 민트, 버터, 연보라 */
const PAINT = {
  modular_urban_apartments_facade_trim_01: '#f2a9bd',
  modular_urban_apartments_facade_trim_02: '#f6efe2',
  mat_plaster_pink: '#f4a6b8',
  mat_plaster_terra: '#b9a6e6',
  mat_plaster_ochre: '#f7dc8a',
  mat_plaster_cream: '#f6efe2',
  mat_plaster_mint: '#8fdcc6',
  mat_stone: '#f6efe2',
}

function Paint() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(PLAZA_MODEL, false, true, withKTX2(gl))
  useEffect(() => paintIn(scene, PAINT), [scene])
  return null
}

export default function PlazaMixSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={startFrom(PLAZA_START)}>
        <plaza.Scene />
        <Paint />
      </Stage>
      <CaseHud />
    </div>
  )
}
