import type { Object3D } from 'three'
import { create } from 'zustand'

/** 지금 윤곽선을 켤 물체들. 공간이 넣고 빼고, 후처리(src/core/PostFX.tsx)가 그린다 */
export const useOutlineStore = create<{
  objects: Object3D[]
  add: (list: Object3D[]) => void
  remove: (list: Object3D[]) => void
}>((set) => ({
  objects: [],
  add: (list) => set((s) => ({ objects: [...s.objects, ...list] })),
  remove: (list) => set((s) => ({ objects: s.objects.filter((o) => !list.includes(o)) })),
}))
