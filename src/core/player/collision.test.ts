import { describe, expect, it } from 'vitest'
import { BoxGeometry, Mesh } from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { collidersFrom, fence, resolve } from './collision'

const wall = { minX: 0, minZ: -5, maxX: 1, maxZ: 5 }

describe('resolve', () => {
  it('벽 앞에서 반지름만큼 떨어뜨린다', () => {
    expect(resolve(-0.1, 0, [wall], 0.35).x).toBeCloseTo(-0.35)
  })
  it('벽을 따라 미끄러진다 (z는 그대로)', () => {
    const p = resolve(-0.2, 2, [wall], 0.35)
    expect(p.z).toBe(2)
  })
  it('안으로 들어가면 가까운 면으로 뺀다', () => {
    expect(resolve(0.9, 0, [wall], 0.35).x).toBeCloseTo(1.35)
  })
  it('멀면 건드리지 않는다', () => {
    expect(resolve(-2, 0, [wall], 0.35)).toEqual({ x: -2, z: 0 })
  })
  it('fence: 범위 밖으로 나가면 안으로 되돌린다', () => {
    const walls = fence({ minX: -10, minZ: -10, maxX: 10, maxZ: 10 })
    expect(resolve(12, 0, walls, 0.35).x).toBeCloseTo(9.65)
    expect(resolve(0, 0, walls, 0.35)).toEqual({ x: 0, z: 0 })
  })
})

const post = (x: number) => new BoxGeometry(0.2, 1, 0.2).translate(x, 0.5, 0)

describe('collidersFrom', () => {
  it('한 메시로 묶인 기둥 둘 사이는 비워 둔다. 머리 위 판과 낮은 턱은 뺀다', () => {
    const sign = new BoxGeometry(12, 2, 0.2).translate(0, 5, 3)
    const curb = new BoxGeometry(12, 0.15, 0.3).translate(0, 0.075, -3)
    const mesh = new Mesh(mergeGeometries([post(-5), post(5), sign, curb]))
    const rects = collidersFrom(mesh)
    expect(rects).toHaveLength(2)
    expect(resolve(0, 0, rects)).toEqual({ x: 0, z: 0 })
    expect(resolve(-5, 0.3, rects).z).toBeCloseTo(0.45)
  })
  it('건물은 통째로 막는다', () => {
    const mesh = new Mesh(mergeGeometries([post(-5), post(5)]))
    mesh.name = 'bld_court'
    expect(collidersFrom(mesh)).toHaveLength(1)
  })
})
