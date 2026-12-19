import { expect, test } from 'vitest'
import { shouldMove, spotFor } from './follow'

test('외계인은 처음에 플레이어가 보는 쪽 앞 오른쪽에 나타난다', () => {
  // yaw 0 = 북쪽(-z)을 본다. 앞은 -z, 오른쪽은 +x
  const s = spotFor(0, 0, 0)
  expect(s.z).toBeLessThan(-2)
  expect(s.x).toBeGreaterThan(0.5)
})

test('가까이 있으면 가만히 있고, 멀어지면 따라나서 가까워질 때까지 온다', () => {
  expect(shouldMove(false, 5)).toBe(false)
  expect(shouldMove(false, 8)).toBe(true)
  expect(shouldMove(true, 5)).toBe(true)
  expect(shouldMove(true, 3)).toBe(false)
})
