import { PORTFOLIO_TEXT as T } from '../../data/portfolio'
import './case-hud.css'

/**
 * 패널 왼쪽 가장자리 가운데에 붙는 두 단추. «: 화면 전체로 펼친다. »: 펼친 상태면 접고, 아니면 닫는다.
 * 자리는 패널 너비(--panel-w, 자판기는 --page-w)를 따라간다
 */
export function PanelTabs({
  wide,
  onWide,
  onClose,
}: {
  wide: boolean
  onWide: (wide: boolean) => void
  onClose: () => void
}) {
  return (
    <div className={wide ? 'panel-tabs panel-tabs-wide' : 'panel-tabs'}>
      {!wide && (
        <button aria-label={T.expand} title={T.expand} onClick={() => onWide(true)}>
          «
        </button>
      )}
      <button
        aria-label={wide ? T.collapse : T.close}
        title={wide ? T.collapse : T.close}
        onClick={() => (wide ? onWide(false) : onClose())}
      >
        »
      </button>
    </div>
  )
}
