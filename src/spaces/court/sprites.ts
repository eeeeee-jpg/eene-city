import { CanvasTexture, NearestFilter, SRGBColorSpace } from 'three'

/**
 * 원작(assets-src/love-court/index.html)의 픽셀 아바타. 가로 12칸, 세로 16칸.
 * 원작은 SVG 사각형으로 그렸다. 같은 격자를 캔버스에 찍어 텍스처로 쓴다.
 * 글자 하나가 색 하나다. '.'은 투명.
 */
const W = 12
const H = 16

const SKIN = '#f1c9a0'
const EYE = '#222222'

const BACK = [
  '...hhhhhh...',
  '..hhhhhhhh..',
  '..hhhhhhhh..',
  '..hhhhhhhh..',
  '..hhhhhhhh..',
  '..shhhhhhs..',
  '...hhhhhh...',
  '....ssss....',
  '..cccccccc..',
  '.cccccccccc.',
  '.cccccccccc.',
  '.cccccccccc.',
  '.cccccccccc.',
  '.sccccccccs.',
  '..cccccccc..',
]

type Layers = string[][]

const JUDGE: Layers = [
  // 얼굴, 목, 브이넥 법복
  [
    '',
    '',
    '',
    '...ssssss...',
    '...sEssEs...',
    '...ssssss...',
    '...ssssss...',
    '....ssss....',
    '.....ss.....',
    '..RRWWWWRR..',
    '.RRRRWWRRRR.',
    '.RRRRRRRRRR.',
    '.RRRRRRRRRR.',
    '.sRRRRRRRRs.',
    '..RRRRRRRR..',
  ],
  // 은발 단발
  [
    '...HHHHHH...',
    '..HHHHHHHH..',
    '.HHhHHHHHHH.',
    '.HH......HH.',
    '.HH......HH.',
    '.HH......HH.',
    '.HH......HH.',
    '.HHH....HHH.',
    '.hHHH..HHHh.',
    '.h........h.',
  ],
  ['', '', '', '...g.gg.g...', '...g....g...', '....g..g....'],
  [...Array<string>(11).fill(''), '........P...'],
]

const PROSECUTOR: Layers = [
  [
    '',
    '',
    '.....sssss..',
    '....ssssEs..',
    '....sssssss.',
    '....ssssss..',
    '.....sssss..',
    '.....ss.....',
    '....JJWW....',
    '...JJJVWJ...',
    '...JJJVWJ...',
    '...JJJVVJ...',
    '...JJJJJs...',
    '...JJJJJ....',
  ],
  ['....HHHH....', '...HHHHHhH..', '...hH...H...', '...h........', '...h........'],
  ['', '', '', '......g..g..'],
  ['', '', '', '', '', '', '', '', '', '.......T....', '.......TP...'],
]

const DEFENDER: Layers = [
  [
    '',
    '',
    '.........s..',
    '.....sssEs..',
    '.....ssssss.',
    '.....sssss..',
    '.....sssss..',
    '.....ss.....',
    '....JJWW....',
    '....JJWWJ...',
    '....JJJWJ...',
    '...JJJJJJ...',
    '...JJJJJs...',
    '...jJJJJ....',
  ],
  [
    '....HHHHH...',
    '...HHHHHHH..',
    '..HHHHHHH...',
    '..HHH.......',
    '..HHH.......',
    '..HHH.......',
    '..HHH.......',
    '..HhH.......',
    '..hH........',
    '..Hh........',
    '..hH........',
    '..h.........',
  ],
  [
    '',
    '.....K......',
    '',
    '',
    '',
    '....O.......',
    '',
    '',
    '',
    '',
    '........B...',
    '.......B....',
  ],
]

const PALETTE = {
  judge: {
    s: SKIN,
    E: EYE,
    H: '#A8A4AC',
    h: '#7C7882',
    g: '#4A3F3A',
    R: '#2B2024',
    W: '#F4EEE8',
    P: '#D4AF37',
    p: '#1F181B',
  },
  prosecutor: {
    s: SKIN,
    E: EYE,
    H: '#5A3A2A',
    h: '#3E271C',
    g: '#8C8F94',
    J: '#8E2A3A',
    V: '#6B1F2C',
    W: '#F4EEE8',
    T: '#1E1A1C',
    P: '#D4AF37',
    p: '#3E1C24',
  },
  defender: {
    s: SKIN,
    E: EYE,
    H: '#D9A94F',
    h: '#B8862F',
    J: '#E4578C',
    j: '#BD3E6F',
    B: '#D4AF37',
    W: '#F7F1EA',
    K: '#E4578C',
    O: '#F5F0EA',
    p: '#4A3A40',
  },
} satisfies Record<string, Record<string, string>>

type Rect = [x: number, y: number, w: number, h: number, color: string]

function draw(
  layers: Layers,
  colors: Record<string, string>,
  extra: Rect[],
  mirror: boolean,
) {
  const canvas = document.createElement('canvas')
  canvas.width = W
  canvas.height = H
  const ctx = canvas.getContext('2d')!
  if (mirror) {
    ctx.translate(W, 0)
    ctx.scale(-1, 1)
  }
  for (const rows of layers) {
    rows.forEach((row, y) => {
      ;[...row].forEach((ch, x) => {
        const c = colors[ch]
        if (!c) return
        ctx.fillStyle = c
        ctx.fillRect(x, y, 1, 1)
      })
    })
  }
  for (const [x, y, w, h, c] of extra) {
    ctx.fillStyle = c
    ctx.fillRect(x, y, w, h)
  }
  const tex = new CanvasTexture(canvas)
  tex.magFilter = NearestFilter
  tex.minFilter = NearestFilter
  tex.generateMipmaps = false
  tex.colorSpace = SRGBColorSpace
  return tex
}

const MOUTH_CLOSED = '#7a3b2e'
const MOUTH_OPEN = '#4a1010'

/** 입 다문 그림과 벌린 그림 한 쌍. 말할 때 번갈아 보여 준다 */
function pair(
  layers: Layers,
  colors: Record<string, string>,
  legs: Rect[],
  mouth: [number, number],
  mirror = false,
) {
  const [mx, my] = mouth
  return {
    closed: draw(layers, colors, [...legs, [mx, my, 2, 1, MOUTH_CLOSED]], mirror),
    open: draw(layers, colors, [...legs, [mx, my, 2, 2, MOUTH_OPEN]], mirror),
  }
}

const sideLegs = (p: string): Rect[] => [[4, 14, 2, 2, p]]
const frontLegs = (p: string): Rect[] => [
  [2, 15, 3, 1, p],
  [7, 15, 3, 1, p],
]

export function makeSprites(jurorColors: string[]) {
  const j = PALETTE.judge
  const p = PALETTE.prosecutor
  const d = PALETTE.defender
  return {
    judge: pair(JUDGE, j, frontLegs(j.p), [5, 6]),
    prosecutor: pair(PROSECUTOR, p, sideLegs(p.p), [8, 5]),
    // 원작처럼 오른쪽을 보는 그림을 뒤집어 왼쪽(법정 가운데)을 보게 한다
    defender: pair(DEFENDER, d, sideLegs(d.p), [8, 5], true),
    jurors: jurorColors.map((c) =>
      draw([BACK], { h: '#3b2a20', s: SKIN, c }, frontLegs('#444a55'), false),
    ),
  }
}

/** 그림의 가로세로 비 */
export const SPRITE_ASPECT = W / H
