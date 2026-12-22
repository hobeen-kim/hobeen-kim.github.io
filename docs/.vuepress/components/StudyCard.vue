<template>
  <article class="study-card">
    <div class="figure">
      <StudyFigure :slug="study.slug" :chapters="study.chapters"/>
    </div>
    <div class="body">
      <h3 class="name"><RouterLink :to="study.path">{{ study.title }}</RouterLink></h3>
      <p class="summary">{{ study.summary }}</p>
      <p class="meta">
        <span class="count">{{ study.chapters }}장</span>
        <span v-if="study.after">
          먼저 볼 것: <RouterLink class="after" :to="study.after.path">{{ study.after.title }}</RouterLink>
        </span>
      </p>
    </div>
  </article>
</template>

<script setup>
import { RouterLink } from 'vue-router'
import StudyFigure from './StudyFigure.vue'

defineProps({
  study: { type: Object, required: true },
})
</script>

<style scoped>
.study-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.figure {
  border-radius: 14px;
  background: var(--panel);
  height: 13rem;
  padding: 1.25rem;
  box-sizing: border-box;
  transition: background-color 0.2s ease;
}

.study-card .name {
  margin: 0;
  padding: 0;
  font-size: 1.3rem;
  line-height: 1.35;
  font-weight: 700;
}

.study-card .name a {
  color: var(--vp-c-text);
  font-weight: inherit;
  text-decoration: none;
}

/* 제목 링크를 카드 전체로 넓힌다 */
.name a::after {
  content: '';
  position: absolute;
  inset: -0.5rem;
  border-radius: 18px;
}

.name a:focus-visible { outline: none; }
.name a:focus-visible::after { outline: 3px solid var(--hot); }

.study-card .name + .summary {
  margin: 0.35rem 0 0;
  max-width: 34em;
  line-height: 1.6;
  color: var(--vp-c-text);
  word-break: keep-all;
  text-wrap: pretty;
}

.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.15rem 0.9rem;
  margin: 0.6rem 0 0;
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--vp-c-text-mute);
}

.count {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}

.after {
  position: relative;
  z-index: 1;
  font-weight: 500;
  color: var(--ink);
  text-decoration: underline;
  text-underline-offset: 0.2em;
  text-decoration-thickness: 1px;
}

.after:hover { text-decoration-thickness: 2px; }
.after:focus-visible { outline: 3px solid var(--hot); outline-offset: 2px; border-radius: 3px; }

@media (hover: hover) {
  .study-card:hover .figure { background: var(--panel-hover); }
  .study-card:hover .name a:not(:active) { color: var(--ink); }
}

/* 카드를 가리키면 그림 속 흐름(신호, 탐색 경로, 토큰)이 처음부터 다시 그려진다 */
@media (prefers-reduced-motion: no-preference) {
  .study-card:hover .figure :deep(.r),
  .study-card:has(.name a:focus-visible) .figure :deep(.r) {
    animation: run 1.1s cubic-bezier(0.22, 1, 0.36, 1);
  }

  @keyframes run {
    from { stroke-dashoffset: 100; }
    to { stroke-dashoffset: 0; }
  }
}

@media (max-width: 719px) {
  .study-card {
    flex-direction: row;
    align-items: flex-start;
    gap: 0.9rem;
  }

  .figure {
    flex: 0 0 7rem;
    height: 5rem;
    padding: 0.5rem;
    border-radius: 10px;
  }

  .study-card .name { font-size: 1.1rem; }
  .study-card .name + .summary { margin-top: 0.2rem; font-size: 0.95rem; }
  .meta { margin-top: 0.35rem; }
}
</style>
