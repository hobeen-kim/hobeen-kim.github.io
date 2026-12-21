#!/usr/bin/env node
// 빌드한 스터디 페이지를 헤드리스 Chrome으로 열어, 글자만 봐서는 모르는 문제를 찾는다.
//
// 사용법 (먼저 npm run docs:build):
//   node .claude/skills/study-add/scripts/check_render.mjs <slug> [옵션]
//
// 옵션:
//   --pages a,b       일부 쪽만 본다(파일명에서 .md를 뺀 이름. 소개 페이지는 index)
//   --width 390       화면 폭(기본 390, 휴대폰)
//   --shots DIR       가장 나쁜 표 몇 개를 PNG로 저장한다. Read 도구로 열어 눈으로 확인한다
//   --css "규칙"      쪽마다 CSS를 끼워 넣고 잰다. 스타일을 고치기 전에 효과를 재 볼 때 쓴다
//   --json FILE       쪽별 측정값을 JSON으로 저장한다
//   --strict          표 문제도 실패(종료 코드 1)로 친다
//
// 보는 것:
//   - 표: 휴대폰 폭에서 화면 밖으로 넘치는지, 한 칸이 몇 줄로 접히는지, 가장 좁은 열의 폭
//   - 그림: 다크 모드에서 -dark.png만, 라이트 모드에서 -light.png만 보이는지. 옛 장의 mermaid가 그려졌는지
//   - 쪽 전체가 옆으로 밀리는지, 마크다운 표기(** 나 :::)가 그대로 남았는지, 콘솔 에러
//
// 종료 코드: 그림 전환, 안 그려진 mermaid, 옆으로 밀리는 쪽, 남은 표기, 콘솔 에러가 있으면 1. 표는 알림만 한다.
// 환경 변수 CHROME_BIN으로 Chrome 실행 파일을 바꿀 수 있다. 큰 스터디는 60초를 넘길 수 있으니
// --pages로 나눠 돌리거나 백그라운드로 실행한다.
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import http from 'node:http'
import os from 'node:os'
import path from 'node:path'

const args = process.argv.slice(2)
const flag = (name, fallback = null) => {
  const i = args.indexOf(name)
  return i < 0 ? fallback : (args[i + 1] ?? true)
}
const has = (name) => args.includes(name)
const slug = args[0] && !args[0].startsWith('--') ? args[0] : null
if (!slug) {
  console.error('사용법: check_render.mjs <slug> [--pages a,b] [--width 390] [--shots DIR] [--css "규칙"] [--json FILE] [--strict]')
  process.exit(2)
}
const WIDTH = Number(flag('--width', 390))
const CSS = flag('--css', '')
const SHOTS = flag('--shots')
const TABS = 4
const FOLD_LIMIT = 5 // 한 칸이 이 줄 수를 넘게 접히면 문제 표로 친다

const findRoot = () => {
  let cur = process.cwd()
  while (cur !== path.dirname(cur)) {
    if (fs.existsSync(path.join(cur, 'docs', '.vuepress'))) return cur
    cur = path.dirname(cur)
  }
  return null
}
const root = findRoot()
const dist = root && path.join(root, 'docs', '.vuepress', 'dist')
const studyDir = dist && path.join(dist, 'study', slug)
if (!studyDir || !fs.existsSync(path.join(studyDir, 'index.html'))) {
  console.error(`빌드 결과가 없다: docs/.vuepress/dist/study/${slug}/. 먼저 npm run docs:build 를 실행한다.`)
  process.exit(2)
}

const only = flag('--pages') ? new Set(String(flag('--pages')).split(',')) : null
const pages = fs.readdirSync(studyDir)
  .filter((f) => f.endsWith('.html'))
  .filter((f) => !only || only.has(f.slice(0, -5)))
  // 옛 주소 리다이렉트용 빈 쪽은 뺀다
  .filter((f) => !fs.readFileSync(path.join(studyDir, f), 'utf8').slice(0, 600).includes('http-equiv="refresh"'))
  .sort()
  .map((f) => (f === 'index.html' ? `/study/${slug}/` : `/study/${slug}/${f.slice(0, -5)}`))
if (pages.length === 0) {
  console.error('볼 쪽이 없다.')
  process.exit(2)
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2' }
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0].split('#')[0])
  const base = path.join(dist, url)
  const file = [base, `${base}.html`, path.join(base, 'index.html')]
    .find((f) => f.startsWith(dist) && fs.existsSync(f) && fs.statSync(f).isFile())
  if (!file) { res.writeHead(404); res.end('not found'); return }
  res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream' })
  fs.createReadStream(file).pipe(res)
})
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
const BASE = `http://127.0.0.1:${server.address().port}`

const chromeBin = process.env.CHROME_BIN
  ?? ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => fs.existsSync(p))
if (!chromeBin) {
  console.error('Chrome을 찾지 못했다. CHROME_BIN 환경 변수로 실행 파일 경로를 준다.')
  process.exit(2)
}
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'study-render-'))
const chrome = spawn(chromeBin, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
const cleanup = () => {
  try { chrome.kill() } catch {}
  try { server.close() } catch {}
  try { fs.rmSync(profile, { recursive: true, force: true }) } catch {}
}
process.on('exit', cleanup)
process.on('SIGINT', () => process.exit(130))

const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const debugPort = await new Promise((resolve, reject) => {
  let buf = ''
  const timer = setTimeout(() => reject(new Error('Chrome이 10초 안에 뜨지 않았다')), 10000)
  chrome.stderr.on('data', (d) => {
    buf += d
    const m = /DevTools listening on ws:\/\/[^:]+:(\d+)\//.exec(buf)
    if (m) { clearTimeout(timer); resolve(Number(m[1])) }
  })
  chrome.on('exit', () => reject(new Error('Chrome이 바로 종료됐다')))
})

const openTab = async () => {
  const target = await (await fetch(`http://127.0.0.1:${debugPort}/json/new?about:blank`, { method: 'PUT' })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject })
  let id = 0
  const pending = new Map()
  const listeners = new Set()
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data)
    if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id) } else listeners.forEach((l) => l(d))
  }
  const send = (method, params = {}) => new Promise((resolve) => {
    const i = ++id
    pending.set(i, (d) => resolve(d.result))
    ws.send(JSON.stringify({ id: i, method, params }))
  })
  const errors = []
  const inflight = new Set()
  let lastActivity = Date.now()
  listeners.add((d) => {
    if (d.method === 'Runtime.exceptionThrown') {
      const ex = d.params.exceptionDetails ?? {}
      // Error가 아닌 객체로 거절된 Promise는 설명이 "#<Object>"뿐이라 속성에서 메시지를 찾는다
      const props = ex.exception?.preview?.properties ?? []
      const detail = props.find((q) => ['message', 'str'].includes(q.name))?.value
      errors.push([ex.text, detail ?? ex.exception?.description?.split('\n')[0]].filter(Boolean).join(' '))
    }
    if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errors.push(`${d.params.entry.text} ${d.params.entry.url ?? ''}`.trim())
    if (d.method === 'Network.requestWillBeSent') { inflight.add(d.params.requestId); lastActivity = Date.now() }
    if (d.method === 'Network.loadingFinished' || d.method === 'Network.loadingFailed') { inflight.delete(d.params.requestId); lastActivity = Date.now() }
  })
  await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable')
  await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: 844, deviceScaleFactor: SHOTS ? 2 : 1, mobile: WIDTH < 500 })
  const scheme = (value) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value }] })
  const goto = async (url, settle = true) => {
    const loaded = new Promise((resolve) => {
      const l = (d) => { if (d.method === 'Page.loadEventFired') { listeners.delete(l); resolve() } }
      listeners.add(l)
    })
    inflight.clear()
    await send('Page.navigate', { url })
    await Promise.race([loaded, sleep(8000)])
    // 뒤늦게 받는 스크립트까지 끝나야 콘솔 에러가 매번 같게 잡힌다. 요청이 0.3초 동안 없을 때까지, 길어도 2초 기다린다
    const deadline = Date.now() + 2000
    while (settle && Date.now() < deadline && (inflight.size > 0 || Date.now() - lastActivity < 300)) await sleep(50)
    await sleep(150)
  }
  const evaluate = async (expression) => (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }))?.result?.value
  return { send, goto, evaluate, scheme, errors, close: () => { ws.close(); return fetch(`http://127.0.0.1:${debugPort}/json/close/${target.id}`).catch(() => {}) } }
}

// mermaid는 그림을 하나씩 차례로 그린다. 모든 블록을 처리할 때까지(길어도 8초) 기다린 뒤에 잰다
const WAIT_MERMAID = `new Promise((resolve) => {
  const started = Date.now()
  const tick = () => {
    const blocks = [...document.querySelectorAll('pre.mermaid')]
    if (!blocks.length || blocks.every((el) => el.hasAttribute('data-processed')) || Date.now() - started > 8000) resolve(true)
    else setTimeout(tick, 150)
  }
  tick()
})`

const MEASURE = `(() => {
  const root = document.querySelector('[vp-content]') || document.body
  const lineHeight = parseFloat(getComputedStyle(root.querySelector('p') || root).lineHeight) || 27
  const tables = [...root.querySelectorAll('table')].map((t, index) => {
    const rows = [...t.querySelectorAll('tr')]
    const first = rows[0] ? [...rows[0].children] : []
    let tallest = 0
    t.querySelectorAll('td').forEach((td) => {
      if (!td.textContent.trim() || td.querySelector('br')) return
      const cs = getComputedStyle(td)
      tallest = Math.max(tallest, td.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom))
    })
    return {
      index: index + 1, cols: first.length, rows: Math.max(rows.length - 1, 0),
      header: first.map((c) => c.textContent.trim()).join(' | ').slice(0, 50),
      overflow: t.scrollWidth > t.clientWidth + 1,
      lines: Math.round(tallest / lineHeight),
      minCol: first.length ? Math.round(Math.min(...first.map((c) => c.getBoundingClientRect().width))) : 0,
    }
  })
  const leftover = []
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (n.parentElement.closest('pre, code, script, style')) continue
    const text = n.textContent
    if (/\\*\\*[^\\s*]|[^\\s*]\\*\\*/.test(text) || /^\\s*:::/.test(text)) leftover.push(text.trim().slice(0, 60))
  }
  const wide = document.documentElement.scrollWidth > window.innerWidth + 1
  let pushedBy = ''
  if (wide) {
    const el = [...root.querySelectorAll('*')].find((e) => e.getBoundingClientRect().right > window.innerWidth + 1 && !e.closest('table, pre, .vp-code-tabs'))
    pushedBy = el ? (el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : '')) : ''
  }
  // 옛 장의 mermaid 그림: 문법이 틀리면 빈칸이나 에러 그림이 된다. mermaid를 받지 못했으면(오프라인) 판단하지 않는다
  const blocks = [...document.querySelectorAll('pre.mermaid')]
  const mermaid = !blocks.length ? [] : (!window.mermaid || blocks.some((el) => !el.hasAttribute('data-processed'))) ? null
    : blocks.map((el, i) => { const svg = el.querySelector('svg'); return !svg || svg.getAttribute('aria-roledescription') === 'error' ? i + 1 : 0 }).filter(Boolean)
  return { tables, leftover: leftover.slice(0, 5), wide, pushedBy, mermaid }
})()`

const IMAGES = `(() => {
  const shown = (i) => getComputedStyle(i).display !== 'none'
  const imgs = [...document.querySelectorAll('img[src$="-light.png"], img[src$="-dark.png"]')]
  return { theme: document.documentElement.dataset.theme || '', light: imgs.filter((i) => i.src.endsWith('-light.png')).map((i) => [i.getAttribute('src'), shown(i)]), dark: imgs.filter((i) => i.src.endsWith('-dark.png')).map((i) => [i.getAttribute('src'), shown(i)]) }
})()`

const results = []
const queue = [...pages]
const worker = async () => {
  const tab = await openTab()
  for (let page = queue.shift(); page; page = queue.shift()) {
    tab.errors.length = 0
    await tab.scheme('dark')
    await tab.goto(`${BASE}${page}`)
    if (CSS) await tab.evaluate(`(() => { const s = document.createElement('style'); s.textContent = ${JSON.stringify(CSS)}; document.head.appendChild(s) })()`)
    await tab.evaluate(WAIT_MERMAID)
    const measured = (await tab.evaluate(MEASURE)) ?? { tables: [], leftover: [], wide: false, pushedBy: '', mermaid: [] }
    const dark = (await tab.evaluate(IMAGES)) ?? { light: [], dark: [] }
    // 테마는 쪽을 열 때 색 모드를 정하므로, 라이트 모드는 다시 열어서 본다
    let light = { light: [], dark: [] }
    if (dark.light.length + dark.dark.length > 0) {
      await tab.scheme('light')
      await tab.goto(`${BASE}${page}`, false)
      light = (await tab.evaluate(IMAGES)) ?? light
    }
    const images = [
      ...dark.light.filter(([, on]) => on).map(([src]) => `다크 모드인데 보인다: ${src}`),
      ...dark.dark.filter(([, on]) => !on).map(([src]) => `다크 모드인데 안 보인다: ${src}`),
      ...light.dark.filter(([, on]) => on).map(([src]) => `라이트 모드인데 보인다: ${src}`),
      ...light.light.filter(([, on]) => !on).map(([src]) => `라이트 모드인데 안 보인다: ${src}`),
    ]
    results.push({ page, ...measured, images, errors: [...new Set(tab.errors)] })
  }
  return tab
}
const tabs = await Promise.all(Array.from({ length: Math.min(TABS, pages.length) }, worker))

results.sort((a, b) => a.page.localeCompare(b.page))
const allTables = results.flatMap((r) => r.tables.map((t) => ({ page: r.page, ...t })))
const overflow = allTables.filter((t) => t.overflow)
const folded = allTables.filter((t) => t.lines > FOLD_LIMIT).sort((a, b) => b.lines - a.lines)
const pct = (n) => (allTables.length ? `${Math.round((n / allTables.length) * 100)}%` : '0%')

console.log(`${slug}: ${pages.length}쪽, 표 ${allTables.length}개 (폭 ${WIDTH}px${CSS ? ', CSS 끼워 넣음' : ''})`)
console.log(`표: 화면 밖으로 넘침 ${overflow.length}개(${pct(overflow.length)}), 한 칸이 ${FOLD_LIMIT}줄 넘게 접힘 ${folded.length}개(${pct(folded.length)}), 가장 높은 칸 ${Math.max(0, ...allTables.map((t) => t.lines))}줄`)
for (const t of folded.slice(0, 15)) console.log(`  ${t.page} 표 ${t.index}번(${t.cols}열, ${t.rows}행): 칸 ${t.lines}줄, 가장 좁은 열 ${t.minCol}px, 머리칸 "${t.header}"`)
if (folded.length > 15) console.log(`  그 밖에 ${folded.length - 15}개`)

const section = (title, items) => {
  if (items.length === 0) { console.log(`${title}: 문제 없음`); return }
  console.log(`${title}: ${items.length}건`)
  for (const line of items.slice(0, 12)) console.log(`  ${line}`)
  if (items.length > 12) console.log(`  그 밖에 ${items.length - 12}건`)
}
const imageIssues = results.flatMap((r) => r.images.map((m) => `${r.page} ${m}`))
const wideIssues = results.filter((r) => r.wide).map((r) => `${r.page} ${r.pushedBy}`)
const leftoverIssues = results.flatMap((r) => r.leftover.map((m) => `${r.page} "${m}"`))
const errorIssues = results.flatMap((r) => r.errors.map((m) => `${r.page} ${m.slice(0, 140)}`))
const mermaidIssues = results.flatMap((r) => (r.mermaid ?? []).map((n) => `${r.page} ${n}번째 mermaid 블록`))
const mermaidUnknown = results.filter((r) => r.mermaid === null).length
section('그림 라이트/다크 전환', imageIssues)
section('그려지지 않은 mermaid 그림', mermaidIssues)
if (mermaidUnknown) console.log(`  ${mermaidUnknown}쪽은 mermaid가 제때 끝나지 않아 확인하지 못했다(네트워크가 느리면 --pages로 나눠 다시 돌린다)`)
section('옆으로 밀리는 쪽', wideIssues)
section('그대로 남은 마크다운 표기', leftoverIssues)
section('콘솔 에러', errorIssues)

if (SHOTS && folded.length) {
  fs.mkdirSync(SHOTS, { recursive: true })
  const tab = tabs[0]
  await tab.scheme('light')
  for (const t of folded.slice(0, 4)) {
    await tab.goto(`${BASE}${t.page}`)
    if (CSS) await tab.evaluate(`(() => { const s = document.createElement('style'); s.textContent = ${JSON.stringify(CSS)}; document.head.appendChild(s) })()`)
    await tab.evaluate(`(() => { const t = document.querySelectorAll('[vp-content] table')[${t.index - 1}]; t.scrollIntoView({ block: 'start', behavior: 'instant' }); window.scrollBy(0, -70) })()`)
    await sleep(300)
    const shot = await tab.send('Page.captureScreenshot', { format: 'png' })
    const file = path.join(SHOTS, `${t.page.split('/').filter(Boolean).pop()}-table${t.index}.png`)
    fs.writeFileSync(file, Buffer.from(shot.data, 'base64'))
    console.log(`그림 저장: ${file}`)
  }
}
if (flag('--json')) fs.writeFileSync(flag('--json'), JSON.stringify({ slug, width: WIDTH, css: CSS, results }, null, 1))

await Promise.all(tabs.map((t) => t.close()))
const failed = imageIssues.length + mermaidIssues.length + wideIssues.length + leftoverIssues.length + errorIssues.length + (has('--strict') ? folded.length : 0)
process.exit(failed ? 1 : 0)
