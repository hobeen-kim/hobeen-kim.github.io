# 인프라 상세

navbar, client.js, studies.js, 컴포넌트는 새 스터디를 알아서 인식하므로 손대지 않는다. 새 스터디에서 고칠 곳은 sidebar, 공부하기 목록, 소개 페이지, 용어 사전이다. 기존 스터디의 장 번호나 파일 이름을 바꿀 때는 리다이렉트도 고친다.

## 1. config.mjs sidebar

`docs/.vuepress/config.mjs`의 `sidebar` 객체에서 마지막 스터디 블록 뒤에 추가한다. 소스 디렉토리는 `docs/_study/`(밑줄 있음)이지만 URL과 sidebar 키는 `/study/`(밑줄 없음)다. 둘을 섞으면 `missing sidebar config` 경고가 난다.

```js
'/study/{slug}/': [
  {
    text: '섹션 이름',
    collapsible: false,
    children: [
      { text: '소개', link: '/study/{slug}/' },
      { text: 'CH1. 장 제목', link: '/study/{slug}/01-xxx' },
    ],
  },
  // 섹션마다 되풀이한다
  {
    text: '부록',
    collapsible: false,
    children: [
      { text: '용어 사전', link: '/study/{slug}/appendix-glossary' },
      { text: '참고 자료', link: '/study/{slug}/appendix-references' },
    ],
  },
],
```

확인: `node --check docs/.vuepress/config.mjs`

## 2. 공부하기 목록 (study-areas.js, study-figures.js)

`/study/` 목록은 `docs/.vuepress/data/study-areas.js`의 분야와 순서대로 나온다. 알맞은 분야의 `studies`에 한 줄 더한다.

```js
{ slug: '{slug}', title: '짧은 이름', summary: '무엇을 배우는지 한 문장.', after: '{먼저 볼 스터디 slug}' },
```

- title: 카드에 크게 나온다. 소개 페이지 제목이 길면 줄여 쓴다.
- summary: 한 문장, 60자 안팎. 소개 페이지의 description을 그대로 옮기지 않는다.
- after: 소개 페이지에 선행 지식으로 적은 스터디가 있을 때만 쓴다.
- 같은 주제가 그 분야의 `planned`에 있으면 지운다.
- 분야마다 맨 앞 스터디가 넓은 자리에 놓인다. 새 스터디는 보통 끝에 더한다.
- 여기 적지 않아도 목록에서 빠지지는 않지만 "그 밖의 스터디"로 밀려난다.

그림은 `docs/.vuepress/data/study-figures.js`에 slug 이름으로 넣는다. 그 스터디가 실제로 다루는 구조를 320 x 180 자리에 선으로 그린다(CAN은 차동 파형, DB 최적화는 트리 탐색 경로). 아이콘이나 로고를 그리지 않는다. 색은 파일 머리에 적힌 클래스로만 주고, 흐름을 나타내는 선 하나에 `class="r" pathLength="100"`을 붙인다. 그림이 없으면 장 수만큼 칸을 채운 기본 그림이 나온다.

확인: 빌드한 뒤 `/study/`를 데스크톱과 휴대폰 폭, 라이트와 다크로 열어 본다.

## 3. README.md (소개 페이지)

`docs/_study/{slug}/README.md`. 머리말의 title, description, tags가 스터디 카드와 목록에 그대로 쓰인다.

```yaml
---
title: "스터디 제목"
description: "무엇을 어디까지 다루는지 한두 문장"
date: YYYY-MM-DD
tags: [태그1, 태그2]
---
```

본문은 다음 순서로 짠다. 짜임새의 예는 `docs/_study/database/README.md`다.

1. `# 제목`과 여는 문단: 무엇을, 어떤 관점으로, 누구를 위해 다루는가
2. "이 스터디를 읽는 법": 장마다 되풀이하지 않고 여기에 한 번만 쓰는 안내다. 점선 밑줄 낱말을 누르면 풀이가 뜬다는 것, (면접 질문이나 문제를 둔 스터디면) 그것을 쓰는 법, 예제를 실제로 실행한 환경
3. "학습 로드맵": 섹션의 흐름을 보여 주는 그림(`readme-roadmap`)
4. "목차": 섹션별로 장 링크와 한 줄 설명
5. "관련 글": 블로그 포스트와 다른 스터디 링크

## 4. 용어 사전

본문의 용어에 점선 밑줄이 생기고, 누르면 그 자리에 풀이가 뜬다. 처음 배우는 독자가 낱말 하나 때문에 멈추지 않게 하는 장치다. 새 스터디는 모두 만든다.

구성은 셋이다.

- 사전 데이터: `docs/.vuepress/data/glossary/{slug}.js`
- 등록: `docs/.vuepress/data/glossary/index.js`(데이터를 부른다)와 `scopes.js`(어느 스터디가 어느 사전을 쓰는지)
- 전체 목록 쪽: `docs/_study/{slug}/appendix-glossary.md`

사전 데이터는 항목 배열을 내보낸다.

```js
export default [
  {
    id: 'full-table-scan',            // 영문 소문자와 붙임표. 사전 안에서 겹치지 않게
    term: '풀 테이블 스캔',            // 사전에 보이는 이름
    full: 'Full Table Scan',          // 원어(없으면 뺀다)
    ko: '테이블 전체 읽기',            // 우리말 이름(없으면 뺀다)
    cat: 'query',                     // 분야. 부록 쪽의 구분과 맞춘다
    short: '인덱스를 쓰지 않고 테이블의 모든 행을 처음부터 끝까지 읽는 방법이다.',
    detail: '조건에 맞는 행이 많으면 인덱스보다 빠를 수도 있다.',  // 더 알아 둘 내용(없으면 뺀다)
    see: '/study/{slug}/13-index-structure',  // 가장 자세히 다루는 장
    once: 'page',                     // 어느 쪽에나 나오는 기초 용어만. 쪽마다 한 번 표시
    match: ['풀 테이블 스캔', 'Full Table Scan', '풀 스캔'],  // 본문에서 찾을 표기
  },
]
```

표시 규칙을 알아야 match를 제대로 고른다.

- 한 용어는 `##` 절마다 처음 한 번만 표시된다. `once: 'page'`이거나 cat이 `basic`이면 쪽마다 한 번이다.
- 접힌 블록(`::: details`) 안은 블록마다 따로 센다.
- 제목, 표의 머리칸, 링크, 코드 안에서는 표시하지 않는다.
- 긴 표기가 먼저 맞는다. 한글 표기는 앞 글자가 한글이면 맞지 않는다("인덱스"는 "인덱스를"에는 맞고 "클러스터드인덱스"에는 맞지 않는다). 영문 표기는 낱말 경계에서만 맞는다. 한 글자짜리 한글 표기는 뒤에 조사가 올 때만 맞는다("붐이"에는 맞고 "붐비다"에는 맞지 않는다).
- 흔한 낱말과 같은 짧은 표기를 match에 넣으면 상관없는 자리에 점선이 생긴다. 그런 표기는 빼거나 더 긴 표기만 넣는다.

등록은 두 파일이다. 나눠 둔 까닭은 크기다. 모든 쪽에 실리는 팝업은 `scopes.js`만 부르고, 사전 데이터는 독자가 용어를 가리키거나 누를 때 그 스터디의 것만 불러온다. 팝업에서 `index.js`를 부르면 사전이 통째로 모든 쪽에 실린다(사전 다섯에 845KB였다).

```js
// index.js
import {slug} from './{slug}.js'
export const glossaries = { isobus, db, {slug} }

// scopes.js
export const glossaryScopes = [
  // …
  { id: '{slug}', prefix: '_study/{slug}/', page: '/study/{slug}/appendix-glossary' },
]
const STUDY_NAMES = { /* … */ '{slug}': '스터디 이름' }
```

두 스터디가 사전 하나를 함께 쓰려면 scope를 두 줄 두고 id를 같게 한다(`db` 사전을 `database`와 `db-optimization`이 함께 쓴다). `STUDY_NAMES`에 스터디 이름을 넣으면 다른 스터디의 장으로 가는 링크에 이름이 붙는다.

전체 목록 쪽은 머리말에 `glossary: false`를 넣어 그 쪽 자체에는 점선이 생기지 않게 하고, 분야별 제목 아래에 컴포넌트를 둔다.

```markdown
## 저장 구조와 인덱스

<GlossaryList g="{slug}" cat="storage" />
```

확인: `node --check`로 두 js 파일을 보고, `lint_study.py {slug}`의 glossary 항목이 없어야 한다. 린트는 등록 여부와 see 경로가 실제 장을 가리키는지 본다.

## 5. 옛 주소 리다이렉트 (기존 스터디의 장을 옮길 때)

장을 나누거나 번호를 바꾸면 옛 주소로 들어오는 링크가 끊긴다. `docs/.vuepress/data/redirects.js`에 옛 경로와 새 경로를 적으면, 빌드할 때 옛 경로에 새 경로로 넘기는 쪽이 만들어진다.

```js
export default {
  '/study/{slug}/05-join-subquery': '/study/{slug}/05-join',
}
```

장 하나를 여럿으로 나눴으면 첫 장으로 보낸다. 새 경로에는 장 경로를 쓴다. 끝이 `/`인 소개 페이지 경로는 넘기는 쪽이 `.html`을 붙이므로 쓸 수 없다. 함께 고칠 곳이 더 있다.

- sidebar, 각 장의 prev와 next, 소개 페이지의 목차
- 다른 스터디와 포스트에서 이 스터디로 들어오는 링크: `grep -rn "/study/{slug}/" docs/_posts docs/_study --include=*.md`
- 용어 사전 항목의 see 경로

확인: 빌드한 뒤 `ls docs/.vuepress/dist/study/{slug}/`에 옛 파일 이름의 html이 생겼는지 본다.

## 빌드와 배포 확인

쓰는 도중에는 `bash .claude/skills/study-add/scripts/build_part.sh {slug}`로 그 스터디만 빌드해 본다(20초 안팎). 올리기 전에는 전체를 빌드한다.

```bash
npm run docs:build > {임시 폴더}/build.log 2>&1      # 1~3분 걸린다. 백그라운드로 돌린다
grep -i "{slug}" {임시 폴더}/build.log                # 새 스터디에 관한 경고만 본다
node .claude/skills/study-add/scripts/check_render.mjs {slug}
```

push한 뒤에는 워크플로 두 개가 차례로 돈다. 첫째가 끝나야 둘째가 시작한다.

```bash
gh run list --limit 4
# "Deploy to GitHub Pages" (master, push) 다음에 "pages build and deployment" (gh-pages)가 success여야 한다
curl -s -o /dev/null -w "%{http_code}\n" https://hobeen-kim.github.io/study/{slug}/
```

push가 거절되면 원격에 새 커밋이 있는 것이다. `git pull --rebase origin master` 뒤에 다시 push한다.

## 자주 만나는 빌드 에러

마크다운에서 생기는 에러(`<br/>`, 본문의 여는 중괄호 두 개, `<태그>` 꼴 글자)는 `chapter-format.md`의 "마크다운 함정"에 있다. 인프라 쪽 에러는 다음과 같다.

| 에러 | 원인 | 고치는 법 |
|------|------|----------|
| `missing sidebar config` (새 스터디의 쪽) | sidebar 키가 `/_study/`이거나 경로 오타 | `/study/{slug}/`로 쓴다 |
| `localStorage.getItem is not a function` | @vue/devtools-kit의 SSR 버그 | `ssr-polyfill.cjs`가 이미 막는다 |
| 배포에서만 `JavaScript heap out of memory`, exit 134 | 쪽이 늘어 GitHub Actions의 Node 힙 한도를 넘었다. 이 컴퓨터는 한도가 더 커서 로컬 빌드는 통과한다 | `package.json`의 `--max-old-space-size`를 올린다(631쪽일 때 6144로 잡았다) |

기존 포스트의 `missing sidebar config` 경고는 전부터 있던 것이라 넘어간다.
