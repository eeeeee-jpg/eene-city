import { Box3, InstancedMesh, Matrix4, Mesh, Vector3, type Object3D } from 'three'

/** 바닥 평면(xz)의 사각 충돌체 */
export interface Rect {
  minX: number
  minZ: number
  maxX: number
  maxZ: number
  /** 어느 메시에서 나왔는지. 점검할 때만 본다 */
  name?: string
}

export const PLAYER_RADIUS = 0.35
/** 이보다 낮은 턱(연석, 선로, 바닥판)은 밟고 지나간다 */
const STEP_HEIGHT = 0.55

/** 지금 공간의 충돌체. 공간이 바뀌면 그 공간이 다시 채운다 */
export const colliders: Rect[] = []
// 점검용: 개발 서버의 콘솔에서 __colliders 로 지금 충돌체를 본다
if (import.meta.env.DEV) Object.assign(globalThis, { __colliders: colliders })

/** 이보다 높이 뜬 것(차양, 야자수 잎, 전광판 판)은 머리 위로 지나간다 */
const HEAD_HEIGHT = 2
/**
 * 통째로 한 상자로 막는 메시: 건물 몸통과 실내. 조각으로 나누면 틈으로 건물 안에 들어갈 수 있다.
 * shortcut: 이름 앞머리로 가린다. 건물 이름 규칙이 바뀌면 내보낼 때 extras로 표시한다
 */
const SOLID = /^(ref_)?(bld|room|shop|glass|win|fur)_/

/**
 * 장면에서 충돌체를 뽑는다. 몸 높이(STEP_HEIGHT~HEAD_HEIGHT)에 걸친 면만 보고,
 * 서로 떨어진 덩어리마다 월드 축 정렬 상자를 만든다. 볼라드 한 줄, 전광판 기둥 둘처럼
 * 한 메시로 묶인 것들 사이를 지나갈 수 있어야 해서다.
 * shortcut: extras.nocollide 메시(전면 장식)의 기둥은 그냥 통과한다. 거슬리면 기둥만 따로 내보낸다
 * shortcut: 회전한 덩어리는 상자가 실제보다 크다. 비스듬한 건물이 생기면 충돌 메시를 따로 굽는다
 */
export function collidersFrom(root: Object3D): Rect[] {
  root.updateMatrixWorld(true)
  const out: Rect[] = []
  const box = new Box3()
  const world = new Matrix4()
  root.traverse((obj) => {
    if (!(obj instanceof Mesh)) return
    // 건물 전면 장식(차양 테두리, 가는 기둥)은 상자가 인도까지 덮는다. 벽은 건물 본체가 막는다
    // 재질이 둘 이상인 메시는 로더가 그룹으로 풀어서 extras가 부모에 남는다
    if (obj.userData.nocollide || obj.parent?.userData.nocollide) return
    const name = obj.name || obj.parent?.name || ''
    if (obj instanceof InstancedMesh) {
      // 인스턴스(야자수, 가로등)는 하나씩 따로 본다
      for (let i = 0; i < obj.count; i++) {
        obj.getMatrixAt(i, world)
        islands(obj, world.premultiply(obj.matrixWorld), name, out)
      }
      return
    }
    box.setFromObject(obj)
    // 윗면이 발밑보다 한참 낮으면 낭떠러지(바다)다. 걸어 들어가지 못하게 막는다
    const drop = box.max.y < -STEP_HEIGHT
    // 0.5m가 아니라 0.55m인 이유: 방파제 턱(윗면 0.5m)이 붙은 바닥 메시가 해안도로와 산책로를 통째로 막았다. 바다 쪽은 난간이 막는다
    const wall = box.max.y >= STEP_HEIGHT && box.max.y - box.min.y >= STEP_HEIGHT
    if (drop || (wall && SOLID.test(name))) {
      out.push({
        minX: box.min.x,
        minZ: box.min.z,
        maxX: box.max.x,
        maxZ: box.max.z,
        name,
      })
    } else if (box.max.y >= STEP_HEIGHT) islands(obj, obj.matrixWorld, name, out)
  })
  return out
}

/** 메시에서 몸 높이에 걸친 삼각형을 이어진 덩어리로 묶어 덩어리마다 상자를 낸다 */
function islands(mesh: Mesh, world: Matrix4, name: string, out: Rect[]) {
  const pos = mesh.geometry.getAttribute('position')
  const index = mesh.geometry.index
  if (!pos) return
  const v = new Vector3()
  const at = new Float32Array(pos.count * 3)
  // 법선·UV 경계에서 갈라진 정점을 같은 자리끼리 하나로 본다
  const same = new Map<string, number>()
  const parent = new Uint32Array(pos.count)
  for (let i = 0; i < pos.count; i++) {
    const key = `${pos.getX(i)},${pos.getY(i)},${pos.getZ(i)}`
    const first = same.get(key) ?? i
    if (first === i) same.set(key, i)
    parent[i] = first
    v.fromBufferAttribute(pos, i).applyMatrix4(world)
    at.set([v.x, v.y, v.z], i * 3)
  }
  const find = (i: number) => {
    while (parent[i] !== i) i = parent[i] = parent[parent[i]!]!
    return i
  }
  const count = index ? index.count : pos.count
  const tris: number[] = []
  for (let t = 0; t + 2 < count; t += 3) {
    const a = index ? index.getX(t) : t
    const b = index ? index.getX(t + 1) : t + 1
    const c = index ? index.getX(t + 2) : t + 2
    const ya = at[a * 3 + 1]!
    const yb = at[b * 3 + 1]!
    const yc = at[c * 3 + 1]!
    if (Math.min(ya, yb, yc) >= HEAD_HEIGHT || Math.max(ya, yb, yc) < STEP_HEIGHT)
      continue
    parent[find(b)] = find(a)
    parent[find(c)] = find(a)
    tris.push(a, b, c)
  }
  const boxes = new Map<number, Rect>()
  for (const i of tris) {
    const x = at[i * 3]!
    const z = at[i * 3 + 2]!
    const b = boxes.get(find(i))
    if (!b) boxes.set(find(i), { minX: x, minZ: z, maxX: x, maxZ: z, name })
    else {
      b.minX = Math.min(b.minX, x)
      b.minZ = Math.min(b.minZ, z)
      b.maxX = Math.max(b.maxX, x)
      b.maxZ = Math.max(b.maxZ, z)
    }
  }
  // 겹치는 상자는 합친다. 화분 하나가 잎마다 상자 수천 개를 내서다
  const list = [...boxes.values()]
  for (let i = 0; i < list.length; i++) {
    for (let j = i + 1; j < list.length; j++) {
      const p = list[i]!
      const q = list[j]!
      if (q.minX > p.maxX || q.maxX < p.minX || q.minZ > p.maxZ || q.maxZ < p.minZ)
        continue
      p.minX = Math.min(p.minX, q.minX)
      p.minZ = Math.min(p.minZ, q.minZ)
      p.maxX = Math.max(p.maxX, q.maxX)
      p.maxZ = Math.max(p.maxZ, q.maxZ)
      list.splice(j, 1)
      j = i // 커진 상자로 처음부터 다시 본다
    }
  }
  out.push(...list)
}

/** 걸어 다닐 범위 밖을 막는 벽 넷. 콘텐츠가 없는 변두리로 새지 않게 한다 */
export function fence(b: Rect, far = 2000): Rect[] {
  return [
    { minX: -far, minZ: -far, maxX: b.minX, maxZ: far },
    { minX: b.maxX, minZ: -far, maxX: far, maxZ: far },
    { minX: -far, minZ: -far, maxX: far, maxZ: b.minZ },
    { minX: -far, minZ: b.maxZ, maxX: far, maxZ: far },
  ]
}

/** 원(플레이어)을 사각형들 밖으로 민다. 벽을 따라 미끄러지게 축마다 가장 얕은 쪽으로 */
export function resolve(x: number, z: number, rects: readonly Rect[], r = PLAYER_RADIUS) {
  for (const b of rects) {
    const cx = Math.max(b.minX, Math.min(x, b.maxX))
    const cz = Math.max(b.minZ, Math.min(z, b.maxZ))
    const dx = x - cx
    const dz = z - cz
    const d2 = dx * dx + dz * dz
    if (d2 >= r * r) continue
    if (d2 > 1e-12) {
      // 밖에서 모서리·면에 닿음: 가장 가까운 점에서 r만큼 떨어뜨린다
      const d = Math.sqrt(d2)
      x = cx + (dx / d) * r
      z = cz + (dz / d) * r
    } else {
      // 중심이 상자 안: 가장 가까운 면으로 뺀다
      const push = [b.minX - r - x, b.maxX + r - x, b.minZ - r - z, b.maxZ + r - z]
      const i = push.reduce(
        (best, v, k) => (Math.abs(v) < Math.abs(push[best]!) ? k : best),
        0,
      )
      if (i < 2) x += push[i]!
      else z += push[i]!
    }
  }
  return { x, z }
}
