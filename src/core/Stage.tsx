import { Environment, PerformanceMonitor, Sky } from '@react-three/drei'
import { Canvas, useThree } from '@react-three/fiber'
import { Suspense, useEffect, useState, type ReactNode } from 'react'
import { PerspectiveCamera } from 'three'
import { useEnvironmentStore } from '../stores/environmentStore'
import { installHeightFog } from './heightFog'
import { Player } from './player/Player'
import { TouchControls } from './player/TouchControls'
import './player/touch.css'
import { PostFX } from './PostFX'
import { detectTier, isTouch, QUALITY } from './quality'
import { SkyClouds } from './SkyClouds'

/**
 * 모든 공간이 올라가는 무대. 태양, 높이 포그, 후처리, 품질 단계, 플레이어를 깐다.
 * 하늘 HDRI는 조명(환경맵)과 배경을 같이 맡는다.
 *
 * player를 주면 그 위치(발 기준)에서 1인칭으로 시작한다. 안 주면 카메라는 공간이 다룬다.
 */
export function Stage({
  children,
  player,
}: {
  children: ReactNode
  /** 발 위치 (x, y, z)와 처음 바라보는 방향(yaw, 라디안) */
  player?: [number, number, number, number?]
}) {
  const env = useEnvironmentStore((s) => s.env)
  // 셰이더가 컴파일되기 전에 깔아야 한다. 첫 렌더 전에 한 번만 돈다
  const [tier] = useState(() => {
    installHeightFog(env)
    return detectTier()
  })
  const [touch] = useState(isTouch)
  const q = QUALITY[tier]
  const [dpr, setDpr] = useState<number>(q.dpr)
  const [x, y, z] = env.sunDirection

  return (
    <>
      {/* flat: 톤매핑은 PostFX가 한다. 여기서 또 하면 두 번 걸린다 */}
      <Canvas
        flat
        dpr={dpr}
        shadows
        gl={{ antialias: false }}
        camera={{ fov: 70, near: 0.1, far: 1500 }}
      >
        <PerformanceMonitor onDecline={() => setDpr(1)} />
        <fogExp2 attach="fog" args={[env.fogColor, env.fogDensity]} />
        <directionalLight
          color={env.sunColor}
          intensity={env.sunIntensity}
          position={[x * 100, y * 100, z * 100]}
          castShadow
          shadow-mapSize={[q.shadowMapSize, q.shadowMapSize]}
          // 광장 블록(140m)을 덮는 범위
          shadow-camera-left={-80}
          shadow-camera-right={80}
          shadow-camera-top={80}
          shadow-camera-bottom={-80}
          shadow-camera-near={1}
          shadow-camera-far={300}
          shadow-bias={-0.0005}
          // 해가 낮으면 빛이 바닥을 스치듯 들어와 줄무늬(그림자 여드름)가 생긴다
          shadow-normalBias={0.05}
        />
        <PortraitFov />
        {player && <Player start={player} />}
        <Suspense fallback={null}>
          {env.skyHdri ? (
            <Environment
              files={`/hdri/${env.skyHdri}`}
              background
              environmentIntensity={env.skyIntensity}
            />
          ) : (
            <Environment
              background
              environmentIntensity={env.skyIntensity}
              resolution={256}
            >
              <Sky sunPosition={env.sunDirection} turbidity={2} rayleigh={0.6} />
            </Environment>
          )}
          {!env.skyHdri && <SkyClouds sun={env.sunDirection} sunColor={env.sunColor} />}
          {children}
        </Suspense>
        <PostFX tier={tier} />
      </Canvas>
      {player && touch && <TouchControls />}
    </>
  )
}

/** 세로 화면에서는 좌우가 너무 좁게 보인다: 가로 시야가 가로 화면의 세로 시야(70도)만큼은 되게 넓힌다 */
function PortraitFov() {
  const camera = useThree((s) => s.camera)
  const aspect = useThree((s) => s.size.width / s.size.height)
  useEffect(() => {
    if (!(camera instanceof PerspectiveCamera)) return
    const half = Math.tan((70 * Math.PI) / 360)
    camera.fov =
      aspect < 1 ? Math.min(100, (Math.atan(half / aspect) * 360) / Math.PI) : 70
    camera.updateProjectionMatrix()
  }, [camera, aspect])
  return null
}
