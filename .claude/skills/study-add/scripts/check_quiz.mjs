#!/usr/bin/env node
// 빌드한 쪽의 시험 문제(::: quiz)를 하나씩 눌러 보며 채점과 해설이 제대로 나오는지 확인한다.
//
// 사용법 (먼저 npm run docs:build):
//   node .claude/skills/study-add/scripts/check_quiz.mjs <slug> [옵션]
//
// 옵션:
//   --pages a,b    일부 쪽만 본다(파일명에서 .md를 뺀 이름)
//   --width 390    화면 폭(기본 390, 휴대폰)
//   --shots DIR    쪽마다 첫 문제를 틀렸을 때와 맞혔을 때의 모습을 PNG로 저장한다(밝은 화면, 어두운 화면)
//   --dist DIR     다른 빌드 결과의 맨 위 쪽들을 본다. 부품을 고칠 때 작은 시험 사이트로 돌려 본다
//
// 문제마다 하는 일:
//   객관식: 아무것이나 골라 정답 번호를 알아낸 다음, 다시 풀어 그 번호를 고르면 "정답"이 되는지 본다
//   단답형: 엉뚱한 답이 오답이 되는지, 화면에 나온 정답을 그대로 적으면 "정답"이 되는지 본다
//   서술형: 모범 답안이 열리는지, 스스로 매기는 단추가 눌리는지 본다
//   모의고사(QuizExam): 아무 답이나 적어 떨어지는지, 정답을 모두 적고 서술형에 만점을 주면 100점이 되는지 본다
// 답의 내용이 맞는지는 보지 않는다. 그것은 문제를 직접 풀어 보는 검증 담당의 일이다.
//
// 종료 코드: 하나라도 어긋나면 1
import fs from 'node:fs'
import path from 'node:path'
import { findRoot, launchChrome, serve, sleep, studyPages } from './_browser.mjs'

const args = process.argv.slice(2)
const flag = (name, fallback = null) => {
  const i = args.indexOf(name)
  return i < 0 ? fallback : (args[i + 1] ?? true)
}
const slug = args[0] && !args[0].startsWith('--') ? args[0] : null
const custom = flag('--dist')
if (!slug && !custom) {
  console.error('사용법: check_quiz.mjs <slug> [--pages a,b] [--width 390] [--shots DIR] [--dist DIR]')
  process.exit(2)
}
const SHOTS = flag('--shots')
const dist = custom ? path.resolve(custom) : path.join(findRoot() ?? '.', 'docs', '.vuepress', 'dist')
const only = flag('--pages') ? new Set(String(flag('--pages')).split(',')) : null
const pages = (custom
  ? fs.readdirSync(dist).filter((f) => f.endsWith('.html') && f !== '404.html').map((f) => (f === 'index.html' ? '/' : `/${f.slice(0, -5)}`))
  : studyPages(dist, slug, only)
).filter((page) => {
  const file = [`${dist}${page}.html`, `${dist}${page}index.html`].find((f) => fs.existsSync(f))
  return file && fs.readFileSync(file, 'utf8').includes('class="qz"')
})
if (pages.length === 0) {
  console.log('문제가 든 쪽이 없다.')
  process.exit(0)
}

const BASE = await serve(dist)
const { openTab } = await launchChrome({ width: Number(flag('--width', 390)), height: 900, scale: SHOTS ? 2 : 1 })
const tab = await openTab()

// 화면 안에서 문제 하나를 끝까지 풀어 본다. 어긋난 것을 문자열로 돌려준다
const SOLVE = `async (index) => {
  const box = document.querySelectorAll('.qz')[index]
  const pause = () => new Promise((r) => setTimeout(r, 20))
  const button = (text) => [...box.querySelectorAll('button')].find((b) => b.textContent.trim() === text)
  const verdict = () => box.querySelector('.qz-verdict')?.textContent.trim() ?? ''
  const explain = box.querySelector('.qz-explain')
  const fill = (input, value) => { input.value = value; input.dispatchEvent(new Event('input', { bubbles: true })) }
  const type = box.querySelector('.qz-choices') ? '객관식' : box.querySelector('.qz-blanks') ? '단답형' : '서술형'
  const bad = []
  const visible = (el) => el && getComputedStyle(el).display !== 'none'
  if (visible(explain)) bad.push('풀기 전에 해설이 보인다')
  if (/^답\\s*:/m.test(box.innerText)) bad.push('"답:" 줄이 그대로 보인다')
  if (box.querySelector('.qz-question').textContent.trim() === '') bad.push('물음이 비었다')

  if (type === '객관식') {
    const choices = [...box.querySelectorAll('.qz-choice')]
    if (choices.length !== 4) bad.push('보기가 ' + choices.length + '개다')
    if (choices.some((c) => c.querySelector('.qz-choice-text').textContent.trim() === '' && !c.querySelector('img'))) bad.push('빈 보기가 있다')
    choices[0].querySelector('input').click(); await pause()
    button('답 확인').click(); await pause()
    const first = verdict()
    const right = first === '정답' ? 1 : Number(/정답은 (\\d)번/.exec(first)?.[1])
    if (!right) bad.push('정답 번호가 나오지 않는다: ' + first)
    // 색이 바뀌는 동안(0.15초)을 기다렸다가, 잘못 고른 보기와 정답의 색이 다른지 본다
    if (right > 1) {
      await new Promise((r) => setTimeout(r, 200))
      const color = (n) => getComputedStyle(choices[n]).backgroundColor
      if (color(0) === color(right - 1)) bad.push('잘못 고른 보기가 정답과 같은 색이다')
    }
    if (!visible(explain) || explain.textContent.trim().length < 10) bad.push('해설이 열리지 않거나 비었다')
    button('다시 풀기').click(); await pause()
    if (visible(explain)) bad.push('다시 풀기를 눌러도 해설이 남는다')
    if (right) {
      choices[right - 1].querySelector('input').click(); await pause()
      button('답 확인').click(); await pause()
      if (verdict() !== '정답') bad.push(right + '번을 골랐는데 ' + verdict())
    }
  } else if (type === '단답형') {
    const inputs = [...box.querySelectorAll('.qz-blank input')]
    inputs.forEach((i) => fill(i, '틀린답')); await pause()
    button('답 확인').click(); await pause()
    if (!verdict().startsWith('오답')) bad.push('엉뚱한 답이 오답이 아니다: ' + verdict())
    const answers = [...box.querySelectorAll('.qz-blank-answer')].map((a) => a.textContent.trim())
    if (answers.length !== inputs.length || answers.some((a) => !a)) bad.push('정답이 나오지 않는다')
    if (!visible(explain) || explain.textContent.trim().length < 10) bad.push('해설이 열리지 않거나 비었다')
    button('다시 풀기').click(); await pause()
    ;[...box.querySelectorAll('.qz-blank input')].forEach((i, n) => fill(i, (answers[n] ?? '').split(', ')[0])); await pause()
    button('답 확인').click(); await pause()
    if (verdict() !== '정답') bad.push('정답을 그대로 적었는데 ' + verdict() + ' (' + answers.join(' / ') + ')')
  } else {
    button('모범 답안 보기').click(); await pause()
    if (!visible(explain) || explain.textContent.trim().length < 20) bad.push('모범 답안이 열리지 않거나 너무 짧다')
    button('핵심을 모두 썼다').click(); await pause()
    if (button('핵심을 모두 썼다').getAttribute('aria-pressed') !== 'true') bad.push('스스로 매기는 단추가 눌리지 않는다')
  }
  return { type, bad }
}`

// 모의고사를 두 번 푼다. 처음에는 아무 답이나 적어 채점하고, 다음에는 화면에 나온 정답을 그대로 적어 만점이 되는지 본다
const EXAM = `(async () => {
  const pause = () => new Promise((r) => setTimeout(r, 80))
  const bad = []
  const boxes = [...document.querySelectorAll('.qz')]
  const fill = (input, value) => { input.value = value; input.dispatchEvent(new Event('input', { bubbles: true })) }
  const bar = () => document.querySelector('.qz-exam-bar button')
  const verdict = () => document.querySelector('.qz-report-verdict')?.textContent.replace(/\\s+/g, ' ').trim() ?? ''
  const score = () => Number(/([\\d.]+)점/.exec(verdict())?.[1])
  const answer = (box, choice, blanks) => {
    box.querySelectorAll('.qz-choice input')[choice]?.click()
    box.querySelectorAll('.qz-blank input').forEach((input, n) => fill(input, blanks?.[n] ?? '틀린답'))
    const essay = box.querySelector('textarea')
    if (essay) fill(essay, '답안')
  }
  for (const box of boxes) answer(box, 0)
  await pause()
  if (!bar() || bar().disabled) return { count: boxes.length, bad: ['채점하기 단추를 누를 수 없다'] }
  bar().click(); await pause()
  if (!verdict()) return { count: boxes.length, bad: ['채점 결과가 나오지 않는다'] }
  const report = document.querySelector('.qz-report').innerText.replace(/\\s+/g, ' ').slice(0, 200)
  if (!verdict().startsWith('합격선에 못 미쳤다')) bad.push('아무 답이나 적었는데 ' + verdict())
  const hidden = boxes.filter((b) => getComputedStyle(b.querySelector('.qz-explain')).display === 'none').length
  if (hidden) bad.push(hidden + '문제의 해설이 열리지 않았다')
  const keys = boxes.map((box) => ({
    choice: [...box.querySelectorAll('.qz-choice')].findIndex((c) => c.querySelector('.qz-choice-mark')?.textContent.trim() === '정답'),
    blanks: [...box.querySelectorAll('.qz-blank-answer')].map((a) => a.textContent.split(', ')[0].trim()),
  }))
  ;[...document.querySelectorAll('.qz-report button')].find((b) => b.textContent.trim() === '처음부터 다시 풀기').click(); await pause()
  if (verdict()) bad.push('처음부터 다시 풀기를 눌러도 채점 결과가 남는다')
  boxes.forEach((box, n) => answer(box, keys[n].choice, keys[n].blanks)); await pause()
  bar().click(); await pause()
  document.querySelectorAll('.qz-self input[type=number]').forEach((input) => fill(input, input.max)); await pause()
  if (score() !== 100 || !verdict().startsWith('합격선을 넘었다')) bad.push('정답을 모두 적었는데 ' + verdict())
  return { count: boxes.length, bad, report: report + ' … 정답을 모두 적으면 ' + verdict() }
})()`

const shoot = async (name, selector) => {
  fs.mkdirSync(SHOTS, { recursive: true })
  for (const scheme of ['light', 'dark']) {
    await tab.evaluate(`document.documentElement.dataset.theme = '${scheme}'`)
    await tab.evaluate(`document.querySelector(${JSON.stringify(selector)})?.scrollIntoView({ block: 'start', behavior: 'instant' }); window.scrollBy(0, -80)`)
    await sleep(250)
    const shot = await tab.send('Page.captureScreenshot', { format: 'png' })
    const file = path.join(SHOTS, `${name}-${scheme}.png`)
    fs.writeFileSync(file, Buffer.from(shot.data, 'base64'))
    console.log(`그림 저장: ${file}`)
  }
}

const counts = {}
const problems = []
for (const page of pages) {
  tab.errors.length = 0
  await tab.goto(`${BASE}${page}`)
  const name = page.split('/').filter(Boolean).pop() ?? 'index'
  if (await tab.evaluate(`Boolean(document.querySelector('.qz-exam'))`)) {
    const { count, bad, report } = await tab.evaluate(EXAM)
    counts['모의고사'] = (counts['모의고사'] ?? 0) + count
    problems.push(...bad.map((m) => `${page} ${m}`))
    console.log(`${page}: 모의고사 ${count}문제. ${report ?? ''}`)
    if (SHOTS) await shoot(`${name}-report`, '.qz-report')
  } else {
    const total = await tab.evaluate(`document.querySelectorAll('.qz').length`)
    for (let i = 0; i < total; i++) {
      const result = await tab.evaluate(`(${SOLVE})(${i})`)
      if (!result) { problems.push(`${page} ${i + 1}번: 풀다가 멈췄다`); continue }
      counts[result.type] = (counts[result.type] ?? 0) + 1
      problems.push(...result.bad.map((m) => `${page} ${i + 1}번: ${m}`))
    }
    const score = await tab.evaluate(`document.querySelector('.qz-score-text')?.textContent.trim() ?? ''`)
    if (!score.includes(`${total}문제 가운데 ${total}문제를 풀어 ${total}문제를 맞혔다`)) problems.push(`${page} 점수 막대가 어긋난다: ${score}`)
    if (SHOTS) await shoot(name, '.qz')
  }
  problems.push(...tab.errors.map((m) => `${page} 콘솔 에러: ${m.slice(0, 160)}`))
}

console.log(`${pages.length}쪽, ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(', ')}`)
if (problems.length) {
  console.log(`어긋난 것 ${problems.length}건`)
  for (const line of problems.slice(0, 40)) console.log(`  ${line}`)
} else {
  console.log('어긋난 것 없음')
}
await tab.close()
process.exit(problems.length ? 1 : 0)
