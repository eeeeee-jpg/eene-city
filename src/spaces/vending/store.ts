import { create } from 'zustand'
import type { PortfolioId } from '../../data/types'

/** idle: 고르는 중 → turning: 다이얼이 돈다 → falling: 떨어진다 → served: 손에 들어온다 → page: 프로젝트 페이지 */
export type Phase = 'idle' | 'turning' | 'falling' | 'served' | 'page'
export const DURATION: Record<Phase, number> = {
  idle: Infinity,
  turning: 0.7,
  falling: 0.9,
  served: 1.2,
  page: Infinity,
}
const ORDER: Phase[] = ['idle', 'turning', 'falling', 'served', 'page']
const now = () => performance.now() / 1000

interface VendingStore {
  picked: PortfolioId | null
  phase: Phase
  /** 지금 단계가 시작된 때 (초) */
  since: number
  pick: (id: PortfolioId) => void
  turn: () => void
  /** 단계 시간이 다 되면 다음으로 넘긴다. 매 프레임 부른다 */
  tick: () => void
  back: () => void
  /** 길의 자판기: 앞에 다가서서 화면을 채운 상태 */
  focused: boolean
  enter: () => void
  leave: () => void
}

export const useVendingStore = create<VendingStore>((set, get) => ({
  picked: null,
  phase: 'idle',
  since: 0,
  pick: (id) => get().phase === 'idle' && set({ picked: id }),
  turn: () =>
    get().phase === 'idle' && get().picked && set({ phase: 'turning', since: now() }),
  tick: () => {
    const { phase, since } = get()
    if (now() - since >= DURATION[phase])
      set({ phase: ORDER[ORDER.indexOf(phase) + 1], since: now() })
  },
  back: () => set({ picked: null, phase: 'idle' }),
  focused: false,
  enter: () => set({ focused: true }),
  leave: () => set({ focused: false, picked: null, phase: 'idle' }),
}))
export const elapsed = () => now() - useVendingStore.getState().since
