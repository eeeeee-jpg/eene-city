import type { SpaceId } from './types'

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
