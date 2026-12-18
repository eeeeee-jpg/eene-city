import { create } from 'zustand'
import {
  DEFAULT_ENVIRONMENT,
  ENVIRONMENTS,
  type EnvironmentState,
  type TimeOfDay,
} from '../data/environment'

/** ?time=noon 으로 시간대를 골라 연다. 시간대를 확정하기 전 비교용 */
function initialEnvironment(): EnvironmentState {
  const time = new URLSearchParams(location.search).get('time')
  return time && time in ENVIRONMENTS
    ? ENVIRONMENTS[time as TimeOfDay]
    : DEFAULT_ENVIRONMENT
}

interface EnvironmentStore {
  env: EnvironmentState
  /** 2단계에서 시계·날씨 API가 이걸 호출한다 */
  set: (patch: Partial<EnvironmentState>) => void
  reset: () => void
}

export const useEnvironmentStore = create<EnvironmentStore>((set) => ({
  env: initialEnvironment(),
  set: (patch) => set((s) => ({ env: { ...s.env, ...patch } })),
  reset: () => set({ env: DEFAULT_ENVIRONMENT }),
}))
