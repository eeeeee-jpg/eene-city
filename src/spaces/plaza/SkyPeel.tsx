import { useMemo } from 'react'
import {
  BackSide,
  BufferGeometry,
  CanvasTexture,
  Float32BufferAttribute,
  FrontSide,
} from 'three'

/**
 * 시험: 하늘이 벽지처럼 한 귀퉁이가 떨어져 말려 있고, 하늘 판의 이음선이 보인다.
 * 이 도시가 만든 세계라는 걸 일부러 드러내는 연출 (2026-12-21 사용자 발상).
 * 대놓고 보여 주지 않는다: 작게, 내리는 자리에서 보면 화면 오른쪽 위 빈 하늘에 걸린다. 하늘 판은 북쪽 멀리 세운 벽이라고 친다
 */
/** 하늘 판이 서 있는 자리 (three z). 산보다 뒤 */
const WALL_Z = -330
/** 판 한 장의 크기와, 귀퉁이가 떨어진 판의 왼쪽 위 모서리 */
const PANEL = 170
const CORNER: [number, number] = [397, 215]
/** 떨어진 귀퉁이가 가로·세로로 먹은 길이 */
const CUT: [number, number] = [60, 48]
/** 말린 반지름 */
const CURL = 11
/** 화면에 보이는 하늘색에 맞춘 판 색, 이음선, 판 뒷면(종이), 판 뒤의 어둠 */
const SKY = '#a9c6ea'
const SEAM = '#9fbfe6'
const PAPER = '#e9e4d8'
const VOID = '#0c0f16'
const TRUSS = '#2b3140'

export function SkyPeel() {
  const { hole, flap, truss } = useMemo(() => {
    const [cx, cy] = CORNER
    // 구멍: 모서리 C 와 접힌 선의 두 끝 A(위 변), B(왼 변)
    const A = [cx + CUT[0], cy]
    const B = [cx, cy - CUT[1]]
    const holeGeo = new BufferGeometry()
    holeGeo.setAttribute(
      'position',
      new Float32BufferAttribute([cx, cy, 0, B[0]!, B[1]!, 0, A[0]!, A[1]!, 0], 3),
    )
    holeGeo.setAttribute('uv', new Float32BufferAttribute([0, 1, 0, 0, 1, 1], 2))

    // 떨어진 조각: 접힌 선(B→A)을 축으로 구멍 쪽에서 일어나 앞으로 말려 넘어간다
    const L = Math.hypot(A[0]! - B[0]!, A[1]! - B[1]!)
    const s = [(A[0]! - B[0]!) / L, (A[1]! - B[1]!) / L] // 접힌 선 방향
    const m = [-s[1]!, s[0]!] // 선에서 구멍(모서리) 쪽
    const s0 = (cx - B[0]!) * s[0]! + (cy - B[1]!) * s[1]! // 모서리를 선에 내린 자리
    const h = (cx - B[0]!) * m[0]! + (cy - B[1]!) * m[1]! // 모서리까지의 거리
    const NS = 40
    const NT = 24
    const pos: number[] = []
    const idx: number[] = []
    for (let i = 0; i <= NS; i++) {
      const u = (i / NS) * L
      const reach = h * (u < s0 ? u / s0 : (L - u) / (L - s0))
      for (let j = 0; j <= NT; j++) {
        const a = ((j / NT) * reach) / CURL
        pos.push(
          B[0]! + s[0]! * u + m[0]! * CURL * Math.sin(a),
          // 무거워서 아래로 조금 처진다
          B[1]! + s[1]! * u + m[1]! * CURL * Math.sin(a) - (1 - Math.cos(a)) * 3,
          CURL * (1 - Math.cos(a)),
        )
      }
    }
    for (let i = 0; i < NS; i++)
      for (let j = 0; j < NT; j++) {
        const k = i * (NT + 1) + j
        idx.push(k, k + NT + 1, k + 1, k + 1, k + NT + 1, k + NT + 2)
      }
    const flapGeo = new BufferGeometry()
    flapGeo.setAttribute('position', new Float32BufferAttribute(pos, 3))
    flapGeo.setIndex(idx)
    flapGeo.computeVertexNormals()

    // 판 뒤: 어둠 속의 뼈대
    const c = document.createElement('canvas')
    c.width = c.height = 256
    const g = c.getContext('2d')!
    g.fillStyle = VOID
    g.fillRect(0, 0, 256, 256)
    g.strokeStyle = TRUSS
    g.lineWidth = 3
    for (let i = 0; i <= 256; i += 64) {
      g.strokeRect(i, 0, 0, 256)
      g.strokeRect(0, i, 256, 0)
    }
    g.lineWidth = 1.5
    for (let i = 0; i < 256; i += 64)
      for (let j = 0; j < 256; j += 64) {
        g.beginPath()
        g.moveTo(i, j)
        g.lineTo(i + 64, j + 64)
        g.stroke()
      }
    return { hole: holeGeo, flap: flapGeo, truss: new CanvasTexture(c) }
  }, [])

  // 이음선: 떨어진 판 둘레의 세로줄과 가로줄
  const seams: [number, number, number, number][] = []
  // 떨어진 모서리를 지나는 두 줄만, 하늘색에 가깝게. 찾아야 보인다
  seams.push([CORNER[0], CORNER[1] - PANEL / 2, 0.5, PANEL])
  seams.push([CORNER[0] + PANEL / 2, CORNER[1], PANEL, 0.5])

  return (
    <group position={[0, 0, WALL_Z]}>
      <mesh geometry={hole} position={[0, 0, -0.5]}>
        <meshBasicMaterial map={truss} fog={false} toneMapped={false} />
      </mesh>
      {/* 앞면은 하늘이 찍힌 쪽, 뒷면은 종이 */}
      <mesh geometry={flap}>
        <meshBasicMaterial color={SKY} side={BackSide} fog={false} toneMapped={false} />
      </mesh>
      <mesh geometry={flap}>
        <meshStandardMaterial
          color={PAPER}
          side={FrontSide}
          roughness={0.9}
          fog={false}
        />
      </mesh>
      {seams.map(([x, y, w, hgt], i) => (
        <mesh key={i} position={[x, y, 0]}>
          <planeGeometry args={[w, hgt]} />
          <meshBasicMaterial color={SEAM} fog={false} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}
