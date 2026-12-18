import { expect, test } from 'vitest'
import { step, stickVector } from './input'

test('앞으로 가면 -z, 90도 왼쪽으로 돌고 앞으로 가면 -x', () => {
  const ahead = step({ x: 0, z: 0 }, 0, { x: 0, y: 1 }, 1, 1)
  expect(ahead.x).toBeCloseTo(0)
  expect(ahead.z).toBeCloseTo(-1)

  const turned = step({ x: 0, z: 0 }, Math.PI / 2, { x: 0, y: 1 }, 1, 1)
  expect(turned.x).toBeCloseTo(-1)
  expect(turned.z).toBeCloseTo(0)

  const right = step({ x: 0, z: 0 }, 0, { x: 1, y: 0 }, 1, 1)
  expect(right.x).toBeCloseTo(1)
})

test('대각선 이동도 속도가 같다', () => {
  const p = step({ x: 0, z: 0 }, 0, { x: 1, y: 1 }, 1, 1)
  expect(Math.hypot(p.x, p.z)).toBeCloseTo(1)
})

test('조이스틱은 반지름 밖으로 끌어도 길이 1, 화면 위로 끌면 앞', () => {
  const v = stickVector(0, -200, 50)
  expect(v.x).toBeCloseTo(0)
  expect(v.y).toBeCloseTo(1)
  expect(Math.hypot(stickVector(10, 0, 50).x, 0)).toBeCloseTo(0.2)
})
