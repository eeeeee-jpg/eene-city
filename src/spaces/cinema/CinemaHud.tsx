import { type CSSProperties, useEffect } from 'react'
import { caseOf } from '../../data/portfolio'
import { CINEMA_TEXT as T } from '../../data/spaces/cinema'
import '../court/court.css'
import './cinema.css'
import { leaveTo } from '../Door'
import { CINEMA_DOORS, SCREEN_FILL, TOP_MARGIN } from './layout'
import { useCinemaStore } from './store'

const GAME = { '--fill': SCREEN_FILL, '--top': TOP_MARGIN } as CSSProperties

/**
 * 상영관 화면: 나가기. E나 클릭으로 들어온 광장의 영화관 문 앞에 돌아간다.
 * 예고편이 끝나면 스크린 자리에서 게임이 열려 화면 전체로 커진다. 게임 안에서는 키가 게임으로 가니 단추로 나간다
 */
export function CinemaHud() {
  const ended = useCinemaStore((s) => s.ended)
  const game = caseOf('alien-friend')?.links?.[0]
  const from = new URLSearchParams(location.search).get('from') ?? 'plaza'
  useEffect(() => {
    const key = (e: KeyboardEvent) => e.code === 'KeyE' && leaveTo(CINEMA_DOORS, from)
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [from])
  return (
    <div className="court-hud">
      {ended && game && (
        <iframe className="cinema-game" style={GAME} src={game.url} title={game.label} />
      )}
      <button className="court-stand" onClick={() => leaveTo(CINEMA_DOORS, from)}>
        <kbd>E</kbd> {T.exit}
      </button>
    </div>
  )
}
