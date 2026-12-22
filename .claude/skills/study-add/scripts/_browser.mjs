// check_render.mjs와 check_quiz.mjs가 함께 쓰는 것: 빌드 결과를 내주는 서버와 헤드리스 Chrome
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import http from 'node:http'
import os from 'node:os'
import path from 'node:path'

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2' }

export const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

/** docs/.vuepress가 있는 폴더를 위로 올라가며 찾는다 */
export const findRoot = () => {
  let cur = process.cwd()
  while (cur !== path.dirname(cur)) {
    if (fs.existsSync(path.join(cur, 'docs', '.vuepress'))) return cur
    cur = path.dirname(cur)
  }
  return null
}

/** 스터디의 쪽 주소를 모은다. 옛 주소를 넘겨주는 빈 쪽은 뺀다 */
export const studyPages = (dist, slug, only = null) => {
  const dir = path.join(dist, 'study', slug)
  return fs.readdirSync(dir)
    .filter((f) => f.endsWith('.html'))
    .filter((f) => !only || only.has(f.slice(0, -5)))
    .filter((f) => !fs.readFileSync(path.join(dir, f), 'utf8').slice(0, 600).includes('http-equiv="refresh"'))
    .sort()
    .map((f) => (f === 'index.html' ? `/study/${slug}/` : `/study/${slug}/${f.slice(0, -5)}`))
}

export const serve = async (dist) => {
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
  process.on('exit', () => server.close())
  return `http://127.0.0.1:${server.address().port}`
}

/** Chrome을 띄우고 탭을 여는 함수를 돌려준다. 프로세스가 끝날 때 Chrome과 임시 프로필을 치운다 */
export const launchChrome = async ({ width = 390, height = 844, scale = 1 } = {}) => {
  const bin = process.env.CHROME_BIN
    ?? ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => fs.existsSync(p))
  if (!bin) {
    console.error('Chrome을 찾지 못했다. CHROME_BIN 환경 변수로 실행 파일 경로를 준다.')
    process.exit(2)
  }
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'study-render-'))
  const chrome = spawn(bin, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
  process.on('exit', () => {
    try { chrome.kill() } catch {}
    try { fs.rmSync(profile, { recursive: true, force: true }) } catch {}
  })
  process.on('SIGINT', () => process.exit(130))

  const port = await new Promise((resolve, reject) => {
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
    const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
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
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: width < 500 })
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
    const close = () => { ws.close(); return fetch(`http://127.0.0.1:${port}/json/close/${target.id}`).catch(() => {}) }
    return { send, goto, evaluate, scheme, errors, close }
  }
  return { openTab }
}
