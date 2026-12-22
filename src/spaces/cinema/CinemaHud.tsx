import { type CSSProperties, useEffect } from 'react'
import { caseOf } from '../../data/portfolio'
import { CINEMA_TEXT as T } from '../../data/spaces/cinema'
import '../court/court.css'
import './cinema.css'
import { leaveTo } from '../Door'
import { CINEMA_DOORS, SCREEN_FILL, TOP_MARGIN } from './layout'
import { useCinemaStore } from './store'

/** 스크린 자리. --sy 는 스크린 높이가 화면 높이에서 차지하는 비율이다 (창 크기를 바꾸면 조금 어긋난다) */
const GAME = {
  '--fill': SCREEN_FILL,
  '--top': TOP_MARGIN,
  '--sy': (SCREEN_FILL * innerWidth * 9) / 16 / innerHeight,
} as CSSProperties

/**
 * 상영관 화면: 나가기. E나 클릭으로 들어온 광장의 영화관 문 앞에 돌아간다.
 * 예고편이 끝나면 미리 불러 둔 게임이 스크린 자리에서 나타나 화면 전체로 커진다. 게임 안에서는 키가 게임으로 가니 단추로 나간다
 */
export function CinemaHud() {
  const ended = useCinemaStore((s) => s.ended)
  const end = useCinemaStore((s) => s.end)
  const game = caseOf('alien-friend')?.links?.[0]
  const from = new URLSearchParams(location.search).get('from') ?? 'plaza-ref'
  useEffect(() => {
    const key = (e: KeyboardEvent) => e.code === 'KeyE' && leaveTo(CINEMA_DOORS, from)
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [from])
  return (
    <div className="court-hud">
      {/* 예고편 동안 숨긴 채 미리 불러 둔다. 끝난 뒤에 불러오면 커지는 동안 버벅거린다 */}
      {game && (
        <iframe
          className={ended ? 'cinema-game cinema-game-on' : 'cinema-game'}
          style={GAME}
          src={game.url}
          title={game.label}
        />
      )}
      {/* 예고편을 건너뛰고 바로 본편(게임)으로. 스크린 오른쪽 아래 구석에 얹는다 */}
      {!ended && game && (
        <button className="cinema-skip" style={GAME} onClick={end}>
          {T.skip}
        </button>
      )}
      <button className="court-stand" onClick={() => leaveTo(CINEMA_DOORS, from)}>
        <kbd>E</kbd> {T.exit}
      </button>
    </div>
  )
}
