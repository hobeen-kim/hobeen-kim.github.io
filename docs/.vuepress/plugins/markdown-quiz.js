// ::: quiz 블록을 풀고 채점하는 부품(QuizItem)으로 바꾼다.
//
//   ::: quiz 기출 2020년 1회 필기
//   물음
//
//   1. 보기
//   2. 보기
//
//   답: 2
//
//   해설
//   :::
//
// 첫 낱말(기출, 예상)은 문제의 갈래, 나머지는 출처나 종류다. "답:" 한 줄이 물음과 해설을 가른다.
//   답: 2                          객관식. 바로 앞의 번호 목록이 보기가 된다
//   답: 아이노드 | inode            단답형. 맞는 답을 여럿 적을 때는 " | "로 나눈다
//   답: ㄱ = TGS | 티켓 서버 / ㄴ = 세션 키   빈칸이 여럿인 단답형. " / "로 나눈다
//   답: 서술                       서술형. 뒤의 글이 모범 답안이고 스스로 매긴다
// 적는 법은 .claude/skills/study-add/references/chapter-format.md의 "시험 문제"에 있다.

const OPEN = /^(:{3,})[ \t]*quiz(?:[ \t]+(.*))?$/
const CLOSE = /^(:{3,})[ \t]*$/
const FENCE = /^(`{3,}|~{3,})/
const ANSWER = /^답[ \t]*[:：][ \t]*(.+)$/

export const parseQuizInfo = (info) => {
  const [kind = '', ...rest] = info.trim().split(/\s+/)
  return { kind, label: rest.join(' ') }
}

const hash = (text) => {
  let h = 0x811c9dc5
  for (const ch of text) h = Math.imul(h ^ ch.codePointAt(0), 0x01000193) >>> 0
  return h.toString(36)
}

const quizBlock = (state, startLine, endLine, silent) => {
  const lineAt = (n) => state.src.slice(state.bMarks[n] + state.tShift[n], state.eMarks[n])
  const open = OPEN.exec(lineAt(startLine))
  if (!open) return false
  if (silent) return true

  let next = startLine
  let closed = false
  let fence = ''
  while (++next < endLine) {
    const line = lineAt(next)
    const mark = FENCE.exec(line)?.[1]
    if (fence) {
      if (mark && mark[0] === fence[0] && mark.length >= fence.length && line.trim() === mark) fence = ''
      continue
    }
    if (mark) {
      fence = mark
      continue
    }
    const close = CLOSE.exec(line)
    if (close && close[1].length >= open[1].length) {
      closed = true
      break
    }
  }

  const { parentType, lineMax } = state
  state.parentType = 'container'
  state.lineMax = next
  const opening = state.push('container_quiz_open', 'div', 1)
  opening.block = true
  opening.info = open[2] ?? ''
  opening.map = [startLine, next]
  opening.meta = { source: state.getLines(startLine + 1, next, state.blkIndent, false) }
  state.md.block.tokenize(state, startLine + 1, next)
  state.push('container_quiz_close', 'div', -1).block = true
  state.parentType = parentType
  state.lineMax = lineMax
  state.line = next + (closed ? 1 : 0)
  return true
}

/** 이 토큰이 물음과 해설을 가르는 "답:" 문단이면 답을 돌려준다 */
export const answerOf = (inline) =>
  inline?.type === 'inline' ? (ANSWER.exec(inline.content)?.[1].trim() ?? null) : null

const splitChoices = (tokens, level) => {
  const last = tokens.length - 1
  if (tokens[last]?.type !== 'ordered_list_close' || tokens[last].level !== level) return null
  let start = last
  while (!(tokens[start].type === 'ordered_list_open' && tokens[start].level === level)) start--
  const choices = []
  for (const token of tokens.slice(start + 1, last)) {
    if (token.type === 'list_item_open' && token.level === level + 1) choices.push([])
    else if (!(token.type === 'list_item_close' && token.level === level + 1)) choices.at(-1).push(token)
  }
  return { question: tokens.slice(0, start), choices }
}

export const quizPlugin = (md) => {
  const { escapeHtml } = md.utils

  md.block.ruler.before('fence', 'quiz', quizBlock, { alt: ['paragraph', 'reference', 'blockquote', 'list'] })

  md.core.ruler.push('quiz', (state) => {
    const file = state.env?.filePathRelative ?? '문서'
    const html = (content) => {
      const token = new state.Token('html_block', '', 0)
      token.content = `${content}\n`
      token.block = true
      return token
    }
    const slot = (name, tokens) => [html(`<template #${name}>`), ...tokens, html('</template>')]

    const out = []
    const ids = []
    let scoreAt = -1
    let inExam = false

    for (let i = 0; i < state.tokens.length; i++) {
      const token = state.tokens[i]
      if (token.type !== 'container_quiz_open') {
        if (token.type === 'html_block' && token.content.includes('<QuizExam')) inExam = true
        out.push(token)
        if (ids.length === 0 && token.type === 'heading_close' && token.tag === 'h2') scoreAt = out.length
        continue
      }

      let end = i + 1
      while (state.tokens[end].type !== 'container_quiz_close') end++
      const body = state.tokens.slice(i + 1, end)
      const level = token.level + 1
      const no = ids.length + 1
      const fail = (reason) => {
        throw new Error(`${file}: ${no}번 문제(${token.info}) ${reason}`)
      }

      const at = body.findIndex((t, n) => t.type === 'paragraph_open' && t.level === level && answerOf(body[n + 1]) !== null)
      if (at < 0) fail('에 "답:" 줄이 없다. 앞뒤로 빈 줄을 두고 한 줄로 적는다')
      const answer = answerOf(body[at + 1]).replaceAll('`', '')
      const explain = body.slice(at + 3)
      if (explain.length === 0) fail('에 해설이 없다')

      let question = body.slice(0, at)
      let choices = []
      let type = 'short'
      if (answer === '서술') {
        type = 'essay'
      } else if (/^\d$/.test(answer)) {
        const split = splitChoices(question, level)
        if (split) {
          type = 'choice'
          question = split.question
          choices = split.choices
          if (Number(answer) < 1 || Number(answer) > choices.length) fail(`의 답 ${answer}번이 보기에 없다`)
        }
      }

      const { kind, label } = parseQuizInfo(token.info)
      const qid = hash(token.meta.source)
      ids.push(qid)
      const attrs = Object.entries({ type, no, qid, kind, label, answer, count: choices.length })
        .map(([name, value]) => `${name}="${escapeHtml(String(value))}"`)
        .join(' ')
      out.push(
        html(`<QuizItem ${attrs}>`),
        ...slot('question', question),
        ...choices.flatMap((tokens, n) => slot(`c${n + 1}`, tokens)),
        ...slot('explain', explain),
        html('</QuizItem>'),
      )
      i = end
    }

    if (ids.length === 0) return
    if (!inExam && scoreAt >= 0) out.splice(scoreAt, 0, html(`<QuizScore ids="${ids.join(',')}" />`))
    state.tokens = out
  })
}
