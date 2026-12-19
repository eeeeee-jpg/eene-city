import type { Camera, Object3D } from 'three'
import { colliders, resolve } from '../../core/player/collision'
import { WALK_SPEED } from '../../core/player/input'

/**
 * 따라오는 방식: 줄에 묶인 듯 느슨하게. 플레이어가 FAR보다 멀어지면 잠깐 뒤에 따라나서고
 * NEAR까지 오면 선다. 시선(yaw)은 보지 않는다. 시선을 따라 자리를 옮기면
 * 1인칭에서는 내가 외계인을 조종하는 것처럼 보인다
 */
const FAR = 7
const NEAR = 3.4
/** 멀어진 걸 알아채고 따라나서기까지 */
const NOTICE = 0.8
/** 플레이어보다 느리다. 걸으면 뒤처지고, 돌아보면 뒤에서 오고 있다 */
const SPEED = WALK_SPEED * 0.6
/** 이보다 멀어지면(문으로 이동 등) 걷지 않고 근처에 나타난다 */
const TELEPORT = 30
const HOPS_PER_SECOND = 2.6
const RADIUS = 0.4

/** 처음 나타나는 자리: 플레이어 앞 오른쪽. 한 번은 눈에 띄어야 한다 */
export function spotFor(px: number, pz: number, yaw: number) {
  return {
    x: px - Math.sin(yaw) * NEAR + Math.cos(yaw) * 1.2,
    z: pz - Math.cos(yaw) * NEAR - Math.sin(yaw) * 1.2,
  }
}

/** 걷는 중인지: 멀어지면 출발, 가까이 오면 멈춤. 그 사이에서는 하던 대로 */
export function shouldMove(moving: boolean, distance: number) {
  return moving ? distance > NEAR : distance > FAR
}

export interface FollowState {
  ready: boolean
  moving: boolean
  /** 뜀박질 위상. π마다 한 번 뛴다 */
  phase: number
  facing: number
  /** 멀어진 뒤 흐른 시간 */
  away: number
}
export const followState = (): FollowState => ({
  ready: false,
  moving: false,
  phase: 0,
  facing: 0,
  away: 0,
})

/** 한 프레임: g를 플레이어 쪽으로 옮기고 방향을 돌린다. 높이와 모양은 부르는 쪽이 정한다 */
export function follow(g: Object3D, s: FollowState, camera: Camera, dt: number) {
  let dx = camera.position.x - g.position.x
  let dz = camera.position.z - g.position.z
  let dist = Math.hypot(dx, dz)
  if (!s.ready || dist > TELEPORT) {
    const raw = spotFor(camera.position.x, camera.position.z, camera.rotation.y)
    const spot = resolve(raw.x, raw.z, colliders, RADIUS)
    g.position.set(spot.x, 0, spot.z)
    s.ready = true
    s.moving = false
    dx = camera.position.x - spot.x
    dz = camera.position.z - spot.z
    dist = Math.hypot(dx, dz)
  }

  const want = shouldMove(s.moving, dist)
  s.away = want ? s.away + dt : 0
  s.moving = want && (s.moving || s.away > NOTICE)
  if (s.moving) {
    const stepLen = Math.min(dist - NEAR, SPEED * dt)
    const next = resolve(
      g.position.x + (dx / dist) * stepLen,
      g.position.z + (dz / dist) * stepLen,
      colliders,
      RADIUS,
    )
    g.position.x = next.x
    g.position.z = next.z
    s.phase += dt * HOPS_PER_SECOND * Math.PI
  } else {
    // 한 번 뛰던 것은 끝까지 내려온 뒤 멈춘다
    const rest = Math.ceil(s.phase / Math.PI) * Math.PI
    s.phase = Math.min(rest, s.phase + dt * HOPS_PER_SECOND * Math.PI)
  }
  // 늘 플레이어를 본다. 가까운 쪽으로 돈다
  const face = Math.atan2(dx, dz)
  const turn = Math.atan2(Math.sin(face - s.facing), Math.cos(face - s.facing))
  s.facing += turn * Math.min(1, dt * 8)
  g.rotation.y = s.facing
}
