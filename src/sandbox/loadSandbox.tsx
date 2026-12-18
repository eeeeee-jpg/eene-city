import { lazy, Suspense, type ReactElement } from 'react'

/**
 * 공간 하나를 단독으로 연다. ?sandbox=cafe
 *
 * 공간을 맡으면 src/sandbox/pages/<공간>.tsx 를 같이 만든다.
 * 이게 없으면 완료가 아니다.
 */
const pages = import.meta.glob('./pages/*.tsx')

export function loadSandbox(name: string): ReactElement {
  const key = `./pages/${name}.tsx`
  const loader = pages[key]
  if (!loader) {
    return <div style={{ padding: 24 }}>샌드박스 페이지 없음: {name}</div>
  }
  const Page = lazy(loader as never)
  return (
    <Suspense fallback={<div style={{ padding: 24 }}>로딩</div>}>
      <Page />
    </Suspense>
  )
}
