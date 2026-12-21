<script setup lang="ts">
// 기본 테마의 VPSidebarItem.vue를 옮겨 와 심화 배지만 더했다(config.mjs의 alias로 바꿔 끼운다).
// 제목 끝의 "(심화)"는 배지로 바꿔 보이고, 닫힌 장에는 심화 절 개수(deepCount)를 붙인다.
import VPAutoLink from '@theme/VPAutoLink.vue'
import VPDropdownTransition from '@theme/VPDropdownTransition.vue'
import { isActiveSidebarItem } from '@theme/isActiveSidebarItem'
import { useToggle } from '@vueuse/core'
import { computed, nextTick, onBeforeUnmount, toRefs } from 'vue'
import { useRoute, useRouter } from 'vuepress/client'

const props = withDefaults(
  defineProps<{
    /**
     * The sidebar item to be rendered
     */
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    item: any
    /**
     * The depth of the current sidebar item
     */
    depth?: number
  }>(),
  { depth: 0 },
)

const { item, depth } = toRefs(props)
const route = useRoute()
const router = useRouter()

const collapsible = computed(
  () => 'collapsible' in item.value && item.value.collapsible,
)
const DEEP = /\s*\(심화\)\s*$/
const isDeep = computed(() => DEEP.test(item.value.text ?? ''))
const label = computed(() => (item.value.text ?? '').replace(DEEP, ''))
// 펼쳐진 장은 절마다 배지가 붙으므로 개수를 숨긴다
const deepCount = computed(() =>
  item.value.children?.length ? 0 : (item.value.deepCount ?? 0),
)

const isActive = computed(() => isActiveSidebarItem(item.value, route))
const itemClass = computed(() => ({
  'vp-sidebar-item': true,
  'vp-sidebar-heading': depth.value === 0,
  'active': isActive.value,
  'collapsible': collapsible.value,
}))

const isOpenDefault = computed(() =>
  collapsible.value ? isActive.value : true,
)
// eslint-disable-next-line vue/no-ref-object-reactivity-loss
const [isOpen, toggleIsOpen] = useToggle(isOpenDefault.value)
const onClick = (e: Event): void => {
  if (collapsible.value) {
    e.preventDefault()
    // toggle open status on click
    toggleIsOpen()
  }
}

// reset open status after navigation
const unregisterRouterHook = router.afterEach(() => {
  void nextTick(() => {
    isOpen.value = isOpenDefault.value
  })
})
onBeforeUnmount(() => {
  unregisterRouterHook()
})
</script>

<template>
  <li>
    <VPAutoLink v-if="item.link" :class="itemClass" :config="item">
      <template #default>
        {{ label }}{{ ' ' }}<span v-if="isDeep" class="deep-badge">심화</span>
        <span
          v-else-if="deepCount"
          class="deep-badge"
          :title="`심화 절 ${deepCount}개`"
          >심화 {{ deepCount }}</span
        >
      </template>
    </VPAutoLink>
    <p
      v-else
      tabindex="0"
      :class="itemClass"
      @click="onClick"
      @keydown.enter="onClick"
    >
      {{ item.text }}
      <span
        v-if="collapsible"
        class="arrow"
        :class="isOpen ? 'down' : 'right'"
      />
    </p>

    <VPDropdownTransition v-if="'children' in item && item.children.length">
      <ul v-show="isOpen" class="vp-sidebar-children">
        <VPSidebarItem
          v-for="child in item.children"
          :key="`${depth}${child.text}${child.link}`"
          :item="child"
          :depth="depth + 1"
        />
      </ul>
    </VPDropdownTransition>
  </li>
</template>

<style lang="scss">
@use '@vuepress/theme-default/styles/mixins';
@use '@vuepress/theme-default/styles/variables' as *;

.vp-sidebar-item {
  border-left: 0.25rem solid transparent;
  color: var(--vp-c-text);
  cursor: default;

  &:focus-visible {
    outline-width: 1px;
    outline-offset: -1px;
  }

  &.vp-sidebar-heading {
    box-sizing: border-box;
    width: 100%;
    margin: 0;
    padding: 0.35rem 1.5rem 0.35rem 1.25rem;

    font-weight: bold;
    font-size: 1.1em;

    transition: color 0.15s ease;

    + .vp-sidebar-children {
      @include mixins.dropdown-wrapper;

      margin-bottom: 0.75rem;
    }
  }

  &.collapsible {
    cursor: pointer;
  }

  &:not(.vp-sidebar-heading) {
    display: inline-block;

    box-sizing: border-box;
    width: 100%;
    margin: 0;
    padding: 0.35rem 1rem 0.35rem 2rem;

    font-weight: 400;
    font-size: 1em;
    line-height: 1.4;

    + .vp-sidebar-children {
      padding-left: 1rem;
      font-size: 0.95em;
    }

    .vp-sidebar-children .vp-sidebar-children & {
      padding: 0.25rem 1rem 0.25rem 1.75rem;

      &.active {
        border-left-color: transparent;
        font-weight: 500;
      }
    }

    a.vp-sidebar-heading + .vp-sidebar-children &.active {
      border-left-color: transparent;
    }
  }

  &.active:not(p.vp-sidebar-heading) {
    border-left-color: var(--vp-c-accent);
    color: var(--vp-c-accent);
    font-weight: 600;
  }

  .deep-badge {
    display: inline-block;
    padding: 0 0.45em;
    border-radius: 0.6em;
    background: var(--vp-c-accent-soft);
    color: var(--vp-c-accent);
    font-weight: 500;
    font-size: 0.72rem;
    line-height: 1.5;
    white-space: nowrap;
    vertical-align: 0.08em;
  }

  .auto-link {
    display: block;
  }

  &.auto-link {
    display: block;
    cursor: pointer;

    &:hover {
      color: var(--vp-c-accent);
    }
  }
}
</style>
