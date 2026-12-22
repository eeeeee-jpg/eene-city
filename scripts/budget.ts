/**
 * 용량 예산 검사.
 *
 * 기획서에 정한 용량 예산을 넘으면 실패한다. pnpm check에 묶여 있다.
 * 막판에 한꺼번에 줄이는 건 거의 불가능하므로 처음부터 걸어둔다.
 *
 * 여기서는 파일 용량만 본다. 드로우콜·VRAM·fps는 실행해야 알 수 있어서
 * 샌드박스에서 확인한다.
 */
import { readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'

const MB = 1024 * 1024

/** CLAUDE.md의 예산 표와 같은 값을 유지한다. */
export const BUDGET = {
  /** 초기 로딩: 광장 모델 + 공용 텍스처 + 하늘 + LUT + KTX2 디코더 */
  initial: 80 * MB,
  /** 진입 건물 하나 */
  space: 30 * MB,
  /** 전광판 영상 */
  video: 10 * MB,
}

const SPACES = [
  'cafe',
  'court',
  'cinema',
  'company',
  'museum',
  'senior-center',
  'vending',
]
/** 첫 화면에 같이 받는 폴더들 */
const INITIAL = ['models/plaza-ref', 'models/alien', 'textures', 'hdri', 'lut', 'basis']

function files(path: string): string[] {
  let entries: string[]
  try {
    entries = readdirSync(path)
  } catch {
    return []
  }
  return entries.flatMap((name) => {
    const full = join(path, name)
    return statSync(full).isDirectory() ? files(full) : [full]
  })
}

const size = (paths: string[]) => paths.reduce((sum, p) => sum + statSync(p).size, 0)
const fmt = (bytes: number) => (bytes / MB).toFixed(2) + 'MB'

/** public 폴더를 검사해 실패 목록과 통과 목록을 돌려준다. */
export function check(publicDir: string): { failures: string[]; ok: string[] } {
  const failures: string[] = []
  const ok: string[] = []
  const limit = (label: string, bytes: number, max: number) => {
    if (bytes > max) failures.push(`${label}: ${fmt(bytes)} > ${fmt(max)}`)
    else if (bytes > 0) ok.push(`${label}: ${fmt(bytes)}`)
  }

  limit(
    '초기 로딩',
    size(INITIAL.flatMap((d) => files(join(publicDir, d)))),
    BUDGET.initial,
  )
  for (const space of SPACES) {
    limit(`공간 ${space}`, size(files(join(publicDir, 'models', space))), BUDGET.space)
  }
  limit('영상', size(files(join(publicDir, 'videos'))), BUDGET.video)

  // 원본 이미지는 GPU에서 압축이 풀려 VRAM을 통째로 먹는다. KTX2로 바꿔 넣는다.
  for (const f of files(publicDir)) {
    if (/\.(png|jpe?g)$/i.test(f))
      failures.push(`원본 이미지: ${f} (pnpm assets로 KTX2 변환)`)
  }
  return { failures, ok }
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const { failures, ok } = check('public')
  for (const line of ok) console.log(`  ok  ${line}`)
  if (failures.length > 0) {
    console.error('\n예산 초과:')
    for (const f of failures) console.error('  ' + f)
    console.error('\n줄이거나, 기획서의 예산을 먼저 바꾸고 이 파일을 맞춘다.')
    process.exit(1)
  }
  console.log('\n예산 통과')
}
