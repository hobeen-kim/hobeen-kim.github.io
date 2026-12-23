<template>
  <dl class="gl-list">
    <div
      v-for="item in items"
      :key="item.id"
      class="gl-entry"
      :class="{ 'is-target': targetId === item.id }"
    >
      <dt class="gl-entry-term">
        <span :id="`term-${item.id}`" class="gl-entry-anchor"></span>{{ item.term }}
        <span v-if="item.full || item.ko" class="gl-entry-names">{{ [item.full, item.ko].filter(Boolean).join(' · ') }}</span>
      </dt>
      <dd class="gl-entry-short">{{ item.short }}</dd>
      <dd v-if="item.detail" class="gl-entry-detail">{{ item.detail }}</dd>
      <dd v-if="item.see" class="gl-entry-see">
        <RouterLink :to="item.see">{{ seeLabel(item.see, route.path) }}</RouterLink>
      </dd>
    </div>
  </dl>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vuepress/client'
import { glossaries, seeLabel } from '../data/glossary/index.js'

const props = defineProps({
  g: { type: String, default: 'isobus' },
  cat: { type: String, default: '' },
})

const route = useRoute()
const targetId = ref(null)

const items = computed(() =>
  (glossaries[props.g] ?? [])
    .filter((item) => !props.cat || item.cat === props.cat)
    .sort((a, b) => a.term.localeCompare(b.term, 'en', { sensitivity: 'base' })),
)

onMounted(() => {
  // The default theme rewrites the hash to the active heading while scrolling, so keep the last term hash.
  watch(
    () => route.hash,
    (hash) => {
      if (hash.startsWith('#term-')) targetId.value = hash.slice('#term-'.length)
    },
    { immediate: true },
  )
  // 이 부품은 사전 쪽에서만 따로 불러온다. 다른 쪽의 링크로 들어오면 라우터가 용어를 찾을 때 목록이 아직 없으므로 여기서 옮겨 간다
  const target = items.value.some((item) => route.hash === `#term-${item.id}`) && document.getElementById(route.hash.slice(1))
  if (target) {
    const { top } = target.getBoundingClientRect()
    if (top < 0 || top > window.innerHeight) target.scrollIntoView()
  }
})
</script>
