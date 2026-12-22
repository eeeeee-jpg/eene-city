import type { PortfolioId } from './types'

/** 투어맵의 글. 입장하면 펼쳐지고, 접으면 화면 구석 단추로 남는다. 투어맵의 글은 모두 영어다 (사용자 지시) */
export const TOUR_TEXT = {
  kicker: 'ADMIT ONE \u00b7 A WALKING PORTFOLIO',
  title: 'EENE CITY',
  tagline: "It's not just a portfolio anymore!",
  label: 'EENE CITY tour map',
  intro: 'Walk the city. Every numbered stop on the map holds one project.',
  start: 'FOLD THE MAP & WALK',
  open: 'MAP',
  here: 'Start here',
  pending: 'COMING SOON',
  keysTitle: 'HOW TO PLAY',
  tipsTitle: 'GOOD TO KNOW',
  stopsTitle: 'STOPS',
  sea: 'THE SEA',
}

export const TOUR_KEYS: [string, string][] = [
  ['MOVE', 'W A S D'],
  ['LOOK', 'MOUSE'],
  ['ENTER / OPEN', 'E'],
  ['THIS MAP', 'M'],
]

/** 손가락으로 쓰는 기기의 조작 안내 */
export const TOUR_KEYS_TOUCH: [string, string][] = [
  ['MOVE', 'DRAG LEFT SIDE'],
  ['LOOK', 'DRAG RIGHT SIDE'],
  ['ENTER / OPEN', 'TAP'],
]

export const TOUR_TIPS = [
  'Blinking lights mean you can press E.',
  'A "coming soon" sign means the project is not open yet.',
]

export const TOUR_TIPS_TOUCH = [
  'Blinking lights mean you can tap to open.',
  TOUR_TIPS[1]!,
]

/** 시작 자리 (도시 좌표 x, z) */
export const TOUR_START: [number, number] = [0, 47.5]
/** 분수 자리 */
export const TOUR_FOUNTAIN: [number, number] = [0, -17]
/**
 * 지도의 번호. 시작 자리에서 걷는 순서다. 좌표는 도시 좌표(three x, z)이고 지도에는 (-z, x)로 눕혀 그린다.
 * block: 건물 [x0, z0, x1, z1]. scripts/bake 에서 놓은 자리와 같아야 한다.
 * at: 건물이 아닌 물건을 지도에 그리는 자리(그림의 왼쪽 아래). 그림 지도라서 실제 자리와 조금 다르다.
 * work: 그 자리에서 보는 것. id: 그 자리의 작업(그림을 고르고, 준비 중인지 가린다. 없으면 자판기다)
 */
export const TOUR_STOPS: {
  place: string
  work: string
  at: [number, number]
  block?: [number, number, number, number]
  id?: PortfolioId
}[] = [
  {
    place: 'CANDY BOX',
    work: 'Every project',
    at: [-13.5, 40],
  },
  { place: 'AD BOARD', work: 'OFFDOT', at: [-13.5, 44.2], id: 'offdot' },
  {
    place: 'BILLBOARD',
    work: 'R\u00e9sum\u00e9',
    at: [29, 45.2],
    id: 'resume',
  },
  { place: 'TRAIN', work: 'Detour', at: [33.4, 66], id: 'detour' },
  {
    place: 'CAF\u00c9',
    work: 'Starbucks Redesign',
    at: [-13, 31],
    block: [-30, 14, -13.5, 32],
    id: 'starbucks-ux',
  },
  {
    place: 'CINEMA',
    work: 'Alien Friend',
    at: [13.5, 35],
    block: [13.5, 14, 32, 36],
    id: 'alien-friend',
  },
  {
    place: 'SENIOR CLUB',
    work: '8090 Senior Club',
    at: [-13, 9],
    block: [-25, -4, -13.5, 10],
    id: 'senior-club',
  },
  {
    place: 'MUSEUM',
    work: 'Godok',
    at: [13.5, 10],
    block: [13.5, -22, 32, 11],
    id: 'godok',
  },
  {
    place: 'OFFICE',
    work: 'Sign Please',
    at: [-13, -9],
    block: [-32, -22, -13.5, -8],
    id: 'no-such-company',
  },
  {
    place: 'COURTHOUSE',
    work: 'Love Court',
    at: [-14, -29],
    block: [-14, -52, 14, -29],
    id: 'love-court',
  },
]
