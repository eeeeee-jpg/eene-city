const U = 'http://localhost:5173/'
export default async (a) => {
  const cut = async (url, s = 12) => { a.rec(false); await a.go(U + url, s) }
  const press = (t) => a.js(`[...document.querySelectorAll('button')].find(b=>b.innerText.includes('${t}'))?.click()`)
  // 1 입장: 투어 맵이 먼저 뜬다
  a.rec(false); await a.go(U, 0.2)
  for (let i = 0; i < 100 && !(await a.js(`!!document.querySelector('canvas')`)); i++) await a.sleep(0.1)
  await a.sleep(0.6)
  a.mark('EENE CITY · 걸어 다니며 보는 포트폴리오'); a.rec(true)
  for (let i = 0; i < 100 && !(await a.js(`!!document.querySelector('.tour-open')`)); i++) await a.sleep(0.1)
  a.mark('차에서 내리면 투어 맵 · 번호마다 프로젝트가 하나'); await a.sleep(5); await a.click(1380, 817); await a.sleep(2)
  // 2 대로
  await cut('?at=0,44,0'); a.mark('건물마다 작업이 하나씩 들어 있다'); a.rec(true); await a.sleep(0.8); await a.hold('KeyW', 6.5); await a.sleep(0.6)
  // 3 자판기: 스타벅스
  await cut('?at=-15.4,42,0'); a.mark('걷기 싫으면 자판기에서 초콜릿을 뽑는다'); a.rec(true); await a.sleep(0.6); await a.hold('KeyW', 0.3); await a.sleep(1.2)
  await a.tap('KeyE'); await a.sleep(2.8); await a.click(964, 296); await a.sleep(1.4); await a.click(1116, 590); await a.sleep(6)
  a.mark('초콜릿 하나가 프로젝트 하나 · 스타벅스 UX/UI 개선'); await a.sleep(4)
  await a.js(`document.querySelector('.panel-tabs button')?.click()`); await a.sleep(4.5)
  // 4 광고판
  await cut('?at=-18,43,0'); a.mark('광고판을 누르면 오프닷이 열린다'); a.rec(true); await a.sleep(1.5); await a.click(720, 320); await a.sleep(5)
  // 5 감쓰
  await cut('?at=6.5,34.3,-90'); a.mark('길거리의 감쓰는 출시한 앱으로 이어진다'); a.rec(true); await a.sleep(0.5); await a.hold('KeyW', 0.35); await a.sleep(1.5); await a.tap('KeyE'); await a.sleep(5.5)
  // 6 회사: Sign
  await cut('?at=-6,-15,90'); a.mark('BREAK TIME 이 걸린 회사에는 Sign: 사인해 주세요'); a.rec(true); await a.sleep(2); await a.tap('KeyE'); await a.sleep(2.5)
  for (let i = 0; i < 4; i++) { await a.wheel(1700, 600, 260); await a.sleep(0.7) }
  await a.sleep(1)
  // 7 영화관
  await cut('?at=8.5,22.5,-90'); a.mark('영화관에서는 예고편을 보고 게임으로'); a.rec(true); await a.sleep(1.5); await a.tap('KeyE'); await a.sleep(0.4); a.rec(false); await a.sleep(2.6); a.rec(true); await a.sleep(7)
  await press('Skip'); await a.sleep(7)
  // 8 법원
  await cut('?at=0,-21.5,0'); a.mark('법원에서는 배심원석에 앉아 연애재판을 본다'); a.rec(true); await a.sleep(1.5); await a.tap('KeyE'); await a.sleep(0.6); a.rec(false); await a.sleep(6.5)
  a.rec(true); await a.sleep(1); await a.hold('KeyW', 0.6); await a.hold('ArrowLeft', 0.87); await a.hold('KeyW', 0.6); await a.sleep(1)
  await a.tap('KeyE'); await a.sleep(3.5)
  await a.click(960, 540); await a.sleep(2.2); await a.click(960, 624); await a.sleep(7)
  for (let i = 0; i < 3; i++) { await a.click(982, 1064); await a.sleep(5.5) }
  // 9 마무리
  await cut('?at=0,46,180'); a.mark('EENE CITY'); a.rec(true); await a.sleep(4.5)
  console.log('errs', JSON.stringify([...new Set(a.errs)]))
}
