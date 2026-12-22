import { useGLTF, useVideoTexture } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect, useState } from 'react'
import { MathUtils, Mesh, type PerspectiveCamera } from 'three'
import { withKTX2 } from '../../core/loaders'
import { TRAILER_URL } from '../../data/spaces/cinema'
import { Lightmap } from '../plaza/PlazaScene'
import { useCinemaStore } from './store'
import { SCREEN, SCREEN_FILL, SEAT_EYE, TOP_MARGIN, TRAILER_DELAY } from './layout'

export const CINEMA_MODEL = '/models/cinema/cinema.glb'
export const CINEMA_LIGHTMAP = '/models/cinema/cinema_lightmap.ktx2'

/** 후처리 노출이 바깥 햇빛에 맞춰져 있어 구운 실내등이 그대로면 하얗게 뜬다 */
const LIGHT_GAIN = 0.38

/**
 * 상영관. scripts/bake/cinema.py 로 만든 방에 앉아 스크린을 본다. 걷지도 고개를 돌리지도 않는다.
 * 스크린은 빈 막으로 구워져 있고, 예고편(TRAILER_URL)이 있으면 그 앞에 영상을 건다.
 */
export function CinemaScene() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(CINEMA_MODEL, false, true, withKTX2(gl))

  // 자리에 앉고 조금 있다가 상영을 시작한다
  const [started, setStarted] = useState(false)
  useEffect(() => {
    const t = setTimeout(() => setStarted(true), TRAILER_DELAY * 1000)
    return () => clearTimeout(t)
  }, [])

  // 게임이 열리면 상영관은 더 그리지 않는다. 뒤에서 계속 그리면 게임이 버벅거린다. 마지막 장면은 그대로 남는다
  const ended = useCinemaStore((s) => s.ended)
  const setFrameloop = useThree((s) => s.setFrameloop)
  useEffect(() => {
    if (!ended) return
    setFrameloop('never')
    return () => setFrameloop('always')
  }, [ended, setFrameloop])

  useEffect(() => {
    scene.traverse((obj) => {
      if (obj instanceof Mesh) obj.receiveShadow = obj.castShadow = false
    })
  }, [scene])

  return (
    <>
      <primitive object={scene} />
      <Lightmap url={CINEMA_LIGHTMAP} root={scene} gain={LIGHT_GAIN} />
      {TRAILER_URL && started && <Trailer url={TRAILER_URL} />}
      <Seat />
    </>
  )
}

/**
 * 스크린에 건 예고편. 영상 비율이 스크린(16:9)과 다르면 폭에 맞추고 위아래는 검은 띠로 채운다.
 * 한 번만 틀고, 끝나면 게임이 열린다(CinemaHud). 소리를 켜고 튼다. 브라우저가 막으면(광장을 거치지 않고 바로 연 경우) 소리 없이 틀다가 첫 클릭이나 키에 켠다
 */
function Trailer({ url }: { url: string }) {
  const map = useVideoTexture(url, { muted: true, loop: false })
  const video = map.image as HTMLVideoElement
  useEffect(() => {
    const on = () => {
      video.muted = false
      return video.play()
    }
    video.addEventListener('ended', useCinemaStore.getState().end, { once: true })
    const events = ['pointerdown', 'keydown'] as const
    const later = () =>
      void on().then(() => events.forEach((e) => removeEventListener(e, later)))
    on().catch(() => {
      video.muted = true
      void video.play()
      events.forEach((e) => addEventListener(e, later))
    })
    return () => events.forEach((e) => removeEventListener(e, later))
  }, [video])
  // 건너뛰면 예고편을 멈춘다. 소리가 게임 밑에서 계속 나지 않게
  useEffect(() => useCinemaStore.subscribe((s) => s.ended && video.pause()), [video])
  const [x, y, z] = SCREEN.center
  const height = Math.min(
    SCREEN.height,
    (SCREEN.width * video.videoHeight) / video.videoWidth,
  )
  return (
    <>
      <mesh position={[x, y, z]}>
        <planeGeometry args={[SCREEN.width, SCREEN.height]} />
        <meshBasicMaterial color="#000" />
      </mesh>
      <mesh position={[x, y, z + 0.01]}>
        <planeGeometry args={[(height * video.videoWidth) / video.videoHeight, height]} />
        <meshBasicMaterial map={map} toneMapped={false} />
      </mesh>
    </>
  )
}

/**
 * 자리에 앉힌 카메라. 움직이지 않는다.
 * 스크린이 화면 폭의 SCREEN_FILL 을 차지하게 화각을 맞춘다
 */
function Seat() {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const aspect = useThree((s) => s.size.width / s.size.height)

  useEffect(() => {
    const dist = SEAT_EYE[2] - SCREEN.center[2]
    // 세로로 긴 화면에서는 화각이 끝없이 커지니 75도에서 막는다
    const fov = Math.min(
      75,
      MathUtils.radToDeg(2 * Math.atan(SCREEN.width / 2 / dist / (SCREEN_FILL * aspect))),
    )
    const top = Math.atan((SCREEN.center[1] + SCREEN.height / 2 - SEAT_EYE[1]) / dist)
    camera.fov = fov
    camera.position.set(...SEAT_EYE)
    camera.rotation.set(top - MathUtils.degToRad(fov) * (0.5 - TOP_MARGIN), 0, 0)
    camera.updateProjectionMatrix()
  }, [camera, aspect])
  return null
}
