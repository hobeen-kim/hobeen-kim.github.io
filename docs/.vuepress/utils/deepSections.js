import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const STUDY_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../_study')

// 장 하나에서 제목 끝에 "(심화)"가 붙은 절(##, ###)을 센다. 코드 블록 안은 세지 않는다.
const countDeepSections = (link) => {
  const file = path.join(STUDY_DIR, `${link.replace(/^\/study\//, '')}.md`)
  if (!fs.existsSync(file)) return 0
  let fenced = false
  return fs.readFileSync(file, 'utf8').split('\n').filter((line) => {
    if (/^\s*(```|~~~)/.test(line)) fenced = !fenced
    return !fenced && /^#{2,3} .*\(심화\)\s*$/.test(line)
  }).length
}

const withCount = (item) => {
  if (typeof item === 'string') return item
  if (item.children) return { ...item, children: item.children.map(withCount) }
  const deepCount = item.link?.startsWith('/study/') ? countDeepSections(item.link) : 0
  return deepCount ? { ...item, deepCount } : item
}

// 왼쪽 네비의 장마다 심화 절 개수를 붙인다. 보여 주는 일은 theme/VPSidebarItem.vue가 한다.
export const withDeepCounts = (sidebar) =>
  Object.fromEntries(Object.entries(sidebar).map(([base, items]) =>
    [base, Array.isArray(items) ? items.map(withCount) : items]))
