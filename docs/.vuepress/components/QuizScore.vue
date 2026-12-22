<template>
  <div class="qz-score">
    <p class="qz-score-text">{{ summary }}</p>
    <p v-if="solved > 0" class="qz-score-actions">
      <button v-if="wrong.length > 0 || filtered" type="button" class="qz-mark" :aria-pressed="filtered" @click="toggle">
        {{ filtered ? '모든 문제 보기' : '틀린 문제만 보기' }}
      </button>
      <button type="button" class="qz-text-button" @click="reset">기록 지우기</button>
    </p>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { clearQuizResults, loadQuizResults, quizResults } from '../utils/quizResults.js'

const props = defineProps({
  ids: { type: String, required: true },
})

const ids = props.ids.split(',')
const mounted = ref(false)

const results = computed(() => (mounted.value ? ids.filter((id) => id in quizResults.byId) : []))
const solved = computed(() => results.value.length)
const wrong = computed(() => results.value.filter((id) => !quizResults.byId[id]))
const filtered = computed(() => mounted.value && quizResults.only !== null)

const summary = computed(() =>
  solved.value === 0
    ? `${ids.length}문제. 답을 고르고 "답 확인"을 누르면 맞았는지와 해설이 나온다.`
    : `${ids.length}문제 가운데 ${solved.value}문제를 풀어 ${solved.value - wrong.value.length}문제를 맞혔다.`,
)

const toggle = () => {
  // 풀다가 맞히면 곧바로 사라지지 않도록, 누른 때의 틀린 문제를 적어 둔다
  quizResults.only = filtered.value ? null : [...wrong.value]
}

const reset = () => {
  quizResults.only = null
  clearQuizResults(ids)
}

onMounted(() => {
  loadQuizResults()
  mounted.value = true
})

onBeforeUnmount(() => {
  quizResults.only = null
})
</script>

<style lang="scss">
.qz-score {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.25rem 1rem;
  margin: 1rem 0;
  color: var(--vp-c-text-mute);
}

.qz-score-text,
.qz-score-actions {
  margin: 0;
}

.qz-score-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 1rem;
}
</style>
