import type { ReactNode } from 'react'

/**
 * 투어맵의 그림. 그림 지도 포스터의 화풍을 따른다: 분홍 바탕, 갈색 손그림 선, 차분한 색면.
 * 건물과 물건은 실제 모델에서 뽑은 정면 그림(ART)이고, 땅과 산·나무·테두리는 여기서 그린다. 위가 -y.
 * 색은 tour-map.css 의 c-* 로만 칠한다
 */

function Billboard() {
  return (
    <>
      <rect className="c-line" x="1.5" y="-4" width="0.5" height="4" />
      <rect className="c-line" x="6" y="-4" width="0.5" height="4" />
      <rect className="c-blue" x="0" y="-9" width="8" height="5" />
      <path
        className="thin c-stroke-cream"
        d="M0.8 -8.1 h1.6 M5.6 -8.1 h1.6 M2.4 -6 h3.2 M0.8 -5 h2.4"
      />
    </>
  )
}

/**
 * 자리의 그림. 작업 id 로 고른다(id 없는 자리는 자판기).
 * src: public/tour 의 그림 이름. 실제 건물을 Blender 에서 정면으로, 평평한 빛과 갈색 외곽선으로 뽑은 것이다
 * (사진은 assets-src/shots/art). x: 그림 왼쪽의 지도 좌표(건물). w, h: 지도에서의 크기(m). dy: 땅을 옮기는 거리. num: 번호를 옆으로 미는 거리.
 * draw: 그림 파일 대신 직접 그리는 것(전광판: 웹에서만 블루스크린이라 모델에 없다)
 */
export const ART: Record<
  string,
  {
    src?: string
    x?: number
    w: number
    h: number
    dy?: number
    num?: number
    draw?: () => ReactNode
  }
> = {
  // 건물은 실제보다 1.25배(법원은 0.7배)로 그리고, 줄을 맞춰 x 를 따로 정했다: 그림 지도라 크게 보여야 한다
  'starbucks-ux': { src: 'cafe', x: -36, w: 24.25, h: 10.8 },
  'alien-friend': { src: 'cinema', x: -36.5, w: 29.2, h: 15.9, dy: -3 },
  'senior-club': { src: 'senior', x: -11, w: 20.25, h: 7.5 },
  godok: { src: 'museum', x: -6.5, w: 35.3, h: 13.05, dy: -3 },
  'no-such-company': { src: 'office', x: 12.5, w: 19.25, h: 10.8 },
  'love-court': { src: 'court', x: 28, w: 26.1, h: 23.1 },
  vending: { src: 'vending', w: 3.25, h: 5.55 },
  offdot: { src: 'adboard', w: 3.3, h: 6.7 },
  resume: { w: 8, h: 9, num: 0.5, draw: Billboard },
  detour: { src: 'train', w: 17, h: 9.2 },
}

function Mount(p: { x: number; y: number; w: number; h: number; c?: string }) {
  const { x, y, w, h } = p
  return (
    <>
      <path
        className={p.c ?? 'c-mauve'}
        d={`M${x} ${y} l${w / 2} ${-h} l${w / 2} ${h} z`}
      />
      <path
        className="c-cream"
        d={`M${x + w / 2} ${y - h} l${w * 0.15} ${h * 0.3} l${-w * 0.07} ${-h * 0.07} l${-w * 0.08} ${h * 0.09} l${-w * 0.08} ${-h * 0.08} l${-w * 0.07} ${h * 0.06} z`}
      />
    </>
  )
}

function Pine({ x, y }: { x: number; y: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect className="c-brick" x="-0.2" y="-0.8" width="0.4" height="0.8" />
      <path className="c-pine" d="M-1.3 -0.8 L0 -2.6 L1.3 -0.8 z" />
      <path className="c-pine" d="M-1 -2 L0 -3.6 L1 -2 z" />
      <path className="c-pine" d="M-0.7 -3.1 L0 -4.4 L0.7 -3.1 z" />
    </g>
  )
}

function Palm({ x, y }: { x: number; y: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <path
        className="c-sand"
        d="M-0.2 0 q0.25 -1.6 -0.05 -3.1 h0.4 q0.3 1.5 0.05 3.1 z"
      />
      {[-70, -30, 0, 30, 70].map((a) => (
        <ellipse
          key={a}
          className="c-grass"
          cx="0"
          cy="-1.2"
          rx="0.38"
          ry="1.2"
          transform={`translate(0 -3.1) rotate(${a})`}
        />
      ))}
    </g>
  )
}

/** 대로 양옆 야자수 자리 */
const PALMS = Array.from({ length: 9 }, (_, i) => -41 + i * 8)
/** 풀 포기 자리 */
const TUFTS: [number, number][] = [
  [-42, -22],
  [-38, -30],
  [-12, -30],
  [5, -29],
  [24, -22],
  [26, 14],
  [26, 30],
  [-40, 34.4],
  [-8, 35],
  [14, 35],
  [44, 22],
  [36, 30],
]

/** 땅: 바다와 모래, 산, 길, 나무, 분수, 테두리. route: 걷는 길의 시작 x */
export function Land({ sea, fountain }: { sea: string; fountain: [number, number] }) {
  const coast = 'q2.4 6.2 0 12.4 t0 12.4 t0 12.4 t0 12.4 t0 12.4 t0 12.4'
  return (
    <>
      <rect className="c-ground n" x="-67" y="-36" width="124" height="72" />
      {/* 뒤쪽 산 */}
      <Mount x={-44} y={-19} w={16} h={15} />
      <Mount x={-33} y={-19} w={13} h={11} c="c-rock" />
      <Mount x={-14} y={-19} w={17} h={16} c="c-rock" />
      <Mount x={-2} y={-19} w={13} h={12} />
      <Mount x={20} y={-16} w={15} h={18} />
      <Mount x={30} y={-10} w={16} h={22} c="c-rock" />
      <Mount x={42} y={-8} w={14} h={18} />
      <Mount x={38} y={36} w={18} h={13} c="c-rock" />
      {/* 바다 */}
      <path className="c-sand" d={`M-68 -37 H-53.6 ${coast} H-68 z`} />
      <path className="c-sea" d={`M-68 -37 H-55.6 ${coast} H-68 z`} />
      <path
        className="thin c-stroke-cream"
        d="M-65 -28 q1 -1 2 0 t2 0 M-63 -14 q1 -1 2 0 t2 0 M-66.2 -8 q0.8 -1 1.6 0 t1.6 0 M-59.6 12 q0.8 -1 1.6 0 t1.6 0 M-65 20 q1 -1 2 0 t2 0"
      />
      <text className="map-sea-name" transform="translate(-61.8 3) rotate(-90)">
        {sea}
      </text>
      {/* 돛단배 */}
      <path className="c-brick" d="M-64.6 -20 h4.4 l-0.9 1.3 h-2.6 z" />
      <path className="c-cream" d="M-62.6 -20.2 v-3.6 l2.2 3.6 z" />
      {/* 해안도로와 대로 */}
      <path
        className="c-cream"
        d="M-52 -37 H-45 V-5.5 H26 a5.5 5.5 0 0 1 0 11 H-45 V37 H-52 z"
      />
      <path className="map-dash" d="M-48.5 -35 V-8 M-48.5 8 V28" />
      {PALMS.flatMap((x) => [
        <Palm key={`n${x}`} x={x} y={-7.2} />,
        <Palm key={`s${x}`} x={x} y={11} />,
      ])}
      {[
        [-42, -15],
        [-40, -26],
        [25, -25],
        [-9, 36],
        [-5, 36],
        [26, 36],
        [30, 35],
        [35, 25],
        [54, 22],
        [50, 30],
        [32, 22],
      ].map(([x, y]) => (
        <Pine key={`${x},${y}`} x={x!} y={y!} />
      ))}
      <path
        className="thin"
        d={TUFTS.map(
          ([x, y]) => `M${x} ${y} l-0.4 -0.9 M${x} ${y} v-1.1 M${x} ${y} l0.4 -0.9`,
        ).join(' ')}
      />
      {/* 새 */}
      <path
        className="thin"
        d="M-30 -33 q0.6 -0.7 1.2 0 q0.6 -0.7 1.2 0 M8 -34 q0.5 -0.6 1 0 q0.5 -0.6 1 0 M-58 -32 q0.5 -0.6 1 0 q0.5 -0.6 1 0"
      />
      {/* 분수 */}
      <image
        href="/tour/fountain.webp"
        x={-fountain[1] - 4.4}
        y={fountain[0] - 2.6}
        width="8.8"
        height="5.1"
      />
    </>
  )
}

/** 장식 테두리: 청록 띠에 모서리 장식 */
export function Frame() {
  return (
    <>
      <rect className="map-frame" x="-67" y="-36" width="124" height="72" />
      <rect className="map-frame-in" x="-65.7" y="-34.7" width="121.4" height="69.4" />
      {[
        [-67, -36],
        [57, -36],
        [-67, 36],
        [57, 36],
        [-5, -36],
        [-5, 36],
      ].map(([x, y]) => (
        <g key={`${x},${y}`} transform={`translate(${x} ${y})`}>
          <rect
            className="c-brick"
            x="-1.3"
            y="-1.3"
            width="2.6"
            height="2.6"
            transform="rotate(45)"
          />
          <circle className="c-mustard" r="0.7" />
        </g>
      ))}
    </>
  )
}
