const U = 'http://localhost:5173/'
export default async (a) => {
  const cut = async (url, s = 12) => { a.rec(false); await a.go(U + url, s) }
  await a.js(`sessionStorage.setItem('tour-seen','1')`)
  // 1 입장
  a.rec(false); await a.go(U, 1.2)
  a.mark('intro'); a.rec(true); await a.sleep(9)
  a.mark('map'); await a.tap('KeyM'); await a.sleep(5); await a.click(1380, 817); await a.sleep(1.2)
  // 2 대로
  await cut('?at=0,44,0'); a.mark('walk'); a.rec(true); await a.sleep(0.8); await a.hold('KeyW', 6.5); await a.sleep(0.6)
  // 3 자판기
  await cut('?at=-15.4,42,0'); a.mark('vending'); a.rec(true); await a.sleep(0.6); await a.hold('KeyW', 0.3); await a.sleep(1.2)
  await a.tap('KeyE'); await a.sleep(2.8); await a.click(964, 296); await a.sleep(1.4); await a.click(1116, 590); await a.sleep(9.5)
  // 4 광고판
  await cut('?at=-18,43,0'); a.mark('adboard'); a.rec(true); await a.sleep(1.5); await a.click(720, 320); await a.sleep(4.5)
  // 5 감쓰
  await cut('?at=6.5,34.3,-90'); a.mark('gamss'); a.rec(true); await a.sleep(0.5); await a.hold('KeyW', 0.35); await a.sleep(3)
  // 6 영화관
  await cut('?at=8.5,22.5,-90'); a.mark('cinema'); a.rec(true); await a.sleep(1.5); await a.tap('KeyE'); await a.sleep(0.4); a.rec(false); await a.sleep(2.2); a.rec(true); await a.sleep(7)
  await a.click(1300, 544); await a.sleep(6)
  // 7 법원
  await cut('?at=0,-21.5,0'); a.mark('court'); a.rec(true); await a.sleep(1.5); await a.tap('KeyE'); await a.sleep(0.6); a.rec(false); await a.sleep(6)
  a.rec(true); await a.sleep(1); await a.hold('KeyW', 0.6); await a.hold('ArrowLeft', 0.87); await a.hold('KeyW', 0.6); await a.sleep(1)
  await a.tap('KeyE'); await a.sleep(3.5)
  await a.click(960, 540); await a.sleep(2.2); await a.click(960, 624); await a.sleep(7)
  for (let i = 0; i < 3; i++) { await a.click(982, 1064); await a.sleep(5.5) }
  // 8 마무리
  await cut('?at=0,46,180'); a.mark('end-shot'); a.rec(true); await a.sleep(4.5)
}
