<template>
  <div class="study-index">
    <h1 class="index-title">공부하기</h1>
    <p class="lead">스터디 {{ total }}개를 {{ areas.length }}개 분야로 묶었다. 모두 {{ chapters }}장이다.</p>

    <nav class="jump" aria-label="분야 바로가기">
      <a v-for="area in areas" :key="area.id" :href="`#${area.id}`" :style="{ '--hue': area.hue }" class="tone">
        {{ area.name }} <span class="jump-count">{{ area.studies.length }}</span>
      </a>
    </nav>

    <section v-for="area in areas" :id="area.id" :key="area.id" class="area tone" :style="{ '--hue': area.hue }">
      <header class="area-head">
        <h2 class="area-name">{{ area.name }}</h2>
        <p v-if="area.summary" class="area-summary">{{ area.summary }}</p>
      </header>
      <div class="grid">
        <StudyCard
          v-for="(study, i) in area.studies"
          :key="study.slug"
          :study="study"
          :style="{ '--span': area.spans[i] }"
        />
      </div>
      <p v-if="area.planned.length" class="planned">
        <span class="planned-label">준비 중</span>{{ area.planned.join(', ') }}
      </p>
    </section>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import StudyCard from './StudyCard.vue'
import { areas as areaData } from '../data/study-areas.js'

const studies = Object.fromEntries((__STUDIES__ || []).map((s) => [s.slug, s]))

// 여섯 칸 줄에 카드를 빈틈없이 놓는다. 첫 카드가 네 칸, 나머지는 두 칸이고, 네 장이면 마지막 카드가 다시 넓어진다.
const spansFor = (n) => {
  if (n === 1) return [6]
  if (n % 3 === 0) return Array(n).fill(2)
  if (n % 3 === 2) return [4, ...Array(n - 1).fill(2)]
  return [4, 2, 2, 4, ...Array(n - 4).fill(2)]
}

const listed = areaData.flatMap((a) => a.studies)
const titleOf = (slug) => listed.find((s) => s.slug === slug)?.title ?? studies[slug]?.frontmatter.title

const toCard = (entry) => {
  const { slug, frontmatter, path, chapters } = studies[entry.slug]
  return {
    slug,
    path,
    chapters,
    title: entry.title ?? frontmatter.title,
    summary: entry.summary ?? frontmatter.description,
    after: studies[entry.after] && { path: studies[entry.after].path, title: titleOf(entry.after) },
  }
}

const listedSlugs = new Set(listed.map((s) => s.slug))
const rest = Object.keys(studies).filter((slug) => !listedSlugs.has(slug)).map((slug) => ({ slug }))

const areas = [
  ...areaData,
  { id: 'etc', name: '그 밖의 스터디', hue: 200, studies: rest, planned: [] },
]
  .map((area) => ({ ...area, studies: area.studies.filter((s) => studies[s.slug]).map(toCard) }))
  .filter((area) => area.studies.length)
  .map((area) => ({ ...area, spans: spansFor(area.studies.length) }))

const total = areas.reduce((sum, a) => sum + a.studies.length, 0)
const chapters = areas.reduce((sum, a) => sum + a.studies.reduce((n, s) => n + s.chapters, 0), 0)

onMounted(() => document.body.classList.remove('page-has-title'))
</script>

<style>
/* 카드가 들어갈 만큼 이 쪽만 넓힌다 */
.study-index-page { --content-width: 1120px; }
.study-index-page .vp-page-meta,
.study-index-page .vp-page-nav { display: none; }
</style>

<style scoped>
.tone {
  --panel: oklch(0.925 0.055 var(--hue));
  --panel-hover: oklch(0.895 0.075 var(--hue));
  --mid: oklch(0.8 0.1 var(--hue));
  --ink: oklch(0.42 0.115 var(--hue));
  --hot: oklch(0.6 0.19 var(--hue));
}

html[data-theme='dark'] .tone {
  --panel: oklch(0.29 0.05 var(--hue));
  --panel-hover: oklch(0.33 0.065 var(--hue));
  --mid: oklch(0.45 0.085 var(--hue));
  --ink: oklch(0.86 0.085 var(--hue));
  --hot: oklch(0.75 0.16 var(--hue));
}

.study-index {
  padding-top: 2.5rem;
  word-break: keep-all;
}
.study-index ::selection { background: oklch(0.85 0.12 150); color: oklch(0.2 0.04 150); }

.study-index .index-title {
  margin: 0;
  padding: 0;
  font-size: 2.5rem;
  line-height: 1.2;
  font-weight: 800;
  letter-spacing: -0.02em;
}

.study-index .index-title + .lead {
  margin: 0.75rem 0 0;
  font-size: 1.05rem;
  color: var(--vp-c-text-mute);
}

.jump {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1.5rem 0 0;
}

.jump a {
  padding: 0.45rem 0.9rem;
  border-radius: 999px;
  background: var(--panel);
  color: var(--ink);
  font-weight: 600;
  font-size: 0.95rem;
  text-decoration: none;
  transition: background-color 0.2s ease;
}

.jump a:hover { background: var(--panel-hover); }
.jump a:focus-visible { outline: 3px solid var(--hot); outline-offset: 2px; }
.jump-count { font-variant-numeric: tabular-nums; font-weight: 500; }

.area {
  /* 바로가기로 오면 라우터가 이 구역의 꼭대기를 화면 맨 위에 맞춘다. 제목이 상단 바에 가리지 않게 안쪽 여백으로 띄운다 */
  padding-top: calc(var(--navbar-height, 3.6rem) + 1.25rem);
}

.area-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.25rem 1rem;
  margin-bottom: 1.25rem;
}

.study-index .area-name {
  margin: 0;
  padding: 0;
  border: 0;
  font-size: 1.75rem;
  line-height: 1.3;
  font-weight: 800;
  letter-spacing: -0.015em;
  color: var(--ink);
}

.study-index .area-name + .area-summary {
  margin: 0;
  color: var(--vp-c-text-mute);
}

.grid {
  display: grid;
  gap: 1.75rem;
}

@media (min-width: 720px) {
  .grid {
    grid-template-columns: repeat(6, 1fr);
    gap: 2.5rem 1.5rem;
  }

  .grid > * { grid-column: span 3; }
  .grid > :first-child:nth-last-child(odd) { grid-column: span 6; }
}

@media (min-width: 960px) {
  .grid > *,
  .grid > :first-child:nth-last-child(odd) { grid-column: span var(--span); }
}

.planned {
  margin: 1.75rem 0 0;
  font-size: 0.9rem;
  line-height: 1.7;
  color: var(--vp-c-text-mute);
}

.planned-label {
  margin-right: 0.6rem;
  font-weight: 700;
}

@media (max-width: 719px) {
  .study-index { padding-top: 1.25rem; }
  .study-index .index-title { font-size: 2rem; }
  .study-index .area-name { font-size: 1.45rem; }
  .area-head { margin-bottom: 1.25rem; }
}
</style>
