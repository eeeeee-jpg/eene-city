import { useEffect } from 'react'
import { caseOf } from '../../data/portfolio'
import { VENDING_TEXT as T } from '../../data/spaces/vending'
import { useVendingStore } from './store'
import './vending.css'

/**
 * 자판기 화면의 안내 한 줄과 프로젝트 페이지.
 * 초콜릿이 나오면 다른 단계 없이 그 프로젝트의 내용을 바로 보여 준다. Esc나 단추로 자판기에 돌아간다
 */
export function VendingHud({ city = false }: { city?: boolean }) {
  const picked = useVendingStore((s) => s.picked)
  const phase = useVendingStore((s) => s.phase)
  const back = useVendingStore((s) => s.back)
  const focused = useVendingStore((s) => s.focused)
  const leave = useVendingStore((s) => s.leave)
  const shown = phase === 'page' && picked ? caseOf(picked) : undefined

  useEffect(() => {
    // 프로젝트 페이지가 열려 있으면 자판기로, 아니면 도시로 물러난다
    const key = (e: KeyboardEvent) =>
      e.code === 'Escape' &&
      (city && useVendingStore.getState().phase !== 'page' ? leave() : back())
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [back, leave, city])

  if (city && !focused) return null
  return (
    <div className={city ? 'vending-hud' : 'vending-hud vending-room'}>
      {city && !shown && (
        <button className="vending-leave" onClick={leave}>
          {T.leave}
        </button>
      )}
      {phase === 'idle' && <p className="vending-hint">{picked ? T.turn : T.pick}</p>}
      {shown && (
        <article className="vending-page" aria-label={shown.title}>
          <h1>{shown.title}</h1>
          {shown.summary && <p className="vending-summary">{shown.summary}</p>}
          {(shown.role || shown.period) && (
            <p className="vending-meta">
              {[shown.role, shown.period].filter(Boolean).join(' · ')}
            </p>
          )}
          {shown.body ? (
            shown.body
              .split('\n')
              .filter(Boolean)
              .map((block, i) =>
                block.startsWith('## ') ? (
                  <h2 key={i}>{block.slice(3)}</h2>
                ) : (
                  <p key={i}>{block}</p>
                ),
              )
          ) : (
            <p className="vending-soon">{T.soon}</p>
          )}
          {shown.links && (
            <p className="vending-links">
              {shown.links.map((l) => (
                <a key={l.url} href={l.url} target="_blank" rel="noreferrer">
                  {l.label} ↗
                </a>
              ))}
            </p>
          )}
          <button onClick={back}>{T.back}</button>
        </article>
      )}
    </div>
  )
}
