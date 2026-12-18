import type { Vec3 } from './layout'

/**
 * 원작 연애재판을 그대로 띄우고 공간만 3D 법정으로 바꾸는 다리.
 * 원작 페이지는 고치지 않는다. 띄운 뒤 2D 법정만 가리고, 인물의 위치와 상태를 읽어 3D에 옮긴다.
 */

/** assets-src/love-court 를 그대로 복사한 것 (2D 배경 그림 두 장만 뺐다) */
export const ORIGINAL_URL = '/love-court/index.html'

/**
 * 가리는 것: 2D 배경과 가구, 명패, 인물 그림. 이름표·효과·패널·대사는 그대로 둔다.
 * 무대(3:2) 안만 뚫어 3D 법정이 보이게 하고, 무대 밖은 원작의 바탕색으로 덮는다
 */
export const EMBED_CSS = `
  html, body { background: transparent !important; }
  #stage { box-shadow: 0 0 0 100vmax #111; }
  #court, #closeup { background: none !important; }
  #court > :not(.avatar):not(.fx), .nameplate, .avatar > svg, .avatar[data-id="j1"],
  #closeup > .avatar, #judgePortrait, #closeupDeskClip { visibility: hidden !important; }
`

/** 원작 페이지에서 꺼내 쓰는 것 */
export interface Original {
  /** 인물 요소. 위치(left, top %)와 상태(class)를 원작이 움직인다 */
  els: Record<string, HTMLElement>
  /** 인물의 자리 (평면도의 %) */
  AVATARS: { id: string; x: number; y: number }[]
  court: HTMLElement
  /** 재판장 클로즈업. class "show"일 때 켜진다 */
  closeup: HTMLElement
}

/** TrialHud 가 원작을 띄우면 채우고, CourtScene 이 매 프레임 읽는다 */
export const live: { original: Original | null; focus: Vec3 | null } = {
  original: null,
  focus: null,
}

/** 원작 평면도 1%가 법정 바닥에서 몇 m인가. 검사석과 출입문이 두 그림에서 겹치게 맞췄다 */
export const M_PER_PCT = { x: 0.139, z: 0.38 }

/** 원작 평면도에서 자리로부터 벗어난 만큼을 3D 자리에 더한다 */
export function toWorld(
  seat: Vec3,
  seat2d: { x: number; y: number },
  at2d: { x: number; y: number },
): Vec3 {
  return [
    seat[0] + (at2d.x - seat2d.x) * M_PER_PCT.x,
    seat[1],
    seat[2] + (at2d.y - seat2d.y) * M_PER_PCT.z,
  ]
}

/** CSS translate 값의 세로 성분을 그림 키의 배수로 (위가 +). 뛰기와 떠오르기를 옮긴다 */
export function liftOf(translate: string, heightPx: number) {
  const y = translate.split(' ')[1]
  if (!y || !heightPx) return 0
  return -(y.endsWith('%') ? parseFloat(y) / 100 : parseFloat(y) / heightPx)
}
