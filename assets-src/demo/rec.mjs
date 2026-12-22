// 보이지 않는 크롬(원격 디버깅)에서 사이트를 돌리며 화면을 프레임으로 받는다.
// node rec.mjs <scene.mjs> <outdir>
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
const PORT = 9333
const [sceneFile, out] = process.argv.slice(2)
fs.mkdirSync(out, { recursive: true })
const targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()
const page = targets.find((t) => t.type === 'page')
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((r) => (ws.onopen = r))
let id = 0
const wait = new Map()
const frames = []
const marks = []
let recording = false
ws.onmessage = (m) => {
  const d = JSON.parse(m.data)
  if (d.id && wait.has(d.id)) { wait.get(d.id)(d.result ?? d.error); wait.delete(d.id) }
  if (d.method === 'Page.screencastFrame') {
    send('Page.screencastFrameAck', { sessionId: d.params.sessionId })
    if (!recording) return
    const f = path.join(out, String(frames.length).padStart(6, '0') + '.jpg')
    fs.writeFileSync(f, Buffer.from(d.params.data, 'base64'))
    frames.push([f, d.params.metadata.timestamp])
  }
}
const send = (method, params = {}) => new Promise((r) => { wait.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
const sleep = (s) => new Promise((r) => setTimeout(r, s * 1000))
const VK = { KeyW: 87, KeyA: 65, KeyS: 83, KeyD: 68, KeyE: 69, KeyM: 77, Tab: 9, Escape: 27, ArrowLeft: 37, ArrowRight: 39, Space: 32 }
const api = {
  sleep,
  go: async (url, s = 22) => { await send('Page.navigate', { url }); await sleep(s) },
  down: (code) => send('Input.dispatchKeyEvent', { type: 'rawKeyDown', code, key: code.replace('Key', '').toLowerCase(), windowsVirtualKeyCode: VK[code] }),
  up: (code) => send('Input.dispatchKeyEvent', { type: 'keyUp', code, key: code.replace('Key', '').toLowerCase(), windowsVirtualKeyCode: VK[code] }),
  hold: async (code, s) => { await api.down(code); await sleep(s); await api.up(code) },
  tap: async (code) => { await api.down(code); await sleep(0.08); await api.up(code) },
  move: (x, y) => send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y }),
  click: async (x, y) => {
    await api.move(x, y); await sleep(0.15)
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 })
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 })
  },
  wheel: (x, y, dy) => send('Input.dispatchMouseEvent', { type: 'mouseWheel', x, y, deltaX: 0, deltaY: dy }),
  js: async (expression) => (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result?.value,
  rec: (on) => { recording = on },
  mark: (label) => marks.push([label, frames.length]),
  shot: async (name) => { const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 80 }); fs.writeFileSync(path.join(out, name + '.jpg'), Buffer.from(r.data, 'base64')) },
}
await send('Page.enable')
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false })
await send('Page.startScreencast', { format: 'jpeg', quality: 88, everyNthFrame: 1 })
const scene = (await import(pathToFileURL(path.resolve(sceneFile)).href)).default
await scene(api)
recording = false
await send('Page.stopScreencast')
// 프레임마다 실제 간격을 적어 ffmpeg 가 제 속도로 잇게 한다
let list = 'ffconcat version 1.0\n'
frames.forEach(([f, t], i) => { const d = Math.min(i + 1 < frames.length ? frames[i + 1][1] - t : 0.033, 0.2); frames[i][2] = d; list += `file '${path.basename(f)}'\nduration ${Math.max(d, 0.001).toFixed(4)}\n` })
fs.writeFileSync(path.join(out, 'list.txt'), list)
let acc = 0; const at = frames.map((f) => { const t0 = acc; acc += f[2]; return t0 })
fs.writeFileSync(path.join(out, 'marks.json'), JSON.stringify(marks.map(([l, i]) => [l, +(at[i] ?? acc).toFixed(2)]).concat([['end', +acc.toFixed(2)]])))
console.log('video seconds', acc.toFixed(1))
const span = frames.length ? frames.at(-1)[1] - frames[0][1] : 0
console.log('frames', frames.length, 'seconds', span.toFixed(1), 'fps', (frames.length / (span || 1)).toFixed(1))
ws.close()
