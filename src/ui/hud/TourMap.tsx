import { useEffect, useState } from 'react'
import { caseOf } from '../../data/portfolio'
import {
  TOUR_FOUNTAIN,
  TOUR_KEYS,
  TOUR_KEYS_TOUCH,
  TOUR_START,
  TOUR_STOPS,
  TOUR_TEXT as T,
  TOUR_TIPS,
  TOUR_TIPS_TOUCH,
} from '../../data/tour'
import { isTouch } from '../../core/quality'
import { startedAt } from '../../sandbox/start'
import { INTRO_DONE } from '../../spaces/plaza/introPose'
import { ART, Frame, Land } from './TourArt'
import './tour-map.css'

/**
 * 지도는 옆으로 눕혀 그린다. 걷는 방향(북쪽)이 오른쪽, 바다가 왼쪽이다.
 * 도시 좌표 (x, z) -> 지도 좌표 (-z, x)
 */
const sx = (z: number) => -z
const [startX, startY] = [sx(TOUR_START[1]), TOUR_START[0]]

/**
 * 투어맵. 도시에 입장하면 바로 펴져 있고, 접으면 왼쪽 아래 단추로 남는다. M으로 여닫고, 입장권 바깥을 누르면 접힌다.
 * 왼쪽은 그림 지도와 자리 설명, 오른쪽(입장권 꼬리)은 사이트 이용 안내다.
 * 건물에서 나올 때(?at 으로 자리를 정해 들어올 때)는 접힌 채로 시작한다
 */
export function TourMap() {
  const [state, setState] = useState<'open' | 'closing' | 'closed'>(
    // 입장 인트로(차를 타고 들어오는 장면)를 가리지 않게, 차에서 내린 뒤에 뜬다. 인트로가 없으면 바로 뜬다
    !startedAt && matchMedia('(prefers-reduced-motion: reduce)').matches
      ? 'open'
      : 'closed',
  )
  const fold = () => setState((s) => (s === 'open' ? 'closing' : s))

  useEffect(() => {
    const open = () => setState('open')
    window.addEventListener(INTRO_DONE, open)
    return () => window.removeEventListener(INTRO_DONE, open)
  }, [])

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.code === 'KeyM') {
        // 마우스로 시점을 돌리는 중이면 커서가 없다
        document.exitPointerLock()
        setState((s) => (s === 'closed' ? 'open' : s === 'open' ? 'closing' : s))
      } else if (e.code === 'Escape') fold()
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [])

  if (state === 'closed')
    return (
      <div className="tour">
        <button
          className="tour-icon"
          aria-label={T.label}
          onClick={() => setState('open')}
        >
          {T.open} <kbd>M</kbd>
        </button>
      </div>
    )

  return (
    <div
      className={`tour tour-open${state === 'closing' ? ' tour-closing' : ''}`}
      onPointerDown={(e) => e.target === e.currentTarget && fold()}
    >
      <section
        className="tour-card"
        aria-label={T.label}
        onAnimationEnd={(e) =>
          state === 'closing' && e.target === e.currentTarget && setState('closed')
        }
      >
        <div className="tour-main">
          <figure className="tour-map">
            <svg viewBox="-68 -37 126 74" role="img" aria-label={T.label}>
              <Land sea={T.sea} fountain={TOUR_FOUNTAIN} />
              <path className="map-route" d={`M${startX} ${startY} H9`} />
              <path className="map-arrow" d="M12.5 0 l-4 -2 v4 z" />
              <circle className="map-dot" cx={startX} cy={startY} r="1.3" />
              <text className="map-here" x={startX + 1.6} y={startY + 3.4}>
                {T.here}
              </text>
              {TOUR_STOPS.map((s, i) => {
                const art = ART[s.id ?? 'vending'] ?? ART.vending!
                // 건물은 그림이 정한 x 와 블록의 길 쪽 땅에, 물건은 at 을 왼쪽 아래로 놓는다
                const X = art.x ?? sx(s.at[1])
                const Y = (s.block ? s.block[2] : s.at[0]) + (art.dy ?? 0)
                return (
                  <g key={s.place} transform={`translate(${X} ${Y})`}>
                    {art.draw ? (
                      art.draw()
                    ) : (
                      <image
                        href={`/tour/${art.src}.webp`}
                        y={-art.h}
                        width={art.w}
                        height={art.h}
                      />
                    )}
                    {s.block && !ready(s) && (
                      <g
                        className="map-stamp"
                        transform={`translate(${art.w / 2} ${-art.h * 0.45}) rotate(-6)`}
                      >
                        <rect x="-9" y="-1.7" width="18" height="3.4" rx="0.4" />
                        <text>{T.pending}</text>
                      </g>
                    )}
                    {/* 번호와 이름: 건물은 지붕 왼쪽 위, 물건은 머리 위에 번호만 */}
                    <g
                      transform={
                        s.block
                          ? `translate(1.4 ${-art.h - 1.6})`
                          : `translate(${art.num ?? Math.min(art.w / 2, 4)} ${-art.h - 2.6})`
                      }
                    >
                      {s.block && (
                        <text className="map-tag" x="3.2" y="0.1">
                          {s.place}
                        </text>
                      )}
                      <circle className="map-num" r="2.2" />
                      <text className="map-num-text" y="0.1">
                        {i + 1}
                      </text>
                    </g>
                  </g>
                )
              })}
              <Frame />
            </svg>
          </figure>
          <ol className="tour-stops" aria-label={T.stopsTitle}>
            {TOUR_STOPS.map((s, i) => (
              <li key={s.place} className={ready(s) ? undefined : 'tour-off'}>
                <i>{i + 1}</i>
                <b>{s.place}</b>
                <span>{ready(s) ? s.work : T.pending}</span>
              </li>
            ))}
          </ol>
        </div>
        <aside className="tour-stub">
          <small className="tour-kicker">{T.kicker}</small>
          <h1>{T.title}</h1>
          <em>{T.tagline}</em>
          <p className="tour-intro">{T.intro}</p>
          <h2>{T.keysTitle}</h2>
          <dl className="tour-keys">
            {(isTouch() ? TOUR_KEYS_TOUCH : TOUR_KEYS).map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v}</dd>
              </div>
            ))}
          </dl>
          <h2>{T.tipsTitle}</h2>
          <ul className="tour-tips">
            {(isTouch() ? TOUR_TIPS_TOUCH : TOUR_TIPS).map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
          <button className="tour-start" onClick={fold}>
            {T.start}
          </button>
        </aside>
      </section>
    </div>
  )
}

type Stop = (typeof TOUR_STOPS)[number]

/** 볼 것이 있는 자리인가. 작업이 정해지지 않은 자리(자판기)는 언제나 있다 */
function ready(s: Stop) {
  const c = s.id && caseOf(s.id)
  return !s.id || !!(c && (c.body || c.links))
}
