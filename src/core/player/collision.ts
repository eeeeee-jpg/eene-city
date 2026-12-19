import { Box3, InstancedMesh, Mesh, type Object3D } from 'three'

/** 바닥 평면(xz)의 사각 충돌체 */
export interface Rect {
  minX: number
  minZ: number
  maxX: number
  maxZ: number
}

export const PLAYER_RADIUS = 0.35
/** 이보다 낮은 턱(연석, 선로, 바닥판)은 밟고 지나간다 */
const STEP_HEIGHT = 0.55

/** 지금 공간의 충돌체. 공간이 바뀌면 그 공간이 다시 채운다 */
export const colliders: Rect[] = []

/**
 * 장면에서 충돌체를 뽑는다. 메시마다 월드 축 정렬 상자.
 * shortcut: extras.nocollide 메시(전면 장식)의 기둥은 그냥 통과한다. 거슬리면 기둥만 따로 내보낸다
 * shortcut: 회전한 메시는 상자가 실제보다 크다. 비스듬한 건물이 생기면 충돌 메시를 따로 굽는다
 */
export function collidersFrom(root: Object3D): Rect[] {
  root.updateMatrixWorld(true)
  const out: Rect[] = []
  const box = new Box3()
  root.traverse((obj) => {
    // 인스턴스 메시(야자수)는 상자가 전체 줄을 덮어 길을 막는다. 줄기 하나는 비켜 가도 된다
    if (!(obj instanceof Mesh) || obj instanceof InstancedMesh) return
    // 건물 전면 장식(차양 테두리, 가는 기둥)은 상자가 인도까지 덮는다. 벽은 건물 본체가 막는다
    // 재질이 둘 이상인 메시는 로더가 그룹으로 풀어서 extras가 부모에 남는다
    if (obj.userData.nocollide || obj.parent?.userData.nocollide) return
    box.setFromObject(obj)
    // 0.5m가 아니라 0.55m인 이유: 방파제 턱(윗면 0.5m)이 붙은 바닥 메시가 해안도로와 산책로를 통째로 막았다. 바다 쪽은 난간이 막는다
    const wall = box.max.y >= STEP_HEIGHT && box.max.y - box.min.y >= STEP_HEIGHT
    // 윗면이 발밑보다 한참 낮으면 낭떠러지(바다)다. 걸어 들어가지 못하게 막는다
    const drop = box.max.y < -STEP_HEIGHT
    if (!wall && !drop) return
    out.push({ minX: box.min.x, minZ: box.min.z, maxX: box.max.x, maxZ: box.max.z })
  })
  return out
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
