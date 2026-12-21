# 글쓰기 규칙의 위치

이 스킬은 규칙의 사본을 두지 않는다. 사본은 낡는다. 원본을 읽는다.

- 문장과 설명 방법: `.claude/skills/study-add/references/writing-style.md`
- 표: `.claude/skills/study-add/references/tables.md`
- 장의 틀, 점검 목록, 마크다운 함정: `.claude/skills/study-add/references/chapter-format.md`
- 그림: `.claude/skills/study-add/references/diagrams.md`
- 용어 사전, 리다이렉트, 배포 확인: `.claude/skills/study-add/references/infra.md`
- 기계 점검: `python3 .claude/skills/study-add/scripts/lint_study.py {slug} --changed`
- 화면 점검: `node .claude/skills/study-add/scripts/check_render.mjs {slug}`
- 개편 뒤 빠진 사실 점검: `python3 .claude/skills/study-supplement/scripts/check_preserve.py {slug} --base {기준 커밋}`
