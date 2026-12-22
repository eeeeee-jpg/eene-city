/** 공간 식별자. 폴더명과 같게 유지한다. */
export type SpaceId =
  'plaza' | 'cafe' | 'court' | 'cinema' | 'company' | 'museum' | 'senior-center'

/** 길거리 오브젝트. 씬이 없고 광장 안에 산다. */
export type ObjectId = 'trashcan' | 'billboard' | 'adboard' | 'train'

/** 포트폴리오 케이스. 패널 하나당 하나. */
export type PortfolioId =
  | 'gamss'
  | 'love-court'
  | 'no-such-company'
  | 'starbucks-ux'
  | 'offdot'
  | 'alien-friend'
  | 'godok'
  | 'resume'
  | 'detour'
  | 'senior-club'

export interface PortfolioCase {
  id: PortfolioId
  title: string
  /** 한 줄 요약 */
  summary: string
  /** 패널 본문. 마크다운 */
  body: string
  /** 역할과 기간 */
  role: string
  period: string
  links?: { label: string; url: string }[]
  /** 패널 안에 바로 띄울 주소 (직접 써 볼 수 있는 앱) */
  embed?: string
}

export interface DialogueLine {
  id: string
  speaker: string
  text: string
  /** 선택지. 없으면 다음 줄로 */
  choices?: { text: string; next: string }[]
  next?: string
}
