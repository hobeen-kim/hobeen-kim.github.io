#!/usr/bin/env node
// Keycloak 화면을 라이트와 다크로 한 장씩 찍어 스터디 그림 폴더에 저장한다.
//
//   node shot.mjs keycloak 05-client-list "/admin/master/console/#/saessak-ch05/clients" --admin
//   node shot.mjs oauth 04-consent "/realms/saessak-ch04/protocol/openid-connect/auth?client_id=..." --login minji
//
// 저장하는 곳: docs/.vuepress/public/images/study-{스터디}/{이름}-light.png, -dark.png
//
// 옵션
//   --admin            관리 콘솔에 admin으로 먼저 로그인한다
//   --login 사용자      주소를 열어 나온 로그인 화면을 사용자와 비밀번호 1234로 넘긴 다음의 화면을 찍는다
//   --wait "선택자"     이 요소가 나올 때까지 기다린다
//   --do "자바스크립트"  찍기 전에 실행한다(단추 누르기, 스크롤). 여러 번 쓰면 차례로 실행한다
//   --mark "선택자"     주황 테두리로 가리킨다. 여러 번 쓸 수 있다
//   --clip "선택자"     이 요소만 잘라 찍는다. 여백은 --pad(기본 12)
//   --width 1280 --height 720   화면 크기. 1200보다 좁으면 관리 콘솔의 왼쪽 메뉴가 접힌다.
//                               본문 폭이 740px라 넓게 잡을수록 글자가 작아지니 되도록 --clip으로 잘라 쓴다
//   --banner           관리 콘솔 위쪽의 임시 관리자 띠를 그대로 둔다
//   --out 폴더          다른 곳에 저장한다(시험해 볼 때)
//   --host 주소         다른 서버를 찍는다. 예: --host http://localhost:8290
import { execFileSync, spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const args = process.argv.slice(2)
const [study, name, target] = args
if (!target || target.startsWith('--')) {
  console.error('사용법: node shot.mjs {스터디} {이름} {주소} [옵션]. 옵션은 파일 머리말에 있다.')
  process.exit(2)
}
const one = (k, d) => (args.includes(k) ? args[args.indexOf(k) + 1] : d)
const many = (k) => args.flatMap((a, i) => (a === k ? [args[i + 1]] : []))
const HOST = one('--host', 'http://localhost:8180')
const width = Number(one('--width', 1280))
const height = Number(one('--height', 720))
const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { cwd: path.dirname(fileURLToPath(import.meta.url)) }).toString().trim()
const outDir = one('--out', path.join(root, 'docs/.vuepress/public/images', `study-${study}`))
fs.mkdirSync(outDir, { recursive: true })

// 컴퓨터의 메모리를 아끼려고 Chrome은 한 번에 하나만 띄운다. 앞사람이 끝날 때까지 줄을 선다
const lock = path.join(os.tmpdir(), 'kc-shot.lock')
for (const from = Date.now(), told = { yes: false }; ; await new Promise((r) => setTimeout(r, 700))) {
  try { fs.mkdirSync(lock); break } catch { /* 누가 쓰는 중 */ }
  try { if (Date.now() - fs.statSync(lock).mtimeMs > 70000) fs.rmSync(lock, { recursive: true, force: true }) } catch { /* 방금 끝났다 */ }
  if (!told.yes) { told.yes = true; console.error('다른 화면을 찍는 중이라 기다린다') }
  if (Date.now() - from > 170000) { console.error('3분 가까이 기다렸다. 잠시 뒤에 다시 돌린다'); process.exit(1) }
}
process.on('exit', () => { try { fs.rmSync(lock, { recursive: true, force: true }) } catch {} })

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'kc-shot-'))
const chrome = spawn(process.env.CHROME_BIN ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--hide-scrollbars', 'about:blank'],
  { stdio: ['ignore', 'ignore', 'pipe'] })
process.on('exit', () => {
  try { chrome.kill() } catch {}
  try { fs.rmSync(profile, { recursive: true, force: true }) } catch {}
})
setTimeout(() => { console.error('50초 안에 끝나지 않았다'); process.exit(1) }, 50000).unref()
const port = await new Promise((resolve) => {
  let log = ''
  chrome.stderr.on('data', (d) => {
    log += d
    const m = /ws:\/\/[^:]+:(\d+)\//.exec(log)
    if (m) resolve(Number(m[1]))
  })
})
const tab = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
const ws = new WebSocket(tab.webSocketDebuggerUrl)
await new Promise((r) => { ws.onopen = r })
let seq = 0
const waiting = new Map()
ws.onmessage = (m) => {
  const d = JSON.parse(m.data)
  if (waiting.has(d.id)) { waiting.get(d.id)(d.result ?? d); waiting.delete(d.id) }
}
const send = (method, params = {}) => new Promise((r) => { waiting.set(++seq, r); ws.send(JSON.stringify({ id: seq, method, params })) })
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const js = async (expression) => {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (r?.exceptionDetails) throw new Error(`${expression.slice(0, 80)}: ${r.exceptionDetails.exception?.description ?? r.exceptionDetails.text}`)
  return r?.result?.value
}
const until = async (expression, what, ms = 15000) => {
  for (const end = Date.now() + ms; Date.now() < end; await sleep(150)) {
    try { if (await js(expression)) return } catch { /* 쪽이 바뀌는 중 */ }
  }
  throw new Error(`기다렸지만 나오지 않았다: ${what}`)
}
// 관리 콘솔의 사용자 화면에도 #username 칸이 있으므로, 로그인을 처리하는 주소로 보내는 폼 안에서만 찾는다
const LOGIN = 'document.querySelector(\'form[action*="/login-actions/"]\')'
const asks = (what) => `!!${LOGIN}?.querySelector('${what}')`
const fill = async (user, password) => {
  await until(asks('#username, #password'), '로그인 화면')
  const before = await js('location.href')
  await js(`(() => { const f = ${LOGIN}; const u = f.querySelector('#username'); if (u && !u.readOnly) u.value = ${JSON.stringify(user)};
    const p = f.querySelector('#password'); if (p) p.value = ${JSON.stringify(password)};
    f.querySelector('#kc-login, [type=submit]').click() })()`)
  await until(`location.href !== ${JSON.stringify(before)} || !(${asks('#password')})`, '로그인한 다음 화면')
}

await send('Page.enable')
await send('Runtime.enable')
await send('Network.enable')
await send('Network.setUserAgentOverride', { userAgent: await js('navigator.userAgent'), acceptLanguage: 'ko-KR,ko' })
await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1.5, mobile: false })
const url = target.startsWith('http') ? target : HOST + target
if (args.includes('--admin')) {
  await send('Page.navigate', { url: `${HOST}/admin/master/console/` })
  await fill('admin', 'admin')
  await until('!!document.querySelector("nav, [data-testid=nav-item-realms]")', '관리 콘솔')
}
for (const scheme of ['light', 'dark']) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
  await send('Page.navigate', { url: 'about:blank' })
  await send('Page.navigate', { url })
  if (one('--login')) {
    // 계정 콘솔처럼 스크립트가 로그인 화면으로 보내는 쪽은 한 박자 늦게 나온다. 처음(라이트)에는 반드시 기다린다
    try {
      await until(asks('#username, #password'), '로그인 화면', scheme === 'light' ? 20000 : 3500)
      await fill(one('--login'), '1234')
      await until('document.readyState === "complete"', '로그인한 다음 화면')
      if (await js(asks('#password'))) await fill(one('--login'), '1234') // 아이디를 먼저 묻는 화면
    } catch (e) { if (scheme === 'light') throw e }
  }
  // 관리 콘솔은 쪽을 연 뒤에 내용을 따로 불러온다. 제목이 나오고 도는 표시가 사라질 때까지 기다린다
  if (args.includes('--admin')) await until('!!document.querySelector("main h1, main h2, main table") && !document.querySelector("main [role=progressbar]")', '관리 콘솔의 내용', 25000)
  const sel = one('--wait')
  if (sel) await until(`!!document.querySelector(${JSON.stringify(sel)})`, sel)
  await sleep(1500)
  // 임시 관리자로 들어왔다는 띠는 본문과 상관없어 가린다
  if (!args.includes('--banner')) await js('document.querySelectorAll("[class*=c-banner]").forEach((e) => e.remove())')
  for (const code of many('--do')) { await js(code); await sleep(900) }
  for (const m of many('--mark')) {
    const n = await js(`(() => { const l = [...document.querySelectorAll(${JSON.stringify(m)})]; l.forEach(e => { e.style.outline = '3px solid #e8590c'; e.style.outlineOffset = '3px'; e.style.borderRadius = '4px' }); return l.length })()`)
    if (!n) console.error(`가리킬 요소가 없다: ${m}`)
  }
  let clip
  if (one('--clip')) {
    const pad = Number(one('--pad', 12))
    const b = await js(`(() => { const e = document.querySelector(${JSON.stringify(one('--clip'))}); if (!e) return null; e.scrollIntoView({ block: 'nearest' }); const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height] })()`)
    if (!b) throw new Error(`자를 요소가 없다: ${one('--clip')}`)
    const x = Math.max(0, b[0] - pad), y = Math.max(0, b[1] - pad)
    clip = { x, y, width: Math.min(width - x, b[2] + 2 * pad), height: Math.min(height - y, b[3] + 2 * pad), scale: 1 }
  }
  const shot = await send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip } : {}) })
  const file = path.join(outDir, `${name}-${scheme}.png`)
  fs.writeFileSync(file, Buffer.from(shot.data, 'base64'))
  // 화면 그림은 색이 적어서 색 수를 줄이면 용량이 크게 준다
  execFileSync('python3', ['-c', 'import sys; from PIL import Image; p = sys.argv[1]; Image.open(p).convert("RGB").quantize(200, dither=Image.Dither.NONE).save(p, optimize=True)', file])
  console.log(`${path.relative(process.cwd(), file)}  ${Math.round(fs.statSync(file).size / 1024)}KB  ${await js('location.href')}`)
}
process.exit(0)
