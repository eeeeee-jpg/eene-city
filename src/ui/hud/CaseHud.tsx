import { useEffect, useState } from 'react'
import { caseOf, PORTFOLIO, PORTFOLIO_TEXT as T } from '../../data/portfolio'
import { useCityStore } from '../../stores/cityStore'
import './case-hud.css'

/**
 * 어느 공간에서나 뜨는 작업 목록 버튼과 케이스 패널.
 * 걸어 다닐 시간이 없는 사람이 내용만 바로 볼 수 있게 한다. Tab으로 열고 Esc로 닫는다.
 */
export function CaseHud() {
  const [open, setOpen] = useState(false)
  const panel = useCityStore((s) => s.panel)
  const openPanel = useCityStore((s) => s.openPanel)
  const markSeen = useCityStore((s) => s.markSeen)
  const seen = useCityStore((s) => s.seen)
  const shown = panel && caseOf(panel)

  useEffect(() => {
    if (panel) markSeen(panel)
  }, [panel, markSeen])

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.code === 'Tab') {
        e.preventDefault()
        // 마우스로 시점을 돌리는 중이면 커서가 없다. 풀어 줘야 목록을 누를 수 있다
        document.exitPointerLock()
        setOpen((v) => !v)
      } else if (e.code === 'Escape') {
        setOpen(false)
        openPanel(null)
      }
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [openPanel])

  return (
    <div className="case-hud">
      <button className="case-toggle" aria-expanded={open} onClick={() => setOpen(!open)}>
        {T.list} <kbd>Tab</kbd>
      </button>
      {open && (
        <ul className="case-list">
          {PORTFOLIO.map((c) => (
            <li key={c.id}>
              <button
                disabled={!c.body}
                onClick={() => {
                  openPanel(c.id)
                  setOpen(false)
                }}
              >
                <b>{c.title}</b>
                <span>{c.body ? c.summary : T.pending}</span>
                {seen.includes(c.id) && <i aria-hidden>✓</i>}
              </button>
            </li>
          ))}
        </ul>
      )}
      {shown && (
        <aside className="case-panel" aria-label={shown.title}>
          <button className="case-close" onClick={() => openPanel(null)}>
            {T.close}
          </button>
          <h1>{shown.title}</h1>
          <p className="case-summary">{shown.summary}</p>
          {(shown.role || shown.period) && (
            <p className="case-meta">
              {[shown.role, shown.period].filter(Boolean).join(' · ')}
            </p>
          )}
          {shown.body
            .split('\n')
            .filter(Boolean)
            .map((block, i) =>
              block.startsWith('## ') ? (
                <h2 key={i}>{block.slice(3)}</h2>
              ) : (
                <p key={i}>{block}</p>
              ),
            )}
          {shown.links && (
            <p className="case-links">
              {shown.links.map((l) => (
                <a key={l.url} href={l.url} target="_blank" rel="noreferrer">
                  {l.label} ↗
                </a>
              ))}
            </p>
          )}
        </aside>
      )}
    </div>
  )
}
