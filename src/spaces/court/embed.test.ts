import { expect, test } from 'vitest'
import { liftOf, M_PER_PCT, toWorld } from './embed'

test('자리에 있으면 3D 자리 그대로, 벗어나면 그만큼 옮긴다', () => {
  const seat: [number, number, number] = [-5, 0, -2.7]
  expect(toWorld(seat, { x: 14, y: 52 }, { x: 14, y: 52 })).toEqual(seat)
  const door = toWorld([-5, 0, -2.7], { x: 14, y: 52 }, { x: 50, y: 86 })
  expect(door[0]).toBeCloseTo(-5 + 36 * M_PER_PCT.x)
  expect(door[2]).toBeCloseTo(-2.7 + 34 * M_PER_PCT.z)
})

test('translate 의 세로 값을 키의 배수로 읽는다', () => {
  expect(liftOf('none', 100)).toBe(0)
  expect(liftOf('3px -50px', 100)).toBe(0.5)
  expect(liftOf('-8% -40%', 100)).toBe(0.4)
  expect(liftOf('0px', 100)).toBe(0)
})
