import { useEffect, useState, type SyntheticEvent } from 'react'
import { isTouch } from '../../core/quality'
import { COURT_TEXT as T } from '../../data/spaces/court'
import { useCityStore } from '../../stores/cityStore'
import './court.css'
import { leaveTo } from '../Door'
import { COURT_DOORS } from './doors'
import { ORIGINAL_URL } from './embed'
import { useTrialStore } from './trialStore'

/** 법정 화면: 걸어 다닐 때의 안내, 앉으면 원작 재판 */
export function TrialHud() {
  const phase = useTrialStore((s) => s.phase)
  const nearby = useTrialStore((s) => s.near)
  const from = new URLSearchParams(location.search).get('from') ?? 'plaza-ref'
  const [touch] = useState(isTouch)

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.code !== 'KeyE') return
      const s = useTrialStore.getState()
      if (s.phase !== 'walking') return
      if (s.near === 'seat') s.sit()
      else if (s.near === 'exit') leave(from)
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [from])

  if (phase === 'trial') return <Trial />
  return (
    <div className="court-hud">
      {/* 손가락으로는 좁은 통로를 걸어 자리까지 가기 어렵다: 어디서든 바로 앉게 한다 */}
      {(nearby === 'seat' || touch) && (
        <Prompt label={T.sit} onClick={useTrialStore.getState().sit} />
      )}
      {nearby === 'exit' && <Prompt label={T.exit} onClick={() => leave(from)} />}
      {nearby !== 'seat' && !touch && <p className="court-hint">{T.sitHint}</p>}
    </div>
  )
}

const leave = (from: string) => leaveTo(COURT_DOORS, from)

function Prompt({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <button className="court-prompt" onClick={onClick}>
      <kbd>E</kbd>
      {label}
    </button>
  )
}

/** 일어나면 사건 기록(케이스 패널)을 연다 */
function stand() {
  useTrialStore.getState().stand()
  useCityStore.getState().openPanel('love-court')
}

/**
 * 배심원석에 앉으면 원작 연애재판 사이트가 그대로 화면에 뜬다 (2026-12-22 사용자 지시).
 * 전에는 2D 법정을 가리고 3D 법정과 섞었다. 그 다리(embed.ts 의 EMBED_CSS, live)는 지우지 않고 남겼다
 */
function Trial() {
  const [ready, setReady] = useState(false)

  const loaded = (e: SyntheticEvent<HTMLIFrameElement>) => {
    const win = e.currentTarget.contentWindow as Window & typeof globalThis
    win.addEventListener('keydown', (k) => k.key === 'Escape' && stand())
    win.focus()
    setReady(true)
  }

  return (
    <div className="court-hud court-site">
      <iframe
        className="court-original"
        src={ORIGINAL_URL}
        title={T.title}
        allow="autoplay"
        onLoad={loaded}
        style={{ visibility: ready ? 'visible' : 'hidden' }}
      />
      <button className="court-stand" onClick={stand}>
        {T.stand}
      </button>
    </div>
  )
}
