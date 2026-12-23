<template>
  <section v-show="visible" class="qz" :aria-label="`${no}번 문제`">
    <p class="qz-head">
      <strong class="qz-no">{{ no }}</strong>
      <span class="qz-kind" :class="{ past: kind === '기출' }">{{ kind }}</span>
      <span class="qz-label">{{ label }}</span>
      <span v-if="lastTime" class="qz-last">{{ lastTime }}</span>
    </p>

    <div class="qz-question"><slot name="question" /></div>

    <div v-if="type === 'choice'" class="qz-choices" role="radiogroup" :aria-label="`${no}번 보기`">
      <label v-for="n in Number(count)" :key="n" class="qz-choice" :class="choiceState(n)">
        <input v-model="picked" type="radio" :name="`quiz-${qid}`" :value="String(n)" :disabled="shown">
        <span class="qz-choice-no">{{ n }}</span>
        <div class="qz-choice-text"><slot :name="`c${n}`" /></div>
        <span v-if="choiceState(n)" class="qz-choice-mark">{{ choiceState(n) === 'right' ? '정답' : '고른 답' }}</span>
      </label>
    </div>

    <div v-else-if="type === 'short'" class="qz-blanks">
      <label v-for="(blank, n) in blanks" :key="n" class="qz-blank">
        <span class="qz-blank-name">{{ blank.name || '답' }}</span>
        <input
          v-model="typed[n]"
          type="text"
          autocomplete="off"
          autocapitalize="off"
          spellcheck="false"
          :disabled="shown"
          :class="shown && (blankRight(n) ? 'right' : 'wrong')"
          @keydown.enter="onEnter"
        >
        <span v-if="shown" class="qz-blank-answer">{{ blank.accepts.join(', ') }}</span>
      </label>
    </div>

    <textarea
      v-else
      v-model="essay"
      class="qz-essay"
      rows="6"
      :aria-label="`${no}번 답안`"
      placeholder="답안을 적어 보고 모범 답안과 견준다"
    />

    <div v-if="!exam && !shown" class="qz-actions">
      <button type="button" class="qz-button" :disabled="!canCheck" @click="check">
        {{ type === 'essay' ? '모범 답안 보기' : '답 확인' }}
      </button>
      <button v-if="type !== 'essay'" type="button" class="qz-text-button" @click="giveUp">모르겠다</button>
    </div>

    <div class="qz-result" role="status">
      <p v-if="shown && verdict" class="qz-verdict" :class="correct ? 'right' : 'wrong'">{{ verdict }}</p>
    </div>

    <div v-show="shown" class="qz-explain">
      <p class="qz-explain-title">{{ type === 'essay' ? '모범 답안' : '해설' }}</p>
      <slot name="explain" />
    </div>

    <p v-if="shown && type === 'essay' && exam" class="qz-self">
      <label>
        내 점수
        <input v-model.number="ownPoints" type="number" min="0" :max="points">
        / {{ points }}점
      </label>
    </p>
    <p v-else-if="shown && type === 'essay'" class="qz-self">
      <span>스스로 매긴다</span>
      <button type="button" class="qz-mark" :aria-pressed="correct === true" @click="mark(true)">핵심을 모두 썼다</button>
      <button type="button" class="qz-mark" :aria-pressed="correct === false" @click="mark(false)">빠뜨린 것이 있다</button>
    </p>
    <p v-else-if="shown && type === 'short' && !correct && !gaveUp" class="qz-self">
      <button type="button" class="qz-mark" :aria-pressed="false" @click="mark(true)">내 답도 같은 뜻이다</button>
    </p>

    <div v-if="!exam && shown" class="qz-actions">
      <button type="button" class="qz-text-button" @click="retry">다시 풀기</button>
    </div>
  </section>
</template>

<script setup>
import { computed, inject, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { loadQuizResults, quizResults, saveQuizResult } from '../utils/quizResults.js'

const props = defineProps({
  type: { type: String, required: true },
  no: { type: String, required: true },
  qid: { type: String, required: true },
  kind: { type: String, default: '' },
  label: { type: String, default: '' },
  answer: { type: String, required: true },
  count: { type: String, default: '0' },
})

// 모의고사(QuizExam) 안에서는 끝에 한꺼번에 채점한다
const exam = inject('quiz-exam', null)

const picked = ref('')
const typed = ref([])
const essay = ref('')
const shown = ref(false)
const gaveUp = ref(false)
const correct = ref(null)
const ownPoints = ref(0)
const mounted = ref(false)

const points = Number(/(\d+)점/.exec(props.label)?.[1] ?? 1)

const blanks = computed(() =>
  props.type === 'short'
    ? props.answer.split(/\s+\/\s+(?=[^=|]{1,8}\s=\s)/).map((part) => {
        const [, name = '', accepts] = /^(?:([^=|]{1,8})\s=\s)?(.+)$/s.exec(part)
        return { name: name.trim(), accepts: accepts.split(/\s+\|\s+/).map((text) => text.trim()) }
      })
    : [],
)

// 띄어쓰기와 대소문자는 보지 않는다. 낱말로만 된 답이면 붙임표와 괄호도 보지 않는다(SHA512는 SHA-512와 같다).
// 맨 앞의 붙임표는 부호라서 본다(-1은 1과 다르다). 옵션이 든 명령은 대소문자까지 본다(-M은 -m과 다르다)
const tidy = (text) => text.normalize('NFC').trim().replace(/\s+/g, ' ')
const squash = (text) => tidy(text).toLowerCase().replace(/ /g, '')
const loosen = (text) => squash(text).replace(/[_·.()]|(?!^)-/g, '')
const isWords = (text) => /^[\p{L}\p{N}(][\p{L}\p{N}\s\-_·.()]*$/u.test(text)
const isCommand = (text) => /(^|\s)--?\p{L}/u.test(text)
const same = (typedText, accept) =>
  isCommand(accept)
    ? tidy(typedText) === tidy(accept)
    : squash(typedText) === squash(accept) || (isWords(accept) && loosen(typedText) === loosen(accept))

// '티켓 발급 서버(TGS)'처럼 이름과 줄임말을 함께 적는 꼴은 괄호 앞과 안이 저마다 정답일 때 맞다
const withShort = (text) => /^([^()]+)\(([^()]+)\)$/.exec(tidy(text))
const accepted = (text, accepts) => {
  const one = (part) => accepts.some((accept) => same(part, accept))
  const pair = withShort(text)
  return one(text) || (pair !== null && one(pair[1]) && (one(pair[2]) || pair[2].split(',').every(one)))
}

const blankRight = (n) => accepted(typed.value[n] ?? '', blanks.value[n].accepts)

const answered = computed(() => {
  if (props.type === 'choice') return picked.value !== ''
  if (props.type === 'short') return blanks.value.every((_, n) => (typed.value[n] ?? '').trim() !== '')
  return essay.value.trim() !== ''
})
const canCheck = computed(() => props.type === 'essay' || answered.value)

const visible = computed(() => !quizResults.only || quizResults.only.includes(props.qid))

const lastTime = computed(() => {
  const last = mounted.value && !shown.value && !exam ? quizResults.byId[props.qid] : undefined
  if (last === undefined) return ''
  return last ? '지난번에 맞혔다' : '지난번에 틀렸다'
})

const verdict = computed(() => {
  if (props.type === 'essay') return ''
  if (correct.value) return '정답'
  if (props.type === 'choice') return gaveUp.value || !picked.value ? `정답은 ${props.answer}번` : `오답. 정답은 ${props.answer}번`
  if (gaveUp.value) return ''
  const rightCount = blanks.value.filter((_, n) => blankRight(n)).length
  return rightCount > 0 ? `오답. ${blanks.value.length}칸 가운데 ${rightCount}칸이 맞았다` : '오답'
})

const choiceState = (n) => {
  if (!shown.value) return ''
  if (String(n) === props.answer) return 'right'
  return String(n) === picked.value ? 'wrong' : ''
}

const grade = () => {
  if (props.type === 'choice') return picked.value === props.answer
  if (props.type === 'short') return blanks.value.every((_, n) => blankRight(n))
  return null
}

const mark = (value) => {
  correct.value = value
  if (!exam) saveQuizResult(props.qid, value)
}

const check = () => {
  shown.value = true
  if (props.type !== 'essay') mark(grade())
}

const giveUp = () => {
  gaveUp.value = true
  shown.value = true
  mark(false)
}

const retry = () => {
  picked.value = ''
  typed.value = []
  essay.value = ''
  shown.value = false
  gaveUp.value = false
  correct.value = null
  ownPoints.value = 0
}

const onEnter = (event) => {
  // 한글을 조합하는 중의 엔터는 글자를 확정하는 것이다
  if (!event.isComposing && !exam && canCheck.value) check()
}

const earned = computed(() => {
  if (props.type === 'essay') return Math.min(Math.max(Number(ownPoints.value) || 0, 0), points)
  if (props.type === 'short' && blanks.value.length > 1 && !correct.value) {
    return (points * blanks.value.filter((_, n) => blankRight(n)).length) / blanks.value.length
  }
  return correct.value ? points : 0
})

if (exam) {
  const entry = { no: Number(props.no), qid: props.qid, type: props.type, points, answered, earned, correct }
  exam.add(entry)
  onBeforeUnmount(() => exam.remove(entry))
  watch(exam.graded, (graded) => {
    if (graded) {
      shown.value = true
      correct.value = grade()
    } else {
      retry()
    }
  })
}

onMounted(() => {
  loadQuizResults()
  mounted.value = true
})
</script>

<style lang="scss">
.qz {
  margin: 1.25rem 0;
  padding: 1rem 1.25rem 1.1rem;
  border: 1px solid var(--vp-c-border);
  border-radius: 8px;
  background-color: var(--vp-c-bg);
  word-break: keep-all;
  overflow-wrap: anywhere;

  /* 긴 코드가 카드를 넘지 않게 하는 위의 규칙을 표가 물려받으면 'WPA2'가 'WPA / 2'로 꺾인다. 표는 넘치면 옆으로 민다 */
  th,
  td {
    overflow-wrap: normal;
  }

  .qz-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.25rem 0.6rem;
    margin: 0 0 0.6rem;
    color: var(--vp-c-text-mute);
    font-size: 0.875rem;
    line-height: 1.5;
  }

  .qz-no {
    color: var(--vp-c-text);
    font-size: 1.05rem;
    font-variant-numeric: tabular-nums;
  }

  .qz-kind {
    padding: 0 0.5rem;
    border-radius: 4px;
    background-color: var(--vp-c-grey-soft);
    color: var(--vp-c-grey-text);
    font-weight: 600;

    &.past {
      background-color: var(--vp-c-blue-soft);
      color: var(--vp-c-blue-text);
    }
  }

  .qz-last {
    margin-left: auto;
  }

  .qz-question > :first-child {
    margin-top: 0;
  }

  .qz-question > :last-child {
    margin-bottom: 0.75rem;
  }

  .qz-choices {
    display: grid;
    gap: 0.4rem;
  }

  .qz-choice {
    display: flex;
    align-items: baseline;
    gap: 0.6rem;
    padding: 0.5rem 0.75rem;
    border: 1px solid var(--vp-c-border);
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.15s ease-out, border-color 0.15s ease-out;

    // 화면 읽기 프로그램과 자판을 위해 라디오 단추는 남겨 두고 모양만 감춘다
    input {
      position: absolute;
      opacity: 0;
      pointer-events: none;
    }

    &:hover:not(:has(input:disabled)) {
      background-color: var(--vp-c-control-hover);
    }

    &:has(input:checked:enabled) {
      border-color: var(--vp-c-accent);
      background-color: var(--vp-c-accent-soft);
    }

    &:has(input:focus-visible) {
      outline: 2px solid var(--vp-c-accent);
      outline-offset: 2px;
    }

    &:has(input:disabled) {
      cursor: default;
    }

    &.right {
      border-color: var(--vp-c-green-text);
      background-color: var(--vp-c-green-soft);
    }

    &.wrong {
      border-color: var(--vp-c-red-text);
      background-color: var(--vp-c-red-soft);
    }
  }

  .qz-choice-no {
    flex: none;
    box-sizing: border-box;
    width: 1.5rem;
    height: 1.5rem;
    border: 1px solid currentColor;
    border-radius: 50%;
    color: var(--vp-c-text-mute);
    font-size: 0.85rem;
    font-variant-numeric: tabular-nums;
    line-height: calc(1.5rem - 2px);
    text-align: center;
  }

  .qz-choice:has(input:checked) .qz-choice-no,
  .qz-choice.right .qz-choice-no {
    color: var(--vp-c-text);
  }

  .qz-choice-text {
    flex: 1;
    min-width: 0;

    > :first-child {
      margin-top: 0;
    }

    > :last-child {
      margin-bottom: 0;
    }
  }

  .qz-choice-mark {
    flex: none;
    font-size: 0.85rem;
    font-weight: 600;
  }

  .right .qz-choice-mark,
  .qz-verdict.right {
    color: var(--vp-c-green-text);
  }

  .wrong .qz-choice-mark,
  .qz-verdict.wrong {
    color: var(--vp-c-red-text);
  }

  .qz-blanks {
    display: grid;
    gap: 0.5rem;
  }

  .qz-blank {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.4rem 0.75rem;
  }

  .qz-blank-name {
    min-width: 1.5rem;
    font-weight: 600;
  }

  .qz-blank-answer {
    font-weight: 600;
  }

  .qz-blank input,
  .qz-essay,
  .qz-self input {
    border: 1px solid var(--vp-c-border);
    border-radius: 6px;
    background-color: var(--vp-c-bg);
    color: var(--vp-c-text);
    caret-color: var(--vp-c-accent);
    font: inherit;

    &:focus-visible {
      outline: 2px solid var(--vp-c-accent);
      outline-offset: 1px;
    }

    &.right {
      border-color: var(--vp-c-green-text);
      background-color: var(--vp-c-green-soft);
    }

    &.wrong {
      border-color: var(--vp-c-red-text);
      background-color: var(--vp-c-red-soft);
    }
  }

  .qz-blank input {
    width: min(20rem, 100%);
    padding: 0.4rem 0.7rem;
  }

  .qz-essay {
    display: block;
    box-sizing: border-box;
    width: 100%;
    padding: 0.6rem 0.8rem;
    line-height: 1.6;
    resize: vertical;

    &::placeholder {
      color: var(--vp-c-text-mute);
    }
  }

  .qz-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem 1rem;
    align-items: center;
    margin-top: 0.85rem;
  }

  .qz-verdict {
    margin: 0.85rem 0 0;
    font-size: 1.05rem;
    font-weight: 700;
  }

  .qz-explain {
    margin-top: 0.75rem;
    padding: 0.75rem 1rem;
    border-radius: 6px;
    background-color: var(--vp-c-bg-alt);

    > :last-child {
      margin-bottom: 0;
    }
  }

  .qz-explain-title {
    margin: 0 0 0.35rem;
    font-weight: 700;

    + * {
      margin-top: 0;
    }
  }

  .qz-self {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem 0.75rem;
    margin: 0.85rem 0 0;

    input {
      width: 4rem;
      padding: 0.25rem 0.5rem;
    }
  }
}

.qz-button,
.qz-text-button,
.qz-mark {
  border-radius: 6px;
  font: inherit;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--vp-c-accent);
    outline-offset: 2px;
  }
}

.qz-button {
  padding: 0.4rem 1.1rem;
  border: 1px solid var(--vp-c-accent-bg);
  background-color: var(--vp-c-accent-bg);
  color: var(--vp-c-accent-text);
  font-weight: 600;
  transition: background-color 0.15s ease-out;

  &:hover:not(:disabled) {
    background-color: var(--vp-c-accent-hover);
  }

  &:disabled {
    border-color: var(--vp-c-border);
    background-color: var(--vp-c-control);
    color: var(--vp-c-text-mute);
    cursor: not-allowed;
  }
}

.qz-text-button {
  padding: 0.4rem 0.25rem;
  border: 0;
  background: none;
  color: var(--vp-c-text-mute);
  text-decoration: underline;
  text-underline-offset: 0.2em;

  &:hover {
    color: var(--vp-c-text);
  }
}

.qz-mark {
  padding: 0.3rem 0.8rem;
  border: 1px solid var(--vp-c-border);
  background-color: var(--vp-c-bg);
  color: var(--vp-c-text);

  &:hover {
    background-color: var(--vp-c-control-hover);
  }

  &[aria-pressed='true'] {
    border-color: var(--vp-c-accent);
    background-color: var(--vp-c-accent-soft);
    font-weight: 600;
  }
}

@media (max-width: 480px) {
  .qz {
    padding: 0.85rem 0.9rem 1rem;

    .qz-choice {
      padding: 0.5rem 0.6rem;
    }

    .qz-last {
      margin-left: 0;
    }
  }
}
</style>
