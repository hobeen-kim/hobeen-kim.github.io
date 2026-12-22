import { reactive } from 'vue'

// 문제마다 맞혔는지를 브라우저에 남긴다. 열쇠는 문제 본문으로 만든 값이라, 문제를 고치면 기록도 새로 시작한다.
const STORAGE_KEY = 'quiz-results'

export const quizResults = reactive({
  byId: {},
  // "틀린 문제만 보기"를 켰을 때 보일 문제들. null이면 모두 보인다
  only: null,
})

let loaded = false

export const loadQuizResults = () => {
  if (loaded || typeof window === 'undefined') return
  loaded = true
  try {
    Object.assign(quizResults.byId, JSON.parse(window.localStorage.getItem(STORAGE_KEY) ?? '{}'))
  } catch {
    // 저장소를 쓸 수 없는 브라우저에서는 이번 방문 동안만 기억한다
  }
}

const persist = () => {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(quizResults.byId))
  } catch {
    // 위와 같다
  }
}

export const saveQuizResult = (qid, correct) => {
  quizResults.byId[qid] = correct ? 1 : 0
  persist()
}

export const clearQuizResults = (qids) => {
  for (const qid of qids) delete quizResults.byId[qid]
  persist()
}
