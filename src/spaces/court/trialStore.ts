import { create } from 'zustand'

interface TrialStore {
  /** walking: 걸어 다님. trial: 배심원석에 앉아 원작 재판을 보는 중 */
  phase: 'walking' | 'trial'
  /** 걸어 다닐 때 가까이 있는 것 */
  near: 'seat' | 'exit' | null
  sit: () => void
  stand: () => void
  setNear: (near: TrialStore['near']) => void
}

export const useTrialStore = create<TrialStore>((set, get) => ({
  phase: 'walking',
  near: null,
  sit: () => set({ phase: 'trial', near: null }),
  stand: () => set({ phase: 'walking' }),
  setNear: (near) => get().near !== near && set({ near }),
}))
