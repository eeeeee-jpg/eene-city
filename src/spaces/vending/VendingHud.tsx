import { useEffect, useState } from 'react'
import { caseOf } from '../../data/portfolio'
import { VENDING_TEXT as T } from '../../data/spaces/vending'
import { useVendingStore } from './store'
import { PanelTabs } from '../../ui/hud/PanelTabs'
import './vending.css'

/**
 * 자판기 화면의 안내 한 줄과 프로젝트 페이지.
 * 초콜릿이 나오면 다른 단계 없이 그 프로젝트의 내용을 바로 보여 준다. Esc나 단추로 자판기에 돌아간다.
 * PDF 링크가 있는 프로젝트는 그 PDF를 페이지 안에 띄운다. 페이지 왼쪽 단추로 화면 전체로 펼치고 접는다
 */
export function VendingHud({ city = false }: { city?: boolean }) {
  const picked = useVendingStore((s) => s.picked)
  const phase = useVendingStore((s) => s.phase)
  const back = useVendingStore((s) => s.back)
  const focused = useVendingStore((s) => s.focused)
  const leave = useVendingStore((s) => s.leave)
  const shown = phase === 'page' && picked ? caseOf(picked) : undefined
  // 패널 안에 띄울 것: 직접 써 보는 앱(embed)이나 PDF
  const pdf = shown?.embed ?? shown?.links?.find((l) => l.url.endsWith('.pdf'))?.url
  // 펼친 프로젝트의 id. 다른 것을 뽑으면 저절로 접힌 상태로 돌아온다
  const [wideId, setWideId] = useState<string | null>(null)
  const wide = !!shown && wideId === shown.id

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
        <PanelTabs
          wide={wide}
          onWide={(w) => setWideId(w ? shown.id : null)}
          onClose={back}
        />
      )}
      {shown && (
        <article
          className={[
            'vending-page',
            wide && 'vending-page-wide',
            pdf && 'vending-page-pdf',
          ]
            .filter(Boolean)
            .join(' ')}
          aria-label={shown.title}
        >
          <h1>{shown.title}</h1>
          {shown.summary && <p className="vending-summary">{shown.summary}</p>}
          {(shown.role || shown.period) && (
            <p className="vending-meta">
              {[shown.role, shown.period].filter(Boolean).join(' · ')}
            </p>
          )}
          {shown.links && (!pdf || shown.embed) && (
            <p className="vending-links">
              {shown.links.map((l) => (
                <a key={l.url} href={l.url} target="_blank" rel="noreferrer">
                  {l.label} ↗
                </a>
              ))}
            </p>
          )}
          {pdf ? (
            <iframe
              className="vending-pdf"
              src={shown.embed ?? `${pdf}#toolbar=0&navpanes=0&view=FitH`}
              title={shown.title}
            />
          ) : shown.body ? (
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
          {!pdf && <button onClick={back}>{T.back}</button>}
        </article>
      )}
    </div>
  )
}
