/**
 * 시간대와 날씨.
 *
 * 1단계에서는 전부 상수다. 2단계에서 시계·날씨 API를 이 객체에만 연결한다.
 * 다른 코드가 이 값을 직접 계산하지 않게 한다. 그래야 나중에 한 곳만 고친다.
 */
export interface EnvironmentState {
  /** public/hdri/ 기준 파일명. null이면 태양 방향으로 계산한 하늘을 쓴다 */
  skyHdri: string | null
  /** 하늘이 주는 환경광 세기. 높으면 그늘이 밝아지고 화면이 납작해진다 */
  skyIntensity: number
  sunColor: string
  sunIntensity: number
  /** 태양이 있는 쪽 방향. 길이는 상관없다. y가 낮을수록 그림자가 길다 */
  sunDirection: [number, number, number]
  fogColor: string
  fogDensity: number
  /** 높이 포그 감쇠. 클수록 지면에만 깔린다. 1/값 미터 올라가면 밀도가 1/e */
  fogHeightFalloff: number
  /** 태양 쪽을 볼 때 포그가 태양 색으로 물드는 정도. 0~1 */
  fogSunScatter: number
  /** public/lut/ 기준 파일명 */
  lut: string
  /** 노면 젖음. 0이면 마름, 1이면 비 온 직후 */
  wetness: number
  /** 빗방울 세기. 0이면 비 없음 */
  rain: number
  /** 창문 속 방 중 불 켜진 비율 */
  windowLitRatio: number
  /** 불 꺼진 방이 창으로 받는 낮빛. 낮에는 방 안이 들여다보인다 */
  windowDaylight: number
  /** 톤매핑 뒤 색 보정. LUT 파일이 생기기 전까지 쓴다. 0이면 그대로 */
  saturation: number
  contrast: number
}

/** 해질녘 (확정). 라이트맵도 이 조건으로 굽는다. */
export const DUSK: EnvironmentState = {
  // 4K(17MB). 1K는 배경으로 쓰면 구름이 뭉개진다. 모바일 버전은 1K 파일로 돌린다
  skyHdri: 'belfast_sunset_puresky_4k.hdr',
  skyIntensity: 0.35,
  sunColor: '#ffb27a',
  sunIntensity: 3.5,
  // 방위는 HDRI 속 해(남동, 바다 위)에 맞췄다. HDRI 해는 고도 1.9도라
  // 그대로 쓰면 그림자가 끝없이 길어서 고도만 10도로 올렸다.
  // 라이트맵을 구울 때 Blender의 태양도 이 방향에 맞춘다
  sunDirection: [0.779, 0.174, 0.603],
  fogColor: '#6b7a99',
  // 0.006은 야자수 줄이 안개에 묻혀 실루엣만 남았다
  fogDensity: 0.0035,
  fogHeightFalloff: 0.06,
  fogSunScatter: 0.7,
  lut: 'dusk.cube',
  wetness: 0.25,
  rain: 0,
  windowLitRatio: 0.6,
  windowDaylight: 0.12,
  saturation: 0.25,
  contrast: 0.12,
}

/**
 * 한낮. 서브스턴스(코트다쥐르 촬영)처럼 강한 햇빛, 짙은 그림자, 맑은 공기.
 * 시간대를 고르기 전 비교용이다. ?time=noon
 */
export const NOON: EnvironmentState = {
  skyHdri: null,
  skyIntensity: 0.8,
  sunColor: '#fff3e0',
  sunIntensity: 3.2,
  // 고도 약 55도, 바다 쪽(남)에서 비춘다
  sunDirection: [-0.35, 0.82, 0.45],
  fogColor: '#a9c4dd',
  fogDensity: 0.004,
  fogHeightFalloff: 0.03,
  fogSunScatter: 0.25,
  lut: 'noon.cube',
  wetness: 0,
  rain: 0,
  windowLitRatio: 0.08,
  windowDaylight: 0.5,
  saturation: 0.2,
  contrast: 0.1,
}

/**
 * 레퍼런스 버전 광장(?sandbox=plaza-ref) 비교용 한낮. 레퍼런스 사진처럼 해가 세고
 * 하늘빛은 약해 그늘이 진하고 색이 산다. 안개는 거의 없이 먼 산까지 맑게
 */
export const NOON_REF: EnvironmentState = {
  ...NOON,
  skyIntensity: 0.35,
  sunIntensity: 4.2,
  fogDensity: 0.0015,
  saturation: 0.35,
  contrast: 0.15,
}

export const ENVIRONMENTS = { dusk: DUSK, noon: NOON, 'noon-ref': NOON_REF }
export type TimeOfDay = keyof typeof ENVIRONMENTS

export const DEFAULT_ENVIRONMENT = DUSK

/**
 * 실내(법정). 해와 안개가 없다. 빛은 Blender에서 구운 라이트맵이 전부고,
 * 하늘빛은 금속과 광택면의 반사에만 조금 남긴다
 */
export const INDOOR: EnvironmentState = {
  ...NOON,
  skyIntensity: 0.1,
  sunIntensity: 0,
  fogDensity: 0,
  wetness: 0,
}

/** 자판기 방. 스포트라이트 하나만 구웠다. 하늘빛이 조금만 들어가도 벽의 명암이 사라진다 */
export const VENDING_ROOM: EnvironmentState = { ...INDOOR, skyIntensity: 0.012 }
