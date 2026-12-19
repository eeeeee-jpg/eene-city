/**
 * assets-src/ 의 .glb 를 받아 meshopt 압축과 KTX2 변환을 거쳐
 * public/models/ 에 떨군다.
 *
 * KTX2를 건너뛰면 안 된다. 일반 PNG·JPG는 GPU에 올라갈 때 압축이 풀려
 * VRAM을 통째로 먹는다. KTX2는 압축된 채로 올라가 1/4 아래로 떨어진다.
 *
 * 필요한 것: KTX-Software 4.x 의 `ktx` 가 PATH에 있어야 한다.
 *   Windows: C:\Program Files\KTX-Software\bin
 *
 * 쓰는 법:  node scripts/assets/convert.mjs <공간이름>
 *           node scripts/assets/convert.mjs           (전부)
 */
import { execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readdirSync } from 'node:fs'
import { basename, join } from 'node:path'

const SRC = 'assets-src/glb'
const OUT = 'public/models'
const LIGHTMAP = 'assets-src/lightmap'

// npx 대신 로컬 CLI를 node로 직접 부른다. Windows에서 npx는 execFile로 안 뜬다.
// 레포 루트에서 실행한다고 가정한다 (pnpm assets).
const CLI = join('node_modules', '@gltf-transform', 'cli', 'bin', 'cli.js')

function run(...args) {
  execFileSync(process.execPath, [CLI, ...args], { stdio: 'inherit' })
}

function convert(file, space) {
  const outDir = join(OUT, space)
  mkdirSync(outDir, { recursive: true })
  const out = join(outDir, basename(file))

  // 1) 정리. 압축은 마지막에 한다. meshopt 뒤에 다시 쓰면 손실이 쌓인다
  //    join·palette는 끈다. 켜면 메시가 재질별로 합쳐져 오브젝트 이름과 extras
  //    (창문 win_*, 인터랙션 오브젝트)가 사라진다. 드로우콜은 Blender에서 줄인다
  run(
    'optimize',
    file,
    out,
    '--compress',
    'false',
    '--texture-compress',
    'false',
    '--join',
    'false',
    '--palette',
    'false',
    // 텍스처 없는 메시의 UV도 남긴다. 창문 셰이더와 라이트맵이 쓴다
    '--prune-attributes',
    'false',
  )
  // 2) 리사이즈. optimize는 텍스처 압축을 끄면 리사이즈도 건너뛰어서 따로 한다
  //    데스크톱 우선: 색 2K, 노멀 1K. 모바일 버전을 만들 때 절반으로 따로 뽑는다
  run('resize', out, out, '--width', '2048', '--height', '2048')
  //    노멀맵은 UASTC라 장당 용량이 크다. 요철은 색보다 해상도가 덜 드러난다
  run('resize', out, out, '--width', '1024', '--height', '1024', '--pattern', '*nor*')
  // 3) 노멀맵은 품질이 중요하니 UASTC
  run(
    'uastc',
    out,
    out,
    '--slots',
    'normalTexture',
    '--level',
    '2',
    '--rdo',
    '--zstd',
    '18',
  )
  // 4) 나머지는 용량이 중요하니 ETC1S
  run('etc1s', out, out, '--quality', '255')
  // 5) 지오메트리 압축
  run('meshopt', out, out)
  console.log(`  ${file} -> ${out}`)
}

// KTX2 디코더(basis)를 three와 같은 버전으로 public에 둔다. three를 올리면 여기서 같이 바뀐다
const BASIS = join('node_modules', 'three', 'examples', 'jsm', 'libs', 'basis')
mkdirSync('public/basis', { recursive: true })
for (const f of ['basis_transcoder.js', 'basis_transcoder.wasm']) {
  copyFileSync(join(BASIS, f), join('public/basis', f))
}

// 위층 창 뒤 방 그림 (scripts/bake/room_atlas.py가 렌더한다). 모든 공간이 같이 쓴다
const ROOMS = 'assets-src/rooms/rooms_atlas.png'
if (existsSync(ROOMS)) {
  mkdirSync('public/textures', { recursive: true })
  execFileSync(
    'ktx',
    [
      'create',
      '--format',
      'R8G8B8_SRGB',
      '--assign-tf',
      'srgb',
      '--encode',
      'basis-lz',
      '--qlevel',
      '255',
      '--generate-mipmap',
      ROOMS,
      'public/textures/rooms.ktx2',
    ],
    { stdio: 'inherit' },
  )
  console.log(`  ${ROOMS} -> public/textures/rooms.ktx2`)
}

const spaces = readdirSync(SRC, { withFileTypes: true })
  .filter((e) => e.isDirectory())
  .map((e) => e.name)
  .filter((name) => !process.argv[2] || name === process.argv[2])

for (const space of spaces) {
  const dir = join(SRC, space)
  for (const name of readdirSync(dir)) {
    if (name.endsWith('.glb') || name.endsWith('.gltf')) convert(join(dir, name), space)
  }
  // 라이트맵: assets-src/lightmap/<공간>_lightmap.png (scripts/bake/*_lightmap.py가 굽는다)
  const lm = join(LIGHTMAP, `${space}_lightmap.png`)
  if (existsSync(lm)) {
    const out = join(OUT, space, `${space}_lightmap.ktx2`)
    // UASTC. 부드러운 그라데이션이라 ETC1S는 띠가 진다
    execFileSync(
      'ktx',
      [
        'create',
        '--format',
        'R8G8B8_SRGB',
        '--assign-tf',
        'srgb',
        '--encode',
        'uastc',
        '--uastc-quality',
        '2',
        // RDO: zstd가 잘 줄이도록 블록을 고른다. 4096 라이트맵이 8.3MB → 4.9MB. 초기 로딩 예산 때문에 넣었다
        '--uastc-rdo',
        '--uastc-rdo-l',
        '2',
        '--zstd',
        '18',
        '--generate-mipmap',
        lm,
        out,
      ],
      { stdio: 'inherit' },
    )
    console.log(`  ${lm} -> ${out}`)
  }
}
