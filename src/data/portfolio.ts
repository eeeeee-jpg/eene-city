import type { PortfolioCase, PortfolioId } from './types'

/**
 * 포트폴리오 케이스. 목록(CaseList)과 패널(CasePanel)이 읽는다.
 * body가 빈 케이스는 목록에 "준비 중"으로 나온다.
 * shortcut: 본문은 빈 줄로 문단을, '## '로 소제목을 나누는 것만 읽는다. 표나 그림이 필요해지면 마크다운 렌더러를 붙인다
 */
export const PORTFOLIO_TEXT = {
  list: '작업 목록',
  pending: '준비 중',
  close: '닫기',
}

const pending = (id: PortfolioId, title: string, summary = ''): PortfolioCase => ({
  id,
  title,
  summary,
  body: '',
  role: '',
  period: '',
})

export const PORTFOLIO: PortfolioCase[] = [
  {
    id: 'love-court',
    title: '연애재판',
    summary: '연애 중 생긴 다툼을 법정 재판으로 바꾼 미니 게임 시연',
    // 초안: assets-src/love-court/README.md를 바탕으로 썼다. 역할과 기간은 아직 받지 못했다
    role: '',
    period: '',
    body: `## 무엇인가
데이팅앱의 유입과 체류를 늘리는 보조 콘텐츠로 기획한 미니 게임의 시연용 데모입니다. 연애 중 생긴 갈등을 법정 재판 형식의 코미디로 풀었습니다.

## 어떻게 진행되나
사용자는 배심원 한 명으로 참여합니다. 검사와 변호인이 쟁점마다 맞서고, 그때마다 "배심원의 마음" 게이지가 움직입니다. 배심원 일곱 명이 투표하면 재판장이 판결문을 읽습니다.

법원 배심원석에 앉으면 이 데모가 그대로 열립니다. 화면, 대사, 소리는 원작 그대로이고 평면 그림이던 법정만 3D 공간으로 바꿨습니다. "12시간 연락두절 사건"의 재판에 이어 배심원 채팅 토론, 부적절한 말을 걸러내는 필터 시연, 다음 사건 예고편까지 나옵니다.

## 어떻게 만들었나
HTML 파일 하나로 만들었습니다. 외부 라이브러리와 서버가 없고, 픽셀 인물은 그림 파일 없이 코드로 그립니다. 판결 선고는 녹음한 음성 길이에 맞춰 글자가 나옵니다.

## 다음 단계
사건과 판결문을 AI로 생성해 혼자서도 계속 즐길 수 있게 하고, 여러 사람이 역할을 나눠 동시에 접속하는 방식을 계획하고 있습니다.`,
    links: [
      { label: '시연 열기', url: 'https://lovecourt.netlify.app' },
      { label: '코드 보기', url: 'https://github.com/eeeeee-jpg/love-court' },
    ],
  },
  // 자리: docs/decisions.md "건물과 콘텐츠 배정". 본문을 받으면 채운다
  {
    ...pending('alien-friend', 'alien-friend', '외계인이 등장하는 웹게임'), // 영화관
    links: [{ label: '게임 하기', url: 'https://ufo-friend.vercel.app' }],
  },
  pending('godok', '고독'), // 현대미술관
  pending(
    'senior-club',
    '8090 노인정클럽',
    '늙었다는 취급을 받는 8090년대생을 위한 노인정',
  ), // 8090 노인정
  pending('starbucks-ux', 'starbucks-ux'), // 카페
  pending('no-such-company', 'no-such-company'), // 가상 회사
  {
    ...pending('gamss', '감쓰', '앱인토스에 출시한 앱'), // 길거리 쓰레기통
    // 토스 미니앱 공개 상세 페이지. 데스크톱 브라우저에서도 열린다
    links: [{ label: '토스에서 보기', url: 'https://tossminiapp.com/d/gamss' }],
  },
  pending('offdot', '오프닷', '케이팝 팬을 위한 성지순례 가이드 앱 기획과 디자인'), // 광고판
  pending('detour', '디투어'), // 기차
  pending('resume', 'resume'), // 전광판
]

export const caseOf = (id: PortfolioId) => PORTFOLIO.find((c) => c.id === id)
