import type { ComponentType } from 'react'
import type { PortfolioId, SpaceId } from '../data/types'

/**
 * 모든 공간이 지키는 계약. 공간 하나 = React Three Fiber 컴포넌트 하나.
 *
 * 조명(태양), 포그, 후처리, 품질 단계는 src/core/Stage가 깐다.
 * 공간은 자기 지오메트리와 인터랙션만 그린다.
 *
 * 케이스 패널과 자막은 useCityStore의 openPanel, showCaption을 부른다.
 *
 * 정리: 지오메트리와 머티리얼은 R3F가 언마운트 때 해제한다.
 * useGLTF·useKTX2로 받은 에셋은 캐시에 남으니, 공간을 나갈 때
 * core가 assets 목록으로 캐시를 비운다. 그래서 assets 목록이 정확해야 한다.
 */
export interface Space {
  readonly id: SpaceId
  /** 미니맵과 개발용 표시에 쓰는 이름 */
  readonly name: string
  /** 진입할 때 화면 하단에 뜨는 자막. 문자열은 src/data/에서 가져온다 */
  readonly caption: string
  /** 이 공간이 여는 포트폴리오 케이스. 없으면 null */
  readonly portfolio: PortfolioId | null
  /** public/ 기준 에셋 경로. 진입 전에 미리 받고, 나갈 때 캐시에서 비운다 */
  readonly assets: string[]
  /** 공간의 3D 내용. Stage 안에서 렌더된다 */
  readonly Scene: ComponentType
}

/** 공간 폴더의 index.ts는 Space를 default export 한다. */
export interface SpaceModule {
  default: Space
}
