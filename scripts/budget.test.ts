import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { expect, test } from 'vitest'
import { check } from './budget'

const MB = 1024 * 1024

function put(root: string, path: string, bytes: number) {
  const full = join(root, path)
  mkdirSync(join(full, '..'), { recursive: true })
  writeFileSync(full, Buffer.alloc(bytes))
}

test('예산 안이면 통과, 넘거나 원본 이미지가 있으면 실패', () => {
  const root = mkdtempSync(join(tmpdir(), 'budget-'))
  put(root, 'models/cafe/cafe.glb', 2 * MB)
  expect(check(root).failures).toEqual([])

  put(root, 'hdri/dusk.hdr', 45 * MB)
  put(root, 'models/plaza-ref/plaza-ref.glb', 40 * MB)
  put(root, 'models/court/court.glb', 31 * MB)
  put(root, 'textures/brick.png', 10)
  const { failures } = check(root)
  expect(failures.some((f) => f.startsWith('초기 로딩'))).toBe(true)
  expect(failures.some((f) => f.startsWith('공간 court'))).toBe(true)
  expect(failures.some((f) => f.includes('brick.png'))).toBe(true)
  expect(failures).toHaveLength(3)
})
