import { create } from 'zustand'
import type { PortfolioId, SpaceId } from '../data/types'

interface CityStore {
  current: SpaceId
  visited: SpaceId[]
  /** 간식, 컵 같은 들고 다니는 것 */
  inventory: string[]
  seen: PortfolioId[]
  /** 열려 있는 케이스 패널. 없으면 null */
  panel: PortfolioId | null
  /** 화면 하단 지역명 자막 */
  caption: string | null
  enter: (id: SpaceId) => void
  pickUp: (item: string) => void
  markSeen: (id: PortfolioId) => void
  openPanel: (id: PortfolioId | null) => void
  showCaption: (text: string | null) => void
}

export const useCityStore = create<CityStore>((set) => ({
  current: 'plaza',
  visited: ['plaza'],
  inventory: [],
  seen: [],
  panel: null,
  caption: null,
  openPanel: (panel) => set({ panel }),
  showCaption: (caption) => set({ caption }),
  enter: (id) =>
    set((s) => ({
      current: id,
      visited: s.visited.includes(id) ? s.visited : [...s.visited, id],
    })),
  pickUp: (item) =>
    set((s) => ({
      inventory: s.inventory.includes(item) ? s.inventory : [...s.inventory, item],
    })),
  markSeen: (id) =>
    set((s) => ({ seen: s.seen.includes(id) ? s.seen : [...s.seen, id] })),
}))
