import { Html } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import { useCallback, useEffect, useState } from 'react'
import { Box3, Raycaster, Vector2, Vector3 } from 'three'
import { caseOf } from '../../data/portfolio'
import { BREAK_SIGN, PENDING_SIGN, STREET_TEXT } from '../../data/spaces'
import type { PortfolioId } from '../../data/types'
import { useCityStore } from '../../stores/cityStore'
import { SoonSign } from './SoonSign'
import '../court/court.css'

/** 물건을 직접 눌러 열 수 있는 거리 (m) */
const REACH = 12

/**
 * 길거리 오브젝트 앞. 가까이 서서 바라보면 안내가 뜨고 E나 클릭으로 케이스의 첫 링크를 새 탭에 연다.
 * 본문이나 embed 가 있거나 첫 링크가 PDF면 새 탭 대신 화면 오른쪽 케이스 패널에 띄운다.
 * sign 자리에는 팻말이 늘 걸려 있고 가까이 가면 흔들린다: 열 것이 없으면 COMING SOON, 있으면 BREAK TIME.
 * sign: 팻말 자리와 보는 방향 [x, y, z, yaw]
 * at: 오브젝트 자리 (three 좌표 x, z). scripts/bake 에서 놓은 자리와 같아야 한다
 * radius: 안내가 뜨는 거리. 다가갈 수 없는 큰 물건(전광판, 기차)은 넓힌다
 * box: 물건의 상자 [minX, minY, minZ, maxX, maxY, maxZ]. 주면 물건을 직접 눌러도 열린다 (REACH 안에서)
 */
export function StreetLink({
  id,
  at,
  radius = 3,
  sign,
  box,
}: {
  id: PortfolioId
  at: [number, number]
  radius?: number
  sign?: [number, number, number, number]
  box?: [number, number, number, number, number, number]
}) {
  const item = caseOf(id)
  const url = item?.links?.[0]?.url
  const panel = !!item?.body || !!item?.embed || !!url?.endsWith('.pdf')
  const can = panel || !!url
  const [near, setNear] = useState(false)

  useFrame(({ camera }) => {
    const dx = at[0] - camera.position.x
    const dz = at[1] - camera.position.z
    const facing =
      -Math.sin(camera.rotation.y) * dx - Math.cos(camera.rotation.y) * dz > 0
    const now = facing && Math.hypot(dx, dz) < radius
    if (now !== near) setNear(now)
  })

  const open = useCallback(() => {
    if (!panel) return void (url && window.open(url, '_blank', 'noopener'))
    // 마우스로 시점을 돌리는 중이면 커서가 없다. 풀어 줘야 패널을 누를 수 있다
    document.exitPointerLock()
    useCityStore.getState().openPanel(id)
  }, [panel, url, id])

  const camera = useThree((s) => s.camera)
  const canvas = useThree((s) => s.gl.domElement)
  useEffect(() => {
    if (!box || !can) return
    const bounds = new Box3(
      new Vector3(box[0], box[1], box[2]),
      new Vector3(box[3], box[4], box[5]),
    )
    const ray = new Raycaster()
    const hit = new Vector3()
    const click = (e: MouseEvent) => {
      // 시점을 돌리는 중이면 커서가 없다: 화면 가운데(조준점)로 누른 것으로 본다
      const r = canvas.getBoundingClientRect()
      const aim =
        document.pointerLockElement === canvas
          ? new Vector2(0, 0)
          : new Vector2(
              ((e.clientX - r.left) / r.width) * 2 - 1,
              1 - ((e.clientY - r.top) / r.height) * 2,
            )
      ray.setFromCamera(aim, camera)
      if (!ray.ray.intersectBox(bounds, hit) || hit.distanceTo(camera.position) > REACH)
        return
      // 걷기(Player)가 같은 누름으로 커서를 잠그지 않게 먼저 받아 막는다. 잠기면 패널을 누를 수 없다
      e.stopImmediatePropagation()
      open()
    }
    canvas.addEventListener('pointerdown', click, true)
    return () => canvas.removeEventListener('pointerdown', click, true)
  }, [box, can, camera, canvas, open])

  useEffect(() => {
    if (!near || !can) return
    const key = (e: KeyboardEvent) => e.code === 'KeyE' && open()
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [near, can, open])

  return (
    <>
      {sign && (
        <SoonSign pose={sign} sway={near} text={can ? BREAK_SIGN : PENDING_SIGN} />
      )}
      {near && can && (
        <Html center position={[at[0], 1.7, at[1]]}>
          <div className="court-hud court-door">
            <button className="court-prompt" onClick={open}>
              <kbd>E</kbd>
              {STREET_TEXT[id]}
            </button>
          </div>
        </Html>
      )}
    </>
  )
}
