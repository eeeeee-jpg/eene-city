import { SRGBColorSpace, type Texture, TextureLoader } from 'three'
import { VENDING_TEXT as T, WRAPPERS } from '../../data/spaces/vending'
import type { PortfolioId } from '../../data/types'

/**
 * 초콜릿 포장 그림. 옛 초콜릿 포장(사용자가 준 참조 2장)처럼 두세 가지 색 인쇄, 겹테두리, 띠 글자.
 * 프로젝트마다 색과 가운데 그림만 다르다. SVG로 그려 텍스처로 쓴다. 글은 src/data/spaces/vending.ts 에 있다.
 * shortcut: 임시 그림이다. 프로젝트 대표 이미지를 받으면 그림 자리(ART)를 그 이미지로 바꾼다
 */
const W = 600
const H = 1080

interface Look {
  ink: string
  paper: string
  acc: string
  /** 가운데 그림. 400×360 칸 안에 그린다 */
  art: (c: { ink: string; paper: string; acc: string }) => string
}

const star = (x: number, y: number, r: number, fill: string) =>
  `<path d="M${x} ${y - r} L${x + r * 0.28} ${y - r * 0.28} L${x + r} ${y} L${x + r * 0.28} ${y + r * 0.28} L${x} ${y + r} L${x - r * 0.28} ${y + r * 0.28} L${x - r} ${y} L${x - r * 0.28} ${y - r * 0.28} Z" fill="${fill}"/>`

/** 만년필: (0,0)이 펜촉 끝, 오른쪽 위로 뻗는다 */
const pen = (ink: string, acc: string, paper: string) =>
  `<g><path d="M0 0 L26 -8 L34 -30 L12 -22 Z" fill="${acc}"/><path d="M0 0 L22 -16" stroke="${paper}" stroke-width="2"/>
  <path d="M12 -22 L34 -30 L150 -146 L128 -138 Z" fill="${ink}"/><path d="M128 -138 L150 -146 L166 -162 L144 -154 Z" fill="${acc}"/></g>`

const LOOKS: Record<PortfolioId, Look> = {
  // 법원 건물과 법봉, 서명은 만년필
  'love-court': {
    ink: '#8a1c2c',
    paper: '#f6dcc8',
    acc: '#c9973a',
    art: ({ ink, paper, acc }) => `
      <path d="M60 110 L200 34 L340 110 Z" fill="${ink}"/><circle cx="200" cy="82" r="14" fill="${paper}"/>
      <rect x="52" y="110" width="296" height="20" fill="${ink}"/>
      ${[0, 1, 2, 3, 4].map((i) => `<rect x="${76 + i * 56}" y="138" width="24" height="104" fill="${ink}"/><rect x="${70 + i * 56}" y="130" width="36" height="10" fill="${ink}"/>`).join('')}
      <rect x="52" y="242" width="296" height="16" fill="${ink}"/><rect x="30" y="258" width="340" height="14" fill="${ink}"/>
      <g transform="translate(292 236) rotate(-38)"><rect x="-46" y="-26" width="92" height="52" rx="8" fill="${acc}" stroke="${ink}" stroke-width="6"/>
      <rect x="-9" y="26" width="18" height="96" rx="6" fill="${acc}" stroke="${ink}" stroke-width="6"/></g>
      <path d="M40 330 q20 -30 40 0 t40 0 t40 0 q14 -18 30 -4" fill="none" stroke="${ink}" stroke-width="5" stroke-linecap="round"/>
      <g transform="translate(196 322) scale(0.8)">${pen(ink, acc, paper)}</g>`,
  },
  // 비행접시와 빛기둥 속 친구
  'alien-friend': {
    ink: '#1f5a63',
    paper: '#f3ead2',
    acc: '#e2553d',
    art: ({ ink, paper, acc }) => `
      <path d="M130 150 L270 150 L340 350 L60 350 Z" fill="${acc}" opacity="0.3"/>
      <path d="M130 118 a70 62 0 0 1 140 0 Z" fill="${acc}" stroke="${ink}" stroke-width="6"/>
      <ellipse cx="200" cy="130" rx="150" ry="36" fill="${ink}"/>
      ${[-100, -50, 0, 50, 100].map((d) => `<circle cx="${200 + d}" cy="${134 + (Math.abs(d) === 100 ? -6 : 0)}" r="9" fill="${paper}"/>`).join('')}
      <ellipse cx="200" cy="290" rx="44" ry="50" fill="${ink}"/><circle cx="184" cy="280" r="11" fill="${paper}"/><circle cx="216" cy="280" r="11" fill="${paper}"/>
      <path d="M186 310 q14 12 28 0" fill="none" stroke="${paper}" stroke-width="4" stroke-linecap="round"/>
      ${star(52, 60, 22, acc)}${star(350, 40, 16, ink)}${star(330, 230, 12, acc)}${star(70, 220, 14, ink)}`,
  },
  // 달 아래 빈 의자 하나
  godok: {
    ink: '#1d2a4d',
    paper: '#e9e2d0',
    acc: '#d9a441',
    art: ({ ink, paper, acc }) => `
      <circle cx="270" cy="96" r="70" fill="${acc}"/><circle cx="298" cy="78" r="62" fill="${paper}"/>
      ${star(90, 60, 14, ink)}${star(150, 130, 9, ink)}${star(60, 170, 8, acc)}
      <rect x="20" y="318" width="360" height="8" fill="${ink}"/>
      <g fill="none" stroke="${ink}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round">
      <path d="M160 318 L160 180 M160 250 L240 250 L240 318 M160 190 L160 180"/></g>
      <rect x="150" y="170" width="20" height="90" rx="6" fill="${ink}"/><rect x="150" y="240" width="100" height="18" rx="6" fill="${ink}"/>`,
  },
  // 카세트테이프
  'senior-club': {
    ink: '#c23b2e',
    paper: '#dff0e4',
    acc: '#2f6b5a',
    art: ({ ink, paper, acc }) => `
      <rect x="40" y="70" width="320" height="210" rx="18" fill="${ink}"/>
      <rect x="66" y="92" width="268" height="118" rx="10" fill="${paper}"/>
      <rect x="66" y="92" width="268" height="26" fill="${acc}"/>
      <rect x="120" y="132" width="160" height="62" rx="31" fill="${ink}"/>
      ${[152, 248].map((x) => `<circle cx="${x}" cy="163" r="24" fill="${paper}"/><circle cx="${x}" cy="163" r="9" fill="${ink}"/>`).join('')}
      <path d="M110 280 L130 232 L270 232 L290 280 Z" fill="${acc}"/>
      <circle cx="160" cy="258" r="7" fill="${paper}"/><circle cx="240" cy="258" r="7" fill="${paper}"/>
      ${star(60, 320, 14, acc)}${star(340, 320, 14, acc)}${star(200, 326, 18, ink)}`,
  },
  // 초록 원형 상표와 커피잔. 실제 상표 그림은 쓰지 않는다
  'starbucks-ux': {
    ink: '#0b6b46',
    paper: '#f4efe2',
    acc: '#0b6b46',
    art: ({ ink, paper }) => `
      <circle cx="200" cy="180" r="168" fill="${ink}"/><circle cx="200" cy="180" r="140" fill="none" stroke="${paper}" stroke-width="5"/>
      <circle cx="200" cy="180" r="108" fill="${paper}"/>
      ${star(200, 62, 14, paper)}${star(200, 298, 14, paper)}${star(82, 180, 14, paper)}${star(318, 180, 14, paper)}
      <path d="M150 140 L250 140 L238 250 L162 250 Z" fill="${ink}"/><rect x="142" y="124" width="116" height="18" rx="6" fill="${ink}"/>
      <rect x="160" y="170" width="80" height="44" fill="${paper}"/><circle cx="200" cy="192" r="14" fill="${ink}"/>
      <path d="M180 112 q-10 -14 0 -26 M200 112 q-10 -14 0 -26 M220 112 q-10 -14 0 -26" fill="none" stroke="${ink}" stroke-width="5" stroke-linecap="round"/>`,
  },
  // 없는 회사의 사옥
  'no-such-company': {
    ink: '#6b4a12',
    paper: '#f5e3b3',
    acc: '#c0392b',
    art: ({ ink, paper, acc }) => `
      <rect x="110" y="96" width="180" height="250" fill="${ink}"/><rect x="96" y="84" width="208" height="16" fill="${ink}"/>
      ${[0, 1, 2, 3].map((r) => [0, 1, 2].map((c) => `<rect x="${130 + c * 52}" y="${118 + r * 50}" width="36" height="30" fill="${r === 1 && c === 1 ? acc : paper}"/>`).join('')).join('')}
      <rect x="180" y="312" width="40" height="34" fill="${paper}"/>
      <rect x="40" y="346" width="320" height="8" fill="${ink}"/>
      <text x="200" y="72" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="84" fill="${acc}">?</text>
      <path d="M60 346 L60 250 M48 262 a12 26 0 1 1 24 0 a12 26 0 1 1 -24 0" fill="${ink}" stroke="${ink}" stroke-width="6"/>
      <path d="M340 346 L340 270 M328 280 a12 22 0 1 1 24 0 a12 22 0 1 1 -24 0" fill="${ink}" stroke="${ink}" stroke-width="6"/>`,
  },
  // 눈 달린 쓰레기통
  gamss: {
    ink: '#1e55b3',
    paper: '#f4f0e4',
    acc: '#e2553d',
    art: ({ ink, paper, acc }) => `
      <path d="M96 150 L304 150 L282 346 L118 346 Z" fill="${ink}"/>
      ${[150, 200, 250].map((x) => `<rect x="${x - 5}" y="176" width="10" height="146" rx="5" fill="${paper}" opacity="0.55"/>`).join('')}
      <rect x="76" y="124" width="248" height="30" rx="12" fill="${ink}"/>
      ${[160, 240].map((x) => `<circle cx="${x}" cy="92" r="36" fill="${paper}" stroke="${ink}" stroke-width="8"/><circle cx="${x + 8}" cy="98" r="14" fill="#111"/>`).join('')}
      <path d="M40 330 l16 -22 l22 6 l10 24 l-18 14 l-24 -4 Z" fill="${acc}"/>
      <path d="M326 318 l20 -14 l20 12 l2 24 l-24 10 l-18 -12 Z" fill="${acc}"/>
      ${star(52, 110, 14, acc)}${star(350, 70, 12, acc)}`,
  },
  // 글자만 크게
  offdot: {
    ink: '#141414',
    paper: '#f7c9d4',
    acc: '#e0245e',
    art: ({ ink, paper, acc }) => {
      const t = WRAPPERS.offdot.title
      const big = (y: number, s: string) =>
        `<text x="200" y="${y}" text-anchor="middle" font-family="Impact, 'Arial Black', sans-serif" font-size="176" textLength="330" lengthAdjust="spacingAndGlyphs" fill="${ink}">${s}</text>`
      return `<circle cx="200" cy="180" r="172" fill="${acc}"/><circle cx="200" cy="180" r="150" fill="none" stroke="${paper}" stroke-width="4"/>
      ${big(170, t.slice(0, 3))}${big(322, t.slice(3))}<circle cx="352" cy="306" r="20" fill="${paper}"/>`
    },
  },
  // 증기기관차
  detour: {
    ink: '#b3261e',
    paper: '#f3e7c9',
    acc: '#1d2a4d',
    art: ({ ink, paper, acc }) => `
      <circle cx="120" cy="60" r="30" fill="${acc}" opacity="0.35"/><circle cx="170" cy="40" r="22" fill="${acc}" opacity="0.3"/><circle cx="214" cy="30" r="15" fill="${acc}" opacity="0.25"/>
      <rect x="86" y="96" width="34" height="64" fill="${acc}"/><rect x="76" y="86" width="54" height="16" rx="4" fill="${acc}"/>
      <rect x="60" y="160" width="200" height="104" rx="20" fill="${ink}"/>
      <rect x="240" y="100" width="110" height="164" rx="10" fill="${ink}"/><rect x="262" y="124" width="66" height="58" fill="${paper}"/>
      <rect x="226" y="88" width="138" height="18" rx="6" fill="${acc}"/>
      <path d="M60 264 L20 300 L60 300 Z" fill="${acc}"/>
      ${[110, 190, 296].map((x, i) => `<circle cx="${x}" cy="286" r="${i === 2 ? 42 : 34}" fill="${acc}"/><circle cx="${x}" cy="286" r="12" fill="${paper}"/>`).join('')}
      <rect x="104" y="280" width="196" height="12" rx="6" fill="${paper}"/>
      <rect x="10" y="328" width="380" height="10" fill="${ink}"/>`,
  },
  // 종이 한 장과 만년필
  resume: {
    ink: '#222222',
    paper: '#efe6d2',
    acc: '#b3261e',
    art: ({ ink, paper, acc }) => `
      <path d="M90 30 L270 30 L320 80 L320 340 L90 340 Z" fill="${paper}" stroke="${ink}" stroke-width="8" stroke-linejoin="round"/>
      <path d="M270 30 L270 80 L320 80" fill="none" stroke="${ink}" stroke-width="8" stroke-linejoin="round"/>
      <circle cx="150" cy="110" r="30" fill="${ink}"/><rect x="196" y="92" width="84" height="12" fill="${ink}"/><rect x="196" y="116" width="60" height="10" fill="${acc}"/>
      ${[170, 200, 230, 260, 290].map((y, i) => `<rect x="118" y="${y}" width="${[170, 150, 174, 120, 160][i]}" height="10" fill="${i === 3 ? acc : ink}" opacity="0.8"/>`).join('')}
      <g transform="translate(250 330)">${pen(ink, acc, paper)}</g>`,
  },
}

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;')
const SERIF = "Georgia, 'Times New Roman', 'Malgun Gothic', serif"

/** 가운데 정렬 글. 칸보다 길면 칸 폭에 맞춰 줄인다 */
function text(
  x: number,
  y: number,
  s: string,
  size: number,
  max: number,
  fill: string,
  spacing = 2,
) {
  const wide =
    [...s].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2e80 ? 1 : 0.66), 0) * size +
    s.length * spacing
  const fit = wide > max ? ` textLength="${max}" lengthAdjust="spacingAndGlyphs"` : ''
  return `<text x="${x}" y="${y}" text-anchor="middle" font-family="${SERIF}" font-weight="700" font-size="${size}" letter-spacing="${spacing}" fill="${fill}"${fit}>${esc(s)}</text>`
}

export function wrapperSvg(id: PortfolioId): string {
  const { ink, paper, acc, art } = LOOKS[id]
  const { title, flavor, lines } = WRAPPERS[id]
  const stripes = (x: number) =>
    Array.from(
      { length: 6 },
      (_, i) =>
        `<rect x="${x + i * 9}" y="356" width="4" height="372" fill="${ink}" opacity="0.5"/>`,
    ).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W * 1.5}" height="${H * 1.5}" viewBox="0 0 ${W} ${H}">
  <rect width="${W}" height="${H}" fill="${paper}"/>
  <rect x="16" y="16" width="${W - 32}" height="${H - 32}" rx="30" fill="none" stroke="${ink}" stroke-width="16"/>
  <rect x="42" y="42" width="${W - 84}" height="${H - 84}" rx="18" fill="none" stroke="${ink}" stroke-width="4"/>
  ${text(W / 2, 104, T.the, 34, 200, ink, 8)}
  <rect x="64" y="124" width="${W - 128}" height="116" rx="22" fill="${paper}" stroke="${ink}" stroke-width="6"/>
  <rect x="76" y="136" width="${W - 152}" height="92" rx="14" fill="none" stroke="${ink}" stroke-width="2"/>
  ${text(W / 2, 206, title, 64, W - 190, ink, 3)}
  <rect x="96" y="262" width="${W - 192}" height="66" rx="33" fill="${ink}"/>
  ${text(W / 2, 308, flavor, 34, W - 250, paper, 4)}
  ${stripes(60)}${stripes(W - 60 - 49)}
  <g transform="translate(100 362)">${art({ ink, paper, acc })}</g>
  <rect x="80" y="748" width="${W - 160}" height="76" rx="38" fill="${ink}"/>
  ${text(W / 2, 802, T.chocolate, 44, W - 230, paper, 6)}
  ${text(W / 2, 892, lines[0], 48, W - 150, ink)}
  ${text(W / 2, 932, lines[1], 22, W - 150, ink, 5)}
  ${text(W / 2, 988, lines[2], 48, W - 150, ink)}
  <text x="78" y="1030" font-family="${SERIF}" font-weight="700" font-size="20" fill="${ink}">${T.weight[0]}</text>
  <text x="${W - 78}" y="1030" text-anchor="end" font-family="${SERIF}" font-weight="700" font-size="20" fill="${ink}">${T.weight[1]}</text>
</svg>`
}

/** 빈 칸에 거는 SOLD OUT 표. 색은 준비 중 팻말과 같은 토큰을 쓴다 */
export function soldTexture(): Texture {
  const css = getComputedStyle(document.documentElement)
  const paper = css.getPropertyValue('--sign-paper').trim()
  const red = css.getPropertyValue('--sign-red').trim()
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="280" viewBox="0 0 600 280">
  <rect width="600" height="280" rx="24" fill="${paper}"/>
  <rect x="16" y="16" width="568" height="248" rx="14" fill="none" stroke="${red}" stroke-width="12"/>
  ${text(300, 176, T.sold, 96, 500, red, 6)}
</svg>`
  const tex = new TextureLoader().load(
    `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`,
  )
  tex.colorSpace = SRGBColorSpace
  tex.anisotropy = 8
  return tex
}

/** 은박 몸통의 옆면과 뒷면 색 */
export const FOIL_COLOR = '#c4c6c8'
/** 띠지의 옆면과 뒷면: 종이 색. 준비 중 팻말과 같은 토큰 */
export const sleevePaper = () =>
  getComputedStyle(document.documentElement).getPropertyValue('--sign-paper').trim()

let foil: Texture | undefined
/** 은박 몸통의 앞면. assets-src/blend/chocolate-bar.blend 를 띠지 없이 정면으로 렌더한 것 (모서리 바깥은 투명) */
export function foilTexture(): Texture {
  if (!foil) {
    foil = new TextureLoader().load('/vending/foil.webp')
    foil.colorSpace = SRGBColorSpace
    foil.anisotropy = 8
  }
  return foil
}

/** 띠지 앞면 그림 (50:72). 원본은 assets-src/chocolate. 없는 프로젝트는 임시 SVG 포장을 쓴다 */
const PHOTO: Partial<Record<PortfolioId, string>> = {
  offdot: '/vending/offdot.webp',
  gamss: '/vending/gamss.webp',
  'no-such-company': '/vending/no-such-company.webp',
  'love-court': '/vending/love-court.webp',
  'alien-friend': '/vending/alien-friend.webp',
  'starbucks-ux': '/vending/starbucks-ux.webp',
}

export function wrapperTexture(id: PortfolioId): Texture {
  const tex = new TextureLoader().load(
    PHOTO[id] ?? `data:image/svg+xml;charset=utf-8,${encodeURIComponent(wrapperSvg(id))}`,
  )
  tex.colorSpace = SRGBColorSpace
  tex.anisotropy = 8
  return tex
}
