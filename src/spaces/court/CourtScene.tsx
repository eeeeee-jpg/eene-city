import { useGLTF } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  DoubleSide,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  PerspectiveCamera,
  Quaternion,
  Vector3,
  type Texture,
} from 'three'
import { withKTX2 } from '../../core/loaders'
import { colliders, collidersFrom, fence } from '../../core/player/collision'
import { EYE_HEIGHT, input } from '../../core/player/input'
import { Lightmap } from '../plaza/PlazaScene'
import { live, liftOf, toWorld } from './embed'
import {
  CLOSEUP_FOV,
  EXIT_REACH,
  COURT_BOUNDS,
  JUROR_COLORS,
  LOOK_AHEAD,
  LOOK_JUDGE,
  SEAT_EYE,
  SEAT_REACH,
  SPOT_OF,
  TRIAL_FOV,
  type Spot,
} from './layout'
import { makeSprites, SPRITE_ASPECT } from './sprites'
import { useTrialStore } from './trialStore'

export const COURT_MODEL = '/models/court/court.glb'
export const COURT_LIGHTMAP = '/models/court/court_lightmap.ktx2'

/** 후처리 노출이 바깥 햇빛에 맞춰져 있어 구운 실내등이 그대로면 하얗게 뜬다 */
const LIGHT_GAIN = 0.45
/** 그림이 조명을 받지 않아 방보다 밝게 뜬다. 방의 밝기에 맞춰 누른다 */
const SPRITE_TINT = 0.62

/**
 * 법정. scripts/bake/court.py 로 만든 방에 원작 픽셀 인물을 세운다.
 * 재판은 TrialHud 가 띄운 원작이 그대로 진행하고, 여기서는 그 인물들의 위치와 상태를 따라간다.
 */
export function CourtScene() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(COURT_MODEL, false, true, withKTX2(gl))

  useEffect(() => {
    scene.traverse((obj) => {
      if (obj instanceof Mesh) obj.receiveShadow = false
    })
    colliders.splice(0, colliders.length, ...collidersFrom(scene), ...fence(COURT_BOUNDS))
    return () => {
      colliders.length = 0
    }
  }, [scene])

  return (
    <>
      <primitive object={scene} />
      <Lightmap url={COURT_LIGHTMAP} root={scene} gain={LIGHT_GAIN} />
      <Cast />
      <Seat />
    </>
  )
}

/** 무릎 꿇은 인물의 키 (선 키의 배수) */
const KNEEL = 0.6
/** 말할 때 카메라가 따라가는 인물 */
const SPEAKERS = ['judge', 'prosecutor', 'defender']

/** 재판장, 검사, 변호인, 배심원 여섯. 원작이 입장시키기 전에는 아무도 없다 */
function Cast() {
  const sprites = useMemo(() => makeSprites(JUROR_COLORS), [])
  useEffect(
    () => () => {
      const all = [sprites.judge, sprites.prosecutor, sprites.defender]
      all.forEach((p) => (p.closed.dispose(), p.open.dispose()))
      sprites.jurors.forEach((t) => t.dispose())
    },
    [sprites],
  )

  // 원작이 법정 평면도에 붙이는 효과(폭죽, 바닥 치는 먼지)를 3D 인물이 있는 곳으로 옮긴다
  useFrame(() => {
    const o = live.original
    if (!o) return
    for (const fx of o.court.querySelectorAll<HTMLElement>(
      ':scope > .fx:not([data-moved])',
    )) {
      const left = parseFloat(/([\d.]+)%/.exec(fx.style.left)?.[1] ?? '50')
      const owner = left < 50 ? o.els.prosecutor : o.els.defender
      fx.style.transform = owner?.style.transform ?? ''
      fx.dataset.moved = '1'
    }
  })

  return (
    <>
      {Object.entries(SPOT_OF).map(([id, spot]) => {
        const juror = /^j(\d)$/.exec(id)
        const frames = juror
          ? { closed: sprites.jurors[Number(juror[1]) - 2]! }
          : sprites[id as 'judge' | 'prosecutor' | 'defender']
        return <Figure key={id} id={id} spot={spot} {...frames} />
      })}
    </>
  )
}

/**
 * 서 있는 그림 한 장. 늘 보는 사람 쪽으로 돈다(세로축만).
 * 원작의 같은 인물(els[id])을 따라 걷고, 입을 움직이고, 뛰고, 무릎 꿇는다.
 * 원작의 이름표(말풍선 점, 투표 표시 포함)는 이 그림의 머리 위로 옮겨 놓는다.
 */
function Figure({
  id,
  spot,
  closed,
  open,
}: {
  id: string
  spot: Spot
  closed: Texture
  open?: Texture
}) {
  const mesh = useRef<Mesh>(null)
  const material = useMemo(
    () =>
      new MeshBasicMaterial({
        map: closed,
        alphaTest: 0.5,
        side: DoubleSide,
        color: 0xffffff,
      }),
    [closed],
  )
  useEffect(() => {
    material.color.setScalar(SPRITE_TINT)
    return () => material.dispose()
  }, [material])
  const head = useMemo(() => new Vector3(), [])
  /** 이름표에 지금 걸어 둔 이동(px) */
  const shift = useRef<[number, number]>([0, 0])

  useFrame(({ camera, size }) => {
    const m = mesh.current
    if (!m) return
    const o = live.original
    const el = o?.els[id]
    const seat2d = o?.AVATARS.find((a) => a.id === id)
    // 원작의 클로즈업에는 재판장만 나온다
    const cut = id !== 'judge' && !!o?.closeup.classList.contains('show')
    m.visible = !!el && !cut && !el.classList.contains('out')
    if (el && cut) {
      shift.current = [-9999, 0]
      el.style.transform = 'translate(-9999px, 0px)'
    }
    if (!o || !el || !seat2d || !m.visible) return

    const style = el.ownerDocument.defaultView!.getComputedStyle(el)
    const [x, y, z] = toWorld(spot.at, seat2d, {
      x: (parseFloat(style.left) / o.court.clientWidth) * 100,
      y: (parseFloat(style.top) / o.court.clientHeight) * 100,
    })
    const squash = el.classList.contains('kneel') ? KNEEL : 1
    const tall = spot.height * squash
    const lift = liftOf(style.translate, el.offsetHeight) * spot.height
    m.scale.y = squash
    m.position.set(x, y + tall / 2 + lift, z)
    m.rotation.y = Math.atan2(camera.position.x - x, camera.position.z - z)
    material.map = open && el.classList.contains('talk-open') ? open : closed
    if (SPEAKERS.includes(id) && el.classList.contains('talking')) {
      live.focus = [x, y + tall * 0.7, z]
    }

    head.set(x, y + tall + lift, z).project(camera)
    const box = el.getBoundingClientRect()
    const [dx, dy] = shift.current
    shift.current =
      head.z < 1
        ? [
            ((head.x + 1) / 2) * size.width - (box.left + box.width / 2 - dx),
            ((1 - head.y) / 2) * size.height - (box.top - dy),
          ]
        : [-9999, 0] // 등 뒤에 있는 사람
    el.style.transform = `translate(${shift.current[0]}px, ${shift.current[1]}px)`
  })

  return (
    <mesh ref={mesh} visible={false} material={material}>
      <planeGeometry args={[spot.height * SPRITE_ASPECT, spot.height]} />
    </mesh>
  )
}

const near = (p: { x: number; z: number }, r: { x: number; z: number; radius: number }) =>
  Math.hypot(p.x - r.x, p.z - r.z) < r.radius

/**
 * 걸어 다닐 때는 자리·문 가까이에 왔는지 알리고, 재판 중에는 카메라를 배심원석에 앉혀
 * 말하는 사람을 보게 한다. 원작이 재판장 클로즈업으로 넘어가면 재판장을 당겨 본다.
 */
function Seat() {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const phase = useTrialStore((s) => s.phase)
  const [eye, target, look, want] = useMemo(
    () => [new Vector3(...SEAT_EYE), new Vector3(), new Matrix4(), new Quaternion()],
    [],
  )
  const wideFov = useRef(camera.fov)

  useEffect(() => {
    const seated = phase !== 'walking'
    input.frozen = seated
    if (seated) {
      document.exitPointerLock()
      wideFov.current = camera.fov
      live.focus = null
    } else if (camera.position.distanceTo(eye) < 0.5) {
      // 일어나면 자리 뒤 통로에 선다
      camera.position.set(SEAT_REACH.x, EYE_HEIGHT, SEAT_REACH.z)
      camera.rotation.set(0, 0, 0)
      camera.fov = wideFov.current
      camera.updateProjectionMatrix()
    }
    return () => {
      input.frozen = false
    }
  }, [phase, camera, eye])

  useFrame((_, delta) => {
    const s = useTrialStore.getState()
    if (s.phase === 'walking') {
      const p = camera.position
      s.setNear(near(p, SEAT_REACH) ? 'seat' : near(p, EXIT_REACH) ? 'exit' : null)
      return
    }
    const k = 1 - Math.exp(-delta * 4)
    const closeup = !!live.original?.closeup.classList.contains('show')
    camera.position.lerp(eye, k)
    target.set(...(closeup ? LOOK_JUDGE : (live.focus ?? LOOK_AHEAD)))
    look.lookAt(eye, target, camera.up)
    camera.quaternion.slerp(want.setFromRotationMatrix(look), k)
    camera.fov += ((closeup ? CLOSEUP_FOV : TRIAL_FOV) - camera.fov) * k
    camera.updateProjectionMatrix()
  })

  return null
}
