<template>
  <svg class="study-figure" viewBox="0 0 320 180" aria-hidden="true" v-html="markup"/>
</template>

<script setup>
import { computed } from 'vue'
import { figures, fallbackFigure } from '../data/study-figures.js'

const props = defineProps({
  slug: { type: String, required: true },
  chapters: { type: Number, default: 0 },
})
const markup = computed(() => figures[props.slug] ?? fallbackFigure(props.chapters))
</script>

<style scoped>
.study-figure {
  display: block;
  width: 100%;
  height: 100%;
  fill: none;
  stroke: none;
}

.study-figure :deep(.s),
.study-figure :deep(.sm),
.study-figure :deep(.r) {
  stroke: var(--ink);
  stroke-width: 3;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.study-figure :deep(.sm) { stroke: var(--mid); }
.study-figure :deep(.f) { fill: var(--ink); }
.study-figure :deep(.m) { fill: var(--mid); }
.study-figure :deep(.p) { fill: var(--panel); }
.study-figure :deep(.h) { fill: var(--hot); }

.study-figure :deep(.r) {
  stroke: var(--hot);
  stroke-width: 6;
  stroke-dasharray: 100 100;
}
</style>
