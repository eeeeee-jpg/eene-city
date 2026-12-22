import { loadSandbox } from '../sandbox/loadSandbox'

export function App() {
  // ?sandbox=cafe 로 공간 하나만 단독으로 연다.
  // 전체 도시를 띄우지 않고 확인할 수 있어야 여럿이 동시에 작업할 수 있다.
  // 기본 주소는 배포 버전(레퍼런스 버전 광장)이다
  const sandbox = new URLSearchParams(location.search).get('sandbox') ?? 'plaza-ref'
  return loadSandbox(sandbox)
}
