#!/usr/bin/env bash
# 고른 스터디만 빌드한다. 전체 빌드는 2분이 넘고 메모리를 6GB까지 쓰는데, 한 스터디는 20초 안팎이면 끝난다.
#
#   bash .claude/skills/study-add/scripts/build_part.sh smart-agriculture [다른 스터디 …]
#
# check_render.mjs와 check_quiz.mjs로 화면과 채점을 볼 때 쓴다. 결과는 전체 빌드와 같은 docs/.vuepress/dist에 쓰이고,
# 고르지 않은 스터디와 포스트는 들어 있지 않다. 올리기 전의 마지막 확인은 전체 빌드(npm run docs:build)로 한다.
set -euo pipefail
[ $# -gt 0 ] || { echo "사용법: build_part.sh <slug> [<slug> …]"; exit 2; }
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
for s in "$@"; do [ -d "docs/_study/$s" ] || { echo "없는 스터디: $s"; exit 2; }; done
conf=docs/.vuepress/config.partial.mjs
trap 'rm -f "$conf"' EXIT
cat > "$conf" <<'JS'
import base from './config.mjs'
const only = process.env.ONLY_STUDIES.split(' ')
export default {
  ...base,
  pagePatterns: ['index.md', '_study/README.md', ...only.map((s) => `_study/${s}/**/*.md`), '!.vuepress', '!node_modules'],
}
JS
ONLY_STUDIES="$*" NODE_OPTIONS='--require ./docs/.vuepress/ssr-polyfill.cjs --max-old-space-size=3072' \
  npx --no-install vuepress build docs --config "$conf"
