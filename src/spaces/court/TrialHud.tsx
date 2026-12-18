import { useEffect, useState, type SyntheticEvent } from 'react'
import { COURT_TEXT as T } from '../../data/spaces/court'
import { useCityStore } from '../../stores/cityStore'
import './court.css'
import { COURT_DOORS, goTo } from './doors'
import { EMBED_CSS, live, ORIGINAL_URL, type Original } from './embed'
import { useTrialStore } from './trialStore'

/** 법정 화면: 걸어 다닐 때의 안내, 앉으면 원작 재판 */
export function TrialHud() {
  const phase = useTrialStore((s) => s.phase)
  const nearby = useTrialStore((s) => s.near)
  const from = new URLSearchParams(location.search).get('from') ?? 'plaza'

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
      {nearby === 'seat' && (
        <Prompt label={T.sit} onClick={useTrialStore.getState().sit} />
      )}
      {nearby === 'exit' && <Prompt label={T.exit} onClick={() => leave(from)} />}
      {nearby !== 'seat' && <p className="court-hint">{T.sitHint}</p>}
    </div>
  )
}

function leave(from: string) {
  const door = COURT_DOORS[from] ?? COURT_DOORS.plaza!
  goTo(from in COURT_DOORS ? from : 'plaza', { at: `${door.x},${door.z},${door.yaw}` })
}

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
 * 원작 재판을 그대로 띄운다. 2D 법정만 가려서 뒤의 3D 법정이 보이고,
 * 화면·대사·소리·진행(◀ ▶)은 전부 원작의 것이다.
 */
function Trial() {
  const [ready, setReady] = useState(false)
  useEffect(
    () => () => {
      live.original = null
    },
    [],
  )

  const loaded = (e: SyntheticEvent<HTMLIFrameElement>) => {
    const win = e.currentTarget.contentWindow as Window & typeof globalThis
    const style = win.document.createElement('style')
    style.textContent = EMBED_CSS
    win.document.head.append(style)
    // 원작의 최상위 const 는 window 에 붙지 않아서 그 문서 안에서 읽어 온다
    live.original = new win.Function(
      'return { els, AVATARS, court, closeup }',
    )() as Original
    win.addEventListener('keydown', (k) => k.key === 'Escape' && stand())
    win.focus()
    setReady(true)
  }

  return (
    <div className="court-hud">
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
