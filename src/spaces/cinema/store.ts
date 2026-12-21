import { create } from 'zustand'

/** 상영관의 진행: 예고편이 끝났는가. 끝나면 화면(CinemaHud)이 게임을 연다 */
export const useCinemaStore = create<{ ended: boolean; end: () => void }>((set) => ({
  ended: false,
  end: () => set({ ended: true }),
}))
