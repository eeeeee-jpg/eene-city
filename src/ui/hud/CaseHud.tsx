import { useEffect, useState } from 'react'
import { caseOf } from '../../data/portfolio'
import { useCityStore } from '../../stores/cityStore'
import { PanelTabs } from './PanelTabs'
import './case-hud.css'

/**
 * 어느 공간에서나 뜨는 케이스 패널. 건물이나 물건을 눌러 열고 Esc로 닫는다.
 * 작업 목록 단추(Tab)는 뺐다 (2026-12-23 사용자 지시)
 */
export function CaseHud() {
  const panel = useCityStore((s) => s.panel)
  const openPanel = useCityStore((s) => s.openPanel)
  const markSeen = useCityStore((s) => s.markSeen)
  const shown = panel && caseOf(panel)
  // 패널 안에 띄울 것: 직접 써 보는 앱(embed)이나 PDF
  const pdf = shown
    ? (shown.embed ?? shown.links?.find((l) => l.url.endsWith('.pdf'))?.url)
    : undefined
  // 크게 펼친 케이스의 id. 다른 케이스를 열면 접힌 상태로 시작한다
  const [wideId, setWideId] = useState<string | null>(null)
  const wide = !!shown && wideId === shown.id

  useEffect(() => {
    if (panel) markSeen(panel)
  }, [panel, markSeen])

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.code === 'Escape') openPanel(null)
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [openPanel])

  return (
    <div className="case-hud">
      {shown && (
        <PanelTabs
          wide={wide}
          onWide={(w) => setWideId(w ? shown.id : null)}
          onClose={() => openPanel(null)}
        />
      )}
      {shown && (
        <aside
          className={['case-panel', pdf && 'case-panel-pdf', wide && 'case-panel-wide']
            .filter(Boolean)
            .join(' ')}
          aria-label={shown.title}
        >
          <h1>{shown.title}</h1>
          <p className="case-summary">{shown.summary}</p>
          {(shown.role || shown.period) && (
            <p className="case-meta">
              {[shown.role, shown.period].filter(Boolean).join(' · ')}
            </p>
          )}
          {shown.links && (!pdf || shown.embed) && (
            <p className="case-links">
              {shown.links.map((l) => (
                <a key={l.url} href={l.url} target="_blank" rel="noreferrer">
                  {l.label} ↗
                </a>
              ))}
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
          {pdf && (
            <iframe
              className="case-pdf"
              src={shown.embed ?? `${pdf}#toolbar=0&navpanes=0&view=FitH`}
              title={shown.title}
            />
          )}
        </aside>
      )}
    </div>
  )
}
