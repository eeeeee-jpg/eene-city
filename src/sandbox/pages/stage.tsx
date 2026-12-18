import { Stage } from '../../core/Stage'
import { InteriorWindows } from '../../core/materials/InteriorWindows'

/**
 * ?sandbox=stage — 공간 없이 무대만 확인하는 회색 거리.
 * 태양·높이 포그·후처리·1인칭 조작·창문 셰이더를 본다.
 * 데스크톱: 클릭해서 마우스 잠금, WASD. 모바일: 왼쪽 조이스틱, 오른쪽 끌기.
 */
const BUILDINGS: { x: number; z: number; w: number; h: number; seed: number }[] = [
  { x: -14, z: -10, w: 12, h: 18, seed: 1 },
  { x: -14, z: -30, w: 12, h: 24, seed: 2 },
  { x: -14, z: -55, w: 12, h: 15, seed: 3 },
  { x: -14, z: -85, w: 12, h: 27, seed: 4 },
  { x: 14, z: -15, w: 12, h: 21, seed: 5 },
  { x: 14, z: -40, w: 12, h: 12, seed: 6 },
  { x: 14, z: -70, w: 12, h: 24, seed: 7 },
  { x: 14, z: -110, w: 12, h: 18, seed: 8 },
]

export default function StageSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage player={[0, 0, 8]}>
        <mesh rotation-x={-Math.PI / 2} receiveShadow>
          <planeGeometry args={[200, 300]} />
          <meshStandardMaterial color="#4a4a4a" roughness={0.9} />
        </mesh>
        {BUILDINGS.map((b) => {
          const face = b.x < 0 ? 1 : -1 // 길 쪽 면
          return (
            <group key={b.seed} position={[b.x, 0, b.z]}>
              <mesh position={[0, b.h / 2, 0]} castShadow receiveShadow>
                <boxGeometry args={[12, b.h, b.w]} />
                <meshStandardMaterial color="#8a8580" roughness={0.85} />
              </mesh>
              {/* 1층은 점포라 비우고 2층부터 창 */}
              <InteriorWindows
                width={b.w - 1}
                height={b.h - 4}
                grid={[Math.round(b.w / 3), Math.round((b.h - 4) / 3)]}
                seed={b.seed}
                position={[face * 6.01, (b.h - 4) / 2 + 3.5, 0]}
                rotation={[0, (face * Math.PI) / 2, 0]}
              />
            </group>
          )
        })}
      </Stage>
    </div>
  )
}
