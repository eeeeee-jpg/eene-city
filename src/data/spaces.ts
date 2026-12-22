import type { PortfolioId, SpaceId } from './types'

/** 공간 이름(개발용 표시)과 진입 자막. 씬 코드에 문자열을 박지 않으려고 여기 둔다. */
export const SPACE_TEXT: Record<SpaceId, { name: string; caption: string }> = {
  plaza: { name: '광장', caption: '광장' },
  cafe: { name: '카페', caption: '카페' },
  court: { name: '법원', caption: '법원' },
  cinema: { name: '영화관', caption: '영화관' },
  company: { name: '가상 회사', caption: '가상 회사' },
  museum: { name: '현대미술관', caption: '현대미술관' },
  'senior-center': { name: '8090 노인정', caption: '8090 노인정' },
}

/** 입장 인트로에서 지나치는 도로 표지판 */
export const WELCOME_SIGN = { small: 'WELCOME TO', big: 'EENE CITY' }

/** 작업물이 아직 없는 자리에 거는 팻말 */
export const PENDING_SIGN = { small: "Sorry, we're", big: 'COMING SOON' }

/** 들어갈 수는 없지만 프로젝트는 볼 수 있는 건물에 거는 팻말 */
export const BREAK_SIGN = { small: "Sorry, we're on", big: 'BREAK TIME' }

/** 전광판 화면. 신호가 없는 비디오테이프의 파란 화면이다 */
export const BILLBOARD_TEXT = {
  mode: 'VHS',
  speed: 'SP',
  time: '10:00 PM',
  note: 'COMING SOON',
}

/** 길거리 오브젝트 앞에 뜨는 안내. 케이스 id별 */
export const STREET_TEXT: Partial<Record<PortfolioId, string>> = {
  gamss: '감쓰 보러 가기',
  offdot: '오프닷 보러 가기',
  // 카페는 아직 들어갈 수 없다. 문에 쉬는 시간 팻말을 건 셈 치고 프로젝트만 연다
  'starbucks-ux': 'BREAK TIME · 스타벅스 프로젝트 보기',
  'no-such-company': 'BREAK TIME · Sign 프로젝트 보기',
  detour: '디투어 보러 가기',
  resume: '이력서 보기',
}
