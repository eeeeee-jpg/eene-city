/**
 * 품질 단계. 데스크톱은 high(60fps @ 1080p), 모바일은 low(30fps 목표).
 * 프레임이 떨어지면 Stage가 해상도 배율을 한 단계 더 낮춘다.
 */
export type Tier = 'high' | 'low'

export const QUALITY = {
  high: { dpr: 1.5, ao: true, smaa: true, shadowMapSize: 2048 },
  low: { dpr: 1.25, ao: false, smaa: false, shadowMapSize: 1024 },
} as const

/** 주 입력이 손가락인가. 터치 조작을 띄울지 정한다 */
export function isTouch(): boolean {
  return matchMedia('(pointer: coarse)').matches
}

// shortcut: 터치 기기를 모바일로 본다. 태블릿+마우스 같은 경우가 문제 되면 GPU 정보로 바꾼다
export function detectTier(): Tier {
  return isTouch() ? 'low' : 'high'
}
