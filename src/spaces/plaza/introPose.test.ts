import { expect, it } from 'vitest'
import { EYE_HEIGHT } from '../../core/player/input'
import { introPose } from './introPose'

it('인트로는 터널에서 동쪽을 보고 출발해 시작 자리에 선 눈높이로 끝난다', () => {
  const to = [-6, 0.15, 55, 0] as const
  const a = introPose(0, [-47, 46], to)
  expect([a.x, a.z, a.yaw]).toEqual([-47, 46, -Math.PI / 2])
  const b = introPose(1, [-47, 46], to)
  expect(b.x).toBeCloseTo(-6)
  expect(b.z).toBeCloseTo(55)
  expect(b.y).toBeCloseTo(0.15 + EYE_HEIGHT)
  expect(b.yaw).toBeCloseTo(0)
})
