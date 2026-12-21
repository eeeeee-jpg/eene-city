import type { PortfolioId } from '../types'

/** 자판기 화면의 안내와 프로젝트 페이지 문구. 노인정 간판만 한글이고 나머지는 영어다 */
export const VENDING_TEXT = {
  pick: 'PICK A CHOCOLATE',
  turn: 'TURN THE DIAL',
  back: 'BACK TO THE MACHINE',
  enter: 'CANDY MACHINE',
  leave: 'BACK TO THE CITY',
  soon: 'COMING SOON',
  the: 'THE',
  chocolate: 'CHOCOLATE',
  weight: ['100G', '3.5 OZ'],
}

/** 자판기에 넣지 않는 프로젝트 (2026-12-21 사용자 지시) */
export const OFF_SHELF: PortfolioId[] = ['godok']

/** 초콜릿 포장에 찍는 글. title: 상표, flavor: 맛 자리, lines: 아래 세 줄(굵게, 작게, 굵게) */
export const WRAPPERS: Record<
  PortfolioId,
  { title: string; flavor: string; lines: [string, string, string] }
> = {
  'love-court': {
    title: 'LOVE COURT',
    flavor: 'COURTROOM COMEDY',
    lines: ['FAIR TRIAL', 'AND MADE WITH', '7 JURORS'],
  },
  'alien-friend': {
    title: 'ALIEN FRIEND',
    flavor: 'WEB GAME',
    lines: ['FAR AWAY', 'AND MADE WITH', 'ONE NEW PAL'],
  },
  godok: {
    title: 'GODOK',
    flavor: 'SOLITUDE',
    lines: ['MODERN ART', 'BEST ENJOYED', 'ALONE'],
  },
  'senior-club': {
    title: '8090 노인정클럽',
    flavor: 'SENIOR CLUB',
    lines: ['BORN IN', 'THE 80s AND 90s', 'NOT THAT OLD'],
  },
  'starbucks-ux': {
    title: 'STARBUCKS UX',
    flavor: 'UX CASE STUDY',
    lines: ['TALL', 'GRANDE', 'VENTI'],
  },
  'no-such-company': {
    title: 'NO SUCH COMPANY',
    flavor: 'FICTIONAL OFFICE',
    lines: ['NOW HIRING', 'ABSOLUTELY', 'NOBODY'],
  },
  gamss: {
    title: 'GAMSS',
    flavor: 'MINI APP',
    lines: ['TOSS IT', 'RIGHT INTO', 'THE BIN'],
  },
  offdot: {
    title: 'OFFDOT',
    flavor: 'K-POP PILGRIM GUIDE',
    lines: ['APP DESIGN', 'FOR FANS', 'ON TOUR'],
  },
  detour: {
    title: 'DETOUR',
    flavor: 'SCENIC ROUTE',
    lines: ['TAKE THE', 'VERY', 'LONG WAY'],
  },
  resume: {
    title: 'RESUME',
    flavor: 'ABOUT ME',
    lines: ['ONE PAGE', 'AND MADE WITH', 'NO FILLERS'],
  },
}
