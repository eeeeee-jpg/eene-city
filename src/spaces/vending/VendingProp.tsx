import { useGLTF } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  Euler,
  MathUtils,
  Mesh,
  type PerspectiveCamera,
  Quaternion,
  Vector3,
} from 'three'
import { withKTX2 } from '../../core/loaders'
import { input } from '../../core/player/input'
import { VENDING_TEXT as T } from '../../data/spaces/vending'
import { Door } from '../Door'
import { FOV, MACHINE, VENDING_SPOTS, vendingDoor } from './layout'
import { useVendingStore } from './store'
import { dress, EYE_Y, eyeDistance, Shelf, VENDING_MODEL } from './VendingScene'

/** 다가서고 물러나는 빠르기 (1/초) */
const EASE = 6

/**
 * 길에 세운 자판기. 앞에서 E 를 누르거나 자판기를 누르면 그 자리에서 카메라가 다가가 화면을 채운다.
 * 페이지를 옮기지 않는다. 초콜릿을 뽑아 프로젝트를 보고, Esc 로 서 있던 자리에 돌아온다.
 * shortcut: 빛을 굽지 않고 해 그림자만 받는다. 자리가 굳으면 도시 굽기에 넣는다
 */
export function VendingProp({ from, baked = false }: { from: string; baked?: boolean }) {
  const focused = useVendingStore((s) => s.focused)
  const enter = useVendingStore((s) => s.enter)
  const { at, turn, scale = 1 } = VENDING_SPOTS[from] ?? VENDING_SPOTS.plaza!
  const door = vendingDoor(from)
  return (
    <>
      <group
        position={at}
        rotation={[0, turn, 0]}
        scale={scale}
        onClick={(e) => {
          if (focused) return
          e.stopPropagation()
          enter()
        }}
      >
        {/* 클릭을 받는 보이지 않는 몸통. 구운 도시에서는 몸통이 도시 모델에 있다 */}
        {baked ? (
          <mesh position={[0, MACHINE.height / 2, -0.35]}>
            <boxGeometry args={[MACHINE.width, MACHINE.height, 0.7]} />
            <meshBasicMaterial transparent opacity={0} depthWrite={false} />
          </mesh>
        ) : (
          <Machine />
        )}
        <Shelf inert={!focused} />
      </group>
      <Focus at={at} turn={turn} scale={scale} />
      {!focused && (
        <Door
          to="vending"
          from={from}
          spot={door.spot}
          ahead={door.ahead}
          // 레퍼런스 버전에서 2.1m 옆의 광고판 안내와 겹치지 않게
          radius={1.7}
          label={T.enter}
          onEnter={enter}
        />
      )}
    </>
  )
}

/** 굽지 않은 도시에 따로 얹는 몸통 */
function Machine() {
  const gl = useThree((s) => s.gl)
  const { scene } = useGLTF(VENDING_MODEL, false, true, withKTX2(gl))
  const machine = useMemo(() => {
    dress(scene)
    const copy = scene.clone()
    for (const name of ['vend_wall', 'vend_floor', 'vend_dirt', 'vend_streak'])
      copy.getObjectByName(name)?.removeFromParent()
    copy.traverse((obj) => {
      if (obj instanceof Mesh) obj.castShadow = obj.receiveShadow = true
    })
    return copy
  }, [scene])
  return <primitive object={machine} />
}

/** 다가선 동안 카메라를 자판기 정면에 세우고 걷기를 멈춘다. 물러나면 서 있던 자리와 시야로 되돌린다 */
function Focus({
  at,
  turn,
  scale,
}: {
  at: [number, number, number]
  turn: number
  scale: number
}) {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const aspect = useThree((s) => s.size.width / s.size.height)
  const focused = useVendingStore((s) => s.focused)
  const home = useRef<{ pos: Vector3; quat: Quaternion; fov: number } | null>(null)
  const target = useMemo(() => {
    const d = eyeDistance(aspect) * scale
    return {
      pos: new Vector3(
        at[0] + Math.sin(turn) * d,
        at[1] + EYE_Y * scale,
        at[2] + Math.cos(turn) * d,
      ),
      quat: new Quaternion().setFromEuler(new Euler(0, turn, 0, 'YXZ')),
    }
  }, [at, turn, scale, aspect])

  useEffect(() => {
    if (!focused) return
    home.current = {
      pos: camera.position.clone(),
      quat: camera.quaternion.clone(),
      fov: camera.fov,
    }
    input.frozen = true
    document.exitPointerLock()
    return () => {
      input.frozen = false
    }
  }, [focused, camera])

  useFrame((_, dt) => {
    const h = home.current
    if (!h) return
    const k = 1 - Math.exp(-dt * EASE)
    const to = focused ? target : h
    camera.position.lerp(to.pos, k)
    camera.quaternion.slerp(to.quat, k)
    camera.fov = MathUtils.lerp(camera.fov, focused ? FOV : h.fov, k)
    camera.updateProjectionMatrix()
    if (focused) useVendingStore.getState().tick()
    else if (camera.position.distanceTo(h.pos) < 0.02) {
      // 다 물러났다: 정확히 되돌리고 손을 뗀다
      camera.position.copy(h.pos)
      camera.quaternion.copy(h.quat)
      camera.fov = h.fov
      camera.updateProjectionMatrix()
      home.current = null
    }
  })
  return null
}
