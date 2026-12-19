import { useGLTF } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  AdditiveBlending,
  Group,
  Mesh,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
} from 'three'
import { withKTX2 } from '../../core/loaders'
import { AlienSphere, glowTexture } from './AlienSphere'
import { follow, followState } from './follow'

export const ALIEN_MODEL = '/models/alien/alien.glb'

const SCALE = 1.3
const CORE_GLOW = 12

/**
 * alien-friend의 젤리 외계인. 길에서 플레이어를 따라다닌다.
 * 모델은 scripts/bake/alien.py. 투명한 젤리 재질은 여기서 입힌다.
 */
export function AlienBody() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(ALIEN_MODEL, false, true, withKTX2(gl))
  const root = useRef<Group>(null)
  const state = useRef(followState())
  const glow = useMemo(glowTexture, [])

  const parts = useMemo(() => {
    const jelly = new MeshPhysicalMaterial({
      color: '#eafffb',
      transmission: 1,
      thickness: 0.35,
      ior: 1.36,
      roughness: 0.05,
      attenuationColor: '#7fd6d0',
      attenuationDistance: 1.6,
      // 핵의 빛이 젤리 전체에 번진 느낌. 실시간 광원을 두지 않아서 재질로 흉내 낸다
      emissive: '#7fd6d0',
      emissiveIntensity: 0.12,
      clearcoat: 1,
      clearcoatRoughness: 0.12,
      envMapIntensity: 1.6,
    })
    let core: MeshStandardMaterial | undefined
    scene.traverse((obj) => {
      if (!(obj instanceof Mesh)) return
      obj.castShadow = true
      const m = obj.material as MeshStandardMaterial
      if (m.name === 'jelly') {
        obj.material = jelly
        obj.castShadow = false // 유리 몸이 꽉 찬 그림자를 드리우면 어색하다
      } else if (m.name === 'bubble') {
        // 투과 재질 뒤의 반투명은 그려지지 않는다. 불투명한 밝은 구슬로 둔다
        m.transparent = false
        m.opacity = 1
        m.roughness = 0.1
        obj.castShadow = false
      } else if (m.name === 'core') {
        core = m
        obj.castShadow = false
      }
    })
    // 변환(gltf-transform)이 계층을 납작하게 펴서 빈 축이 없다. 움직일 묶음을 여기서 다시 만든다.
    // attach는 지금 놓인 자리를 지킨 채 부모만 바꾼다
    const bundle = (pivot: [number, number, number], names: string[]) => {
      const g = new Group()
      g.position.set(...pivot)
      scene.add(g)
      for (const n of names) {
        const o = scene.getObjectByName(n)
        if (o) g.attach(o)
      }
      return g
    }
    return {
      // 몸에 붙은 것은 몸과 함께 늘고 준다
      body: bundle(
        [0, 0, 0],
        ['body', 'mouth', 'eye_blue', 'eye_white', 'core_glow', 'bubbles'],
      ),
      // 어깨 자리 (scripts/bake/alien.py 바탕 모델의 armL, armR)
      armL: bundle([-0.255, 0.423, 0.04], ['armL_stick', 'glove']),
      armR: bundle([0.255, 0.423, 0.04], ['armR_stick']),
      boot: bundle([0, 0, 0], ['boot_leg', 'boot_m', 'boot_rim', 'boot_sole']),
      slipper: bundle([0, 0, 0], ['slipper', 'slipper_strap']),
      core,
      coreColor: core?.emissive.getStyle() ?? '#f4f7b0',
    }
  }, [scene])

  useEffect(() => () => glow.dispose(), [glow])

  useFrame(({ camera, clock }, dt) => {
    const g = root.current
    if (!g) return
    const s = state.current
    follow(g, s, camera, dt)
    const hop = Math.abs(Math.sin(s.phase))
    const t = clock.elapsedTime
    g.position.y = hop * 0.16
    // 젤리: 뛰어오를 때 길어지고 닿을 때 납작해진다. 서 있을 때는 숨 쉬듯 조금
    const stretch = s.moving ? (hop - 0.45) * 0.22 : Math.sin(t * 2) * 0.02
    parts.body.scale.set(1 - stretch * 0.5, 1 + stretch, 1 - stretch * 0.5)
    // 캐릭터시트의 기본 자세: 양팔을 비스듬히 내린다 (모델은 팔을 수평으로 뻗고 있다)
    const sway = Math.sin(s.phase) * 0.18
    parts.armL.rotation.z = 0.55 + sway + Math.sin(t * 1.7) * 0.03
    parts.armR.rotation.z = -0.5 + sway - Math.sin(t * 1.7) * 0.03
    // 신발은 번갈아 든다
    parts.boot.position.y = Math.max(0, Math.sin(s.phase)) * 0.07
    parts.slipper.position.y = Math.max(0, -Math.sin(s.phase)) * 0.07
    if (parts.core)
      parts.core.emissiveIntensity = CORE_GLOW * (0.85 + 0.15 * Math.sin(t * 2.2))
  })

  return (
    <group ref={root} scale={SCALE}>
      <primitive object={scene} />
      <mesh rotation-x={-Math.PI / 2} position-y={0.03}>
        <planeGeometry args={[2.4, 2.4]} />
        <meshBasicMaterial
          map={glow}
          color={parts.coreColor}
          transparent
          opacity={0.3}
          blending={AdditiveBlending}
          depthWrite={false}
          toneMapped={false}
        />
      </mesh>
    </group>
  )
}

/**
 * 길에서 따라다니는 외계인. 품질이 모자라 보류했다(2026-12-20). 기본으로는 띄우지 않는다.
 * ?alien=sphere 로 젤리 구체, ?alien=body 로 주운 물건을 붙인 모습을 볼 수 있다.
 */
export function Alien() {
  const form = new URLSearchParams(location.search).get('alien')
  if (form === 'body') return <AlienBody />
  return form === 'sphere' ? <AlienSphere /> : null
}
