import { expect, test } from 'vitest'
import { slotOf, TRAY, VENDING_SPOTS, vendingBlock, vendingDoor } from './layout'
import { barPose } from './pose'
import { DURATION } from './store'

const slot: [number, number, number] = [0.2, 1.5, -0.14]
const hand = { position: [0, 1, 3] as [number, number, number], scale: 2 }

test('초콜릿은 선반에서 배출구를 거쳐 손으로 온다', () => {
  const start = barPose('falling', 0, slot, hand)
  expect(start.position).toEqual(barPose('turning', 9, slot, hand).position)
  const landed = barPose('falling', DURATION.falling, slot, hand)
  expect(landed.position).toEqual(TRAY)
  expect(landed.roll).toBeCloseTo(Math.PI / 2)
  expect(barPose('served', 0, slot, hand).position).toEqual(TRAY)
  const held = barPose('served', DURATION.served, slot, hand)
  expect(held.position).toEqual(hand.position)
  expect(held.scale).toBe(2)
  expect(held.roll).toBeCloseTo(0)
})

test('떨어지는 동안 유리(z=0)를 넘지 않는다', () => {
  for (let t = 0; t <= DURATION.falling; t += 0.05)
    expect(barPose('falling', t, slot, hand).position[2]).toBeLessThan(0)
})

test('초콜릿 아홉 개가 세 층에 겹치지 않게 놓인다', () => {
  const slots = Array.from({ length: 9 }, (_, i) => slotOf(i))
  expect(new Set(slots.map((s) => s[1])).size).toBe(3)
  expect(new Set(slots.map((s) => `${s[0].toFixed(3)},${s[1]}`)).size).toBe(9)
})

test('길의 자판기: 서는 자리는 앞면 쪽이고 막는 네모 밖이다', () => {
  for (const name of ['plaza', 'plaza-ref']) {
    const { spot, ahead } = vendingDoor(name)
    const b = vendingBlock(name)
    const [x, , z] = VENDING_SPOTS[name]!.at
    expect(spot.x + ahead[0]).toBeCloseTo(x)
    expect(spot.z + ahead[1]).toBeCloseTo(z)
    expect(x >= b.minX && x <= b.maxX && z >= b.minZ && z <= b.maxZ).toBe(true)
    expect(spot.x > b.minX && spot.x < b.maxX && spot.z > b.minZ && spot.z < b.maxZ).toBe(
      false,
    )
  }
})
