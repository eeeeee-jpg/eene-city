import { SPACE_TEXT } from '../../data/spaces'
import type { Space } from '../contract'
import { PLAZA_LIGHTMAP, PLAZA_MODEL, PlazaScene } from './PlazaScene'

const plaza: Space = {
  id: 'plaza',
  ...SPACE_TEXT.plaza,
  portfolio: null,
  assets: [PLAZA_MODEL, PLAZA_LIGHTMAP],
  Scene: PlazaScene,
}

export default plaza

/** 첫 장면: 해안도로 택시 옆, 동쪽을 본다. 왼쪽이 광장, 오른쪽이 바다 (three 좌표, 발 기준) */
export const PLAZA_START: [number, number, number, number] = [-25, 0, 20.7, -Math.PI / 2]
