import { BAR, TRAY } from './layout'
import { DURATION, type Phase } from './store'

export interface Pose {
  position: [number, number, number]
  /** 눕는 각(z축)과 도는 각(y축) */
  roll: number
  spin: number
  scale: number
}
type Vec3 = [number, number, number]

// 끝에서는 정확히 b 다 (떠 있는 소수 오차로 자리가 어긋나지 않게)
const mix = (a: number, b: number, k: number) => (k >= 1 ? b : a + (b - a) * k)
const mix3 = (a: Vec3, b: Vec3, k: number): Vec3 => [
  mix(a[0], b[0], k),
  mix(a[1], b[1], k),
  mix(a[2], b[2], k),
]
const smooth = (k: number) => k * k * (3 - 2 * k)
const clamp = (k: number) => Math.min(1, Math.max(0, k))
/** 고른 초콜릿은 유리 쪽으로 조금 나온다 */
const FORWARD = 0.08
const SLIDE = 0.25 // falling 가운데 앞으로 밀려 나오는 시간
const REST = 0.35 // served 가운데 배출구에 누워 있는 시간

/**
 * 고른 초콜릿의 자세. slot: 선반 자리, hand: 다 나온 뒤 화면 앞에 들어 보이는 자리와 크기.
 * t: 그 단계가 시작되고 지난 시간(초)
 */
export function barPose(
  phase: Phase,
  t: number,
  slot: Vec3,
  hand: { position: Vec3; scale: number },
): Pose {
  const picked: Vec3 = [slot[0], slot[1], slot[2] + FORWARD]
  const edge: Vec3 = [slot[0], slot[1], -0.025] // 유리 바로 뒤. 여기서 선반 앞으로 떨어진다
  const lying: Pose = { position: TRAY, roll: Math.PI / 2, spin: 0, scale: 1 }
  if (phase === 'idle' || phase === 'turning')
    return { position: picked, roll: 0, spin: 0, scale: 1 }
  if (phase === 'falling') {
    if (t < SLIDE)
      return {
        position: mix3(picked, edge, smooth(t / SLIDE)),
        roll: 0,
        spin: 0,
        scale: 1,
      }
    const k = clamp((t - SLIDE) / (DURATION.falling - SLIDE))
    return {
      position: [
        mix(edge[0], TRAY[0], k),
        mix(edge[1], TRAY[1], k * k),
        mix(edge[2], TRAY[2], k),
      ],
      roll: (Math.PI / 2) * k,
      spin: 0,
      scale: 1,
    }
  }
  if (phase === 'served') {
    const k = smooth(clamp((t - REST) / (DURATION.served - REST)))
    return {
      // 배출구 천장에 걸리지 않게 먼저 앞으로 빼고 올린다
      position: [
        mix(TRAY[0], hand.position[0], k),
        mix(TRAY[1], hand.position[1], k * k),
        mix(TRAY[2], hand.position[2], Math.sqrt(k)),
      ],
      roll: lying.roll * (1 - k),
      spin: Math.PI * 2 * k,
      scale: mix(1, hand.scale, k),
    }
  }
  return { position: hand.position, roll: 0, spin: 0, scale: hand.scale }
}

/** 초콜릿을 들어 보이는 자리: 카메라 앞 dist 에서 화면 높이의 fill 을 채운다. 가로 화면이면 왼쪽으로 비킨다 */
export function handPose(
  camera: Vec3,
  fovDeg: number,
  aspect: number,
  dist = 0.8,
  fill = 0.62,
) {
  const visH = 2 * dist * Math.tan((fovDeg * Math.PI) / 360)
  const x = aspect > 1.1 ? -visH * aspect * 0.24 : 0
  return {
    position: [camera[0] + x, camera[1], camera[2] - dist] as Vec3,
    scale: (fill * visH) / BAR.h,
  }
}
