<template>
  <div class="qz-exam">
    <div v-if="graded" ref="report" class="qz-report" tabindex="-1">
      <p class="qz-report-verdict" :class="passed ? 'right' : 'wrong'">
        {{ passed ? '합격선을 넘었다' : '합격선에 못 미쳤다' }}. {{ total }}점
      </p>
      <p v-if="waiting > 0">서술형과 실무형 {{ waiting }}문제는 모범 답안을 보고 점수를 적으면 합계에 더해진다.</p>
      <table>
        <thead>
          <tr><th>{{ bySubject ? '과목' : '구분' }}</th><th>맞힘</th><th>점수</th></tr>
        </thead>
        <tbody>
          <tr v-for="part in parts" :key="part.name">
            <td>{{ part.name }}</td>
            <td>{{ part.right }} / {{ part.items.length }}</td>
            <td v-if="bySubject">{{ part.score }}점<template v-if="part.failed"> (과락)</template></td>
            <td v-else>{{ part.earned }} / {{ part.points }}점</td>
          </tr>
        </tbody>
      </table>
      <p class="qz-report-actions">
        <button v-if="wrongIds.length > 0" type="button" class="qz-mark" :aria-pressed="filtered" @click="toggle">
          {{ filtered ? '모든 문제 보기' : '틀린 문제만 보기' }}
        </button>
        <button type="button" class="qz-text-button" @click="restart">처음부터 다시 풀기</button>
      </p>
    </div>

    <slot />

    <div v-if="!graded" class="qz-exam-bar">
      <span>{{ items.length }}문제 가운데 {{ answeredCount }}문제를 풀었다</span>
      <button type="button" class="qz-button" :disabled="answeredCount === 0" @click="finish">채점하기</button>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, provide, ref, shallowReactive } from 'vue'
import { quizResults } from '../utils/quizResults.js'

const props = defineProps({
  // "시스템 보안:20,네트워크 보안:20"처럼 과목과 문항 수를 순서대로 적는다
  subjects: { type: String, required: true },
  // 과목마다 이 점수에 못 미치면 과락이다. 0이면 보지 않는다
  floor: { type: String, default: '0' },
  pass: { type: String, default: '60' },
  // "실무형:1"처럼 적으면 그 갈래에서 그만큼만 채점한다. 여럿 풀었으면 점수가 높은 것을 센다
  pick: { type: String, default: '' },
})

const items = shallowReactive([])
const graded = ref(false)
const report = ref(null)

provide('quiz-exam', {
  graded,
  add: (item) => items.push(item),
  remove: (item) => items.splice(items.indexOf(item), 1),
})

const round = (value) => Math.round(value * 10) / 10
const sum = (list, pick) => list.reduce((acc, item) => acc + pick(item), 0)

const answeredCount = computed(() => items.filter((item) => item.answered.value).length)

// 과락이 있는 시험(필기)은 과목마다 100점으로 매기고, 없는 시험(실기)은 배점을 그대로 더한다
const bySubject = computed(() => Number(props.floor) > 0)

const chosen = (name, own) => {
  const [target, size] = props.pick.split(':')
  if (name !== target) return own
  return [...own]
    .sort((a, b) => b.earned.value - a.earned.value || b.answered.value - a.answered.value || a.no - b.no)
    .slice(0, Number(size))
}

const parts = computed(() => {
  const sorted = [...items].sort((a, b) => a.no - b.no)
  let from = 0
  return props.subjects.split(',').map((text) => {
    const [name, size] = text.split(':')
    const own = chosen(name, sorted.slice(from, (from += Number(size))))
    const earned = sum(own, (item) => item.earned.value)
    const points = sum(own, (item) => item.points)
    const score = points ? round((100 * earned) / points) : 0
    return {
      name,
      items: own,
      right: own.filter((item) => item.earned.value === item.points).length,
      earned: round(earned),
      points,
      score,
      failed: score < Number(props.floor),
    }
  })
})

const counted = computed(() => parts.value.flatMap((part) => part.items))

const total = computed(() => {
  if (bySubject.value) return round(sum(parts.value, (part) => part.score) / parts.value.length)
  return round((100 * sum(counted.value, (item) => item.earned.value)) / Math.max(sum(counted.value, (item) => item.points), 1))
})

const passed = computed(() => total.value >= Number(props.pass) && !parts.value.some((part) => part.failed))
const waiting = computed(() => counted.value.filter((item) => item.type === 'essay' && item.earned.value === 0).length)
const wrongIds = computed(() => counted.value.filter((item) => item.earned.value < item.points).map((item) => item.qid))
const filtered = computed(() => quizResults.only !== null)

const finish = async () => {
  graded.value = true
  await nextTick()
  report.value?.focus({ preventScroll: true })
  report.value?.scrollIntoView({ block: 'center' })
}

const toggle = () => {
  quizResults.only = filtered.value ? null : [...wrongIds.value]
}

const restart = () => {
  quizResults.only = null
  graded.value = false
}

onBeforeUnmount(() => {
  quizResults.only = null
})
</script>

<style lang="scss">
.qz-report {
  margin: 1.5rem 0;
  padding: 1rem 1.25rem;
  border: 1px solid var(--vp-c-border);
  border-radius: 8px;
  background-color: var(--vp-c-bg-alt);
  word-break: keep-all;

  &:focus-visible {
    outline: 2px solid var(--vp-c-accent);
    outline-offset: 2px;
  }

  td:not(:first-child) {
    font-variant-numeric: tabular-nums;
  }
}

.qz-report-verdict {
  margin: 0 0 0.5rem;
  font-size: 1.2rem;
  font-weight: 700;

  &.right {
    color: var(--vp-c-green-text);
  }

  &.wrong {
    color: var(--vp-c-red-text);
  }
}

.qz-report-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 1rem;
  margin: 0.75rem 0 0;
}

.qz-exam-bar {
  position: sticky;
  bottom: 0;
  z-index: 2;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 1rem;
  margin: 1.5rem 0 0;
  padding: 0.75rem 1rem;
  border: 1px solid var(--vp-c-border);
  border-radius: 8px 8px 0 0;
  background-color: var(--vp-c-bg-elv);
}
</style>
