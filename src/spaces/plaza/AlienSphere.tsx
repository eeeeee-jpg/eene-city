import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  AdditiveBlending,
  CanvasTexture,
  Color,
  InstancedMesh,
  Matrix4,
  ShaderMaterial,
  SphereGeometry,
  type Group,
  type Sprite,
} from 'three'
import { follow, followState } from './follow'

/** 캐릭터시트 "01 외계인"의 색 */
const JELLY = '#7fd6d0'
const CORE = '#f4f7b0'
const R = 0.42
const BUBBLES = 44

/** 가운데가 밝고 가장자리로 사라지는 원. 핵의 빛무리와 바닥에 번지는 빛에 쓴다 */
export function glowTexture() {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const g = c.getContext('2d')!
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64)
  grad.addColorStop(0, 'rgba(255,255,255,1)')
  grad.addColorStop(0.35, 'rgba(255,255,255,0.35)')
  grad.addColorStop(1, 'rgba(255,255,255,0)')
  g.fillStyle = grad
  g.fillRect(0, 0, 128, 128)
  return new CanvasTexture(c)
}

/**
 * 가장자리만 빛나는 껍질. 유리·젤리·기포는 비스듬히 볼수록 밝다(프레넬).
 * 투과 재질만으로는 윤곽이 배경에 묻혀서 이 껍질을 겹쳐 그린다
 */
function rimMaterial(color: string, power: number, strength: number) {
  return new ShaderMaterial({
    uniforms: {
      uColor: { value: new Color(color) },
      uPower: { value: power },
      uStrength: { value: strength },
    },
    vertexShader: /* glsl */ `
      varying vec3 vN;
      varying vec3 vV;
      void main() {
        mat4 m = modelViewMatrix;
        #ifdef USE_INSTANCING
          m = modelViewMatrix * instanceMatrix;
        #endif
        vec4 p = m * vec4(position, 1.0);
        vN = normalize(mat3(m) * normal);
        vV = normalize(-p.xyz);
        gl_Position = projectionMatrix * p;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform float uPower;
      uniform float uStrength;
      varying vec3 vN;
      varying vec3 vV;
      void main() {
        float rim = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uPower);
        gl_FragColor = vec4(uColor * rim * uStrength, 1.0);
      }`,
    blending: AdditiveBlending,
    transparent: true,
    depthWrite: false,
  })
}

/**
 * 외계인의 본래 모습: 눈코입도 팔다리도 없는 투명한 젤리 구체. 몸속에서 핵이 빛난다.
 * 플레이어를 통통 튀며 따라온다. 모델 파일 없이 여기서 전부 만든다.
 */
export function AlienSphere() {
  const root = useRef<Group>(null)
  const blob = useRef<Group>(null)
  const inner = useRef<Group>(null)
  const halo = useRef<Sprite>(null)
  const state = useRef(followState())

  const made = useMemo(() => {
    const glow = glowTexture()
    const rim = rimMaterial('#c9fff8', 2.4, 1.15)
    const layer = rimMaterial(JELLY, 3.2, 0.4)
    const bubbleRim = rimMaterial('#e6fffb', 1.6, 0.9)
    const ball = new SphereGeometry(1, 14, 10)
    const bubbles = new InstancedMesh(ball, bubbleRim, BUBBLES)
    // 고정된 난수: 새로 열 때마다 기포 자리가 달라지지 않게
    let seed = 7
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    const m = new Matrix4()
    for (let i = 0; i < BUBBLES;) {
      const x = rnd() * 2 - 1
      const y = rnd() * 2 - 1
      const z = rnd() * 2 - 1
      const d = Math.hypot(x, y, z)
      if (d > 0.86 || d < 0.3) continue // 몸 밖이거나 핵에 겹친다
      const s = [0.006, 0.008, 0.008, 0.011, 0.014, 0.022][Math.floor(rnd() * 6)]!
      m.makeScale(s, s, s).setPosition(x * R, y * R, z * R)
      bubbles.setMatrixAt(i++, m)
    }
    bubbles.frustumCulled = false
    return { glow, rim, layer, bubbleRim, ball, bubbles }
  }, [])
  useEffect(
    () => () => {
      made.glow.dispose()
      made.rim.dispose()
      made.layer.dispose()
      made.bubbleRim.dispose()
      made.ball.dispose()
    },
    [made],
  )

  useFrame(({ camera, clock }, dt) => {
    const g = root.current
    const b = blob.current
    if (!g || !b) return
    const s = state.current
    follow(g, s, camera, dt)
    const t = clock.elapsedTime
    const hop = Math.abs(Math.sin(s.phase))
    // 젤리: 뛰어오를 때 길어지고 닿을 때 납작해진다. 서 있을 때는 숨 쉬듯 출렁인다
    const stretch = s.moving ? (hop - 0.4) * 0.3 : Math.sin(t * 2.1) * 0.035
    const wob = s.moving ? 0 : Math.sin(t * 1.3) * 0.02
    const sy = 1 + stretch
    b.scale.set(1 - stretch * 0.5 + wob, sy, 1 - stretch * 0.5 - wob)
    // 바닥에 붙어 있게 높이를 몸 배율에 맞춘다
    b.position.y = R * sy + hop * 0.24
    if (inner.current) {
      inner.current.rotation.y = t * 0.15
      inner.current.rotation.x = Math.sin(t * 0.4) * 0.2
    }
    if (halo.current) {
      const pulse = 0.55 * (0.9 + 0.1 * Math.sin(t * 2.2))
      halo.current.scale.set(pulse, pulse, 1)
    }
  })

  return (
    <group ref={root}>
      <group ref={blob}>
        {/* 몸: 뒤가 굴절돼 비친다. 깊이를 쓰지 않아야 속의 빛무리와 기포가 보인다 */}
        <mesh>
          <sphereGeometry args={[R, 64, 48]} />
          <meshPhysicalMaterial
            color="#e4fbf7"
            transmission={1}
            thickness={0.3}
            ior={1.22}
            roughness={0.03}
            attenuationColor={JELLY}
            attenuationDistance={2.2}
            clearcoat={1}
            clearcoatRoughness={0.05}
            envMapIntensity={2.5}
            depthWrite={false}
          />
        </mesh>
        <mesh material={made.rim}>
          <sphereGeometry args={[R * 1.003, 48, 32]} />
        </mesh>
        {/* 젤리 안쪽의 한 겹 */}
        <mesh material={made.layer}>
          <sphereGeometry args={[R * 0.8, 32, 24]} />
        </mesh>
        <group ref={inner}>
          <primitive object={made.bubbles} />
        </group>
        {/* 핵과 빛무리. 블룸이 번지게 밝게 둔다 */}
        <mesh>
          <sphereGeometry args={[0.045, 20, 14]} />
          <meshBasicMaterial
            color={new Color(CORE).multiplyScalar(5)}
            toneMapped={false}
          />
        </mesh>
        <sprite ref={halo}>
          <spriteMaterial
            map={made.glow}
            color={CORE}
            blending={AdditiveBlending}
            depthWrite={false}
            toneMapped={false}
          />
        </sprite>
        <sprite scale={[R * 2.3, R * 2.3, 1]}>
          <spriteMaterial
            map={made.glow}
            color={JELLY}
            opacity={0.35}
            blending={AdditiveBlending}
            depthWrite={false}
            toneMapped={false}
          />
        </sprite>
      </group>
      {/* 바닥에 번지는 빛. 실시간 광원은 태양 하나만 쓰기로 해서 가산 혼합 원판으로 대신한다 */}
      <mesh rotation-x={-Math.PI / 2} position-y={0.03}>
        <planeGeometry args={[2.8, 2.8]} />
        <meshBasicMaterial
          map={made.glow}
          color={JELLY}
          transparent
          opacity={0.45}
          blending={AdditiveBlending}
          depthWrite={false}
          toneMapped={false}
        />
      </mesh>
    </group>
  )
}
