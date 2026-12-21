---
name: study-add
description: hobeen-kim.github.io VuePress 블로그에 여러 장짜리 새 스터디(공부하기) 시리즈를 추가하는 워크플로우. 목차 설계와 리뷰, 사실 조사, 공용 집필 지침, 서브에이전트 병렬 집필, 라이트와 다크 그림, 용어 사전 팝업, 린트와 화면 점검, 독자 테스트, 빌드와 배포 확인까지 한다. 사용자가 "스터디 추가", "새 스터디", "공부하기 추가", "OO 스터디 만들어줘", "OO 공부해서 블로그에 정리해줘", "OO 학습 시리즈", "/study-add OO"처럼 한 주제를 여러 장으로 정리해 블로그에 올리려 할 때는 반드시 이 스킬을 쓴다. 이미 있는 스터디를 고치거나 보충하거나 다시 쓰는 일은 study-supplement, 글 하나는 post-create, 짧은 기록은 log-create가 맡는다.
---

# 블로그 스터디 추가

`docs/_study/{slug}/`에 소개 페이지와 장 여러 개와 부록을 만들고, 그림, 용어 사전, sidebar, knowledge-graph를 붙여 배포까지 끝낸다. 수십 개 장을 서브에이전트가 나눠 쓰므로, 이 스킬의 대부분은 나눠 쓴 글을 한 사람이 쓴 책처럼 정확하고 한결같고 읽히게 만드는 장치다.

## 왜 이렇게 하나

- 읽히지 않으면 소용없다. 이 스터디는 사용자가 직접 읽고 공부하려고 만든다. 첫 스터디는 빌드와 린트를 모두 통과했지만 1장에서 "이게 무슨 뜻이냐"는 질문이 나왔고, 그 뒤 두 스터디를 처음부터 다시 썼다. 그래서 독자의 기본값은 처음 배우는 사람이고, 글쓰기 규칙(`references/writing-style.md`, `references/tables.md`)을 형식 규칙만큼 무겁게 본다.
- 정확해야 오래 쓴다. 낡은 한도, 가격, API 하나가 전체의 믿음을 깎는다. 빨리 바뀌는 사실은 쓰기 전에 공식 출처로 조사해 파일로 고정하고, 실행할 수 있는 예제는 실제로 돌려 본 결과만 싣는다. 확인하지 못한 것은 본문에 "확인 필요"로 남긴다.
- 나눠 쓰면 어긋난다. 에이전트는 자기 장만 본다. 재연결 주기가 장마다 40분, 50분, 55분으로 다르게 나온 적이 있다. 공용 집필 지침(용어 표기, 공유 결정)으로 미리 막고, 다 쓴 뒤 일관성 검증으로 잡는다.
- 기계가 잡을 수 있는 것은 기계에 맡긴다. `scripts/lint_study.py`가 금지 표기, 링크, 그림, 문체 밀도, 표 모양을 보고, `scripts/check_render.mjs`가 빌드한 화면을 휴대폰 폭과 다크 모드로 본다.
- 작업 기록은 저장소에 남긴다. 집필 지침, 사실 파일, 에이전트 보고는 `.claude/study/{slug}/`에 둔다. 임시 폴더에 두었던 두 스터디의 지침과 보고는 며칠 뒤 통째로 지워졌다.
- 사용자의 시간을 아낀다. 합리적인 기본값이 있으면 묻지 않고 정한 뒤 한 줄로 알린다. 진행 보고는 짧게 한다.

## 다 됐다는 기준

- `lint_study.py {slug}`(`--pending` 없이)가 ERROR 0이고, WARN은 하나씩 보고 의도한 것만 남았다
- `npm run docs:build`가 성공하고 빌드 로그에 `{slug}` 관련 경고가 없다
- `check_render.mjs {slug}`가 그림 전환, 남은 표기, 콘솔 에러에서 문제없고, 접히는 표를 보고 고쳤다
- 장이 `references/chapter-format.md`의 점검 목록을 지킨다
- 전체를 하나의 설계로 엮는 마지막 장, 용어 사전(팝업 등록 포함), 참고 자료가 있다
- sidebar와 knowledge-graph에 등록했고 소개 페이지에 읽는 법과 로드맵이 있다
- 커밋하고 push한 뒤 배포 워크플로 두 개가 성공했고 실제 주소가 열린다
- 띄운 에이전트, 컨테이너, 서버를 정리했다
- 최종 보고에 "확인하지 못한 사실" 목록이 있다

## 0단계: 맥락 파악

1. 지금 있는 스터디: `ls docs/_study/`. 겹치거나 이어지는 스터디가 있는지 본다. 목록을 이 문서에 적어 두지 않는 까닭은 금방 낡기 때문이다.
2. 교차 링크 후보: `grep -rli "<키워드>" docs/_posts docs/_study | head`. 관련 포스트의 주소는 `/posts/{카테고리}/{파일명}`이다.
3. 사용자 맥락: 전역 CLAUDE.md와 메모리에서 직무와 관심사를 읽어 예시 상황을 정한다(예: 디바이스 백엔드라면 농기계와 로봇).
4. 이미 있는 스터디를 고치는 요청이면 이 스킬이 아니라 `study-supplement`로 간다.

## 1단계: 범위와 목차

범위는 추론으로 정한다. 인자, 대화, 사용자 맥락으로 주제와 깊이의 기본값을 정하고 한 줄로 알린다. 주제 자체가 모호해 방향이 갈릴 때("클라우드"처럼)만 묻는다. slug는 영문 소문자와 붙임표로 짓는다.

독자는 처음 배우는 사람으로 둔다. 사용자가 다른 독자를 말했을 때만 바꾼다.

목차를 짜는 원칙:

- 아래에서 위로 쌓는다. 어떤 개념도 정의되기 전에 쓰이지 않게 한다. 순서가 뒤집힌 장은 자리를 바꾸거나 개념을 앞 장으로 옮긴다.
- 장마다 4~7절, 관련 장 3~7개를 섹션으로 묶는다.
- 흐름은 원리, 내부 구조, 운영, (있으면) 제품과 서비스, 전체를 엮는 마지막 장, 부록 순이다.
- 마지막 장은 스터디 전체를 실제 설계 하나로 엮는다. 흩어진 지식을 한 그림으로 묶는 자리다.
- 장을 작게 잡는다. 장마다 학습 목표를 미리 적어 보고 5개를 넘으면 둘로 나눈다. 다 쓴 장이 700줄을 넘는 것보다 목차에서 나누는 편이 싸다. 한 스터디를 다시 쓸 때 22장이 57장이 됐다.
- 면접에 나올 만한 주제이거나 사용자가 요청하면 장마다 면접 질문을 둔다(`references/chapter-format.md`).

목차 초안을 `.claude/study/{slug}/toc.md`에 쓰고 리뷰를 받는다(`references/agent-prompts.md` A). 타당한 지적만 반영하고 무엇을 반영했는지 한두 줄로 알린다.

모델의 기억이 낡았을 수 있는 사실(한도, 가격, 표준 상태, 버전, 서비스 종료)이 핵심이면 같은 턴에 사실 조사 에이전트를 띄운다(템플릿 B). 결과인 `.claude/study/{slug}/facts.md`가 집필의 1차 근거다.

## 2단계: 인프라와 집필 지침

1. 디렉토리와 헬퍼: `bash .claude/skills/study-add/scripts/setup_study.sh {slug}`. 작업 폴더 `.claude/study/{slug}/`도 함께 만든다.
2. 집필 지침: `references/writing-guide-template.md`의 틀로 `.claude/study/{slug}/guide.md`를 채운다. 확정 목차, 절마다 들어갈 내용, 용어 표기, 공유 결정이 들어간다. 모든 에이전트가 이 파일 하나를 규칙의 원천으로 쓴다.
3. 검증 환경: 실행해 볼 예제가 있는 주제면 환경을 하나 띄우고 접속 방법을 지침에 적는다. 에이전트마다 따로 띄우지 않게 한다. 컨테이너는 죽었을 때 다시 뜨도록 띄우고(`--restart unless-stopped`), 한글이 깨지지 않는지 먼저 확인한다.
4. 인프라 에이전트 하나(템플릿 C): sidebar, knowledge-graph, 소개 페이지와 로드맵. 상세는 `references/infra.md`. 본문 집필과 함께 돌린다.

## 3단계: 병렬 집필

- 묶음: 관련 장 두세 개를 에이전트 하나가 쓴다(템플릿 D). 사실 파일이 필요 없는 장부터 먼저 띄우고, 필요한 장은 사실 조사가 끝난 뒤 띄운다.
- 한 번에 띄우는 수: 에이전트에 이름을 붙이지 않고, 한 번에 열 개 안팎으로 나눠 띄운다. 이름 있는 에이전트가 창을 하나씩 차지하는 환경에서 수십 개를 띄우다 창 한계에 걸려 실패한 적이 있다.
- 파일 소유 경계: 각 에이전트는 맡은 장의 .md와 그 장 번호로 시작하는 그림만 만든다. 커밋과 빌드는 오케스트레이터만 한다. 같은 파일을 둘이 만지면 한쪽이 덮어써진다.
- 모델: 집필과 검증은 opus, 인프라와 참고 자료 같은 기계적인 일은 sonnet이다(이유는 `references/agent-prompts.md`의 공통 원칙).
- 보고: 에이전트는 `.claude/study/{slug}/reports/`에 보고 파일을 남긴다. 끝났다는 알림마다 사용자에게는 한두 줄만 알린다(끝난 장, 특이한 점).
- 기다리기: 서브에이전트가 끝나면 알림이 깨워 주므로 상태를 되풀이해 묻지 않는다. 안전망으로 예약 깨우기를 걸었다면 작업이 끝나는 즉시 푼다.
- 첫 묶음이 돌아오면 바로 한 장을 직접 읽는다. 문체가 `writing-style.md`에서 벗어났으면 나머지 묶음을 띄우기 전에 지침을 고친다. 스물다섯 장을 다 쓴 뒤에 고치는 것보다 훨씬 싸다.

## 4단계: 검증

모든 장이 끝나면 순서대로 한다.

1. 기계 린트: `python3 .claude/skills/study-add/scripts/lint_study.py {slug} --pending`. ERROR를 0으로 만들고 WARN을 종류별로 본다. 아직 부록이 없으므로 `--pending`이 부록을 가리키는 링크를 WARN으로 낮춰 준다.
2. 첫 빌드: `npm run docs:build > {임시 폴더}/build.log 2>&1`. 30초쯤 걸린다. 빌드 에러를 일찍 잡는다.
3. 화면 점검: `node .claude/skills/study-add/scripts/check_render.mjs {slug} --shots {임시 폴더}/shots`. 휴대폰 폭에서 접히는 표, 다크 모드 그림 전환, 그대로 남은 표기를 본다. 저장된 그림을 직접 열어 본다. 쪽이 많아 60초를 넘기면 `--pages`로 나눈다.
4. 검증 에이전트 셋을 같은 턴에 띄운다. 장을 고치는 일은 한 번에 하나만 한다.
   - 일관성과 사실 검증(템플릿 E, 장을 고친다): 장 사이의 수치, 권고, 용어 불일치와 사실 파일 대조
   - 독자 테스트(템플릿 F, 읽기만 한다): 처음 배우는 사람의 눈으로 모든 장의 첫 두 절과 표본 장 전체를 읽는다. 지적 사항은 E가 끝난 뒤에 고친다
   - 용어 사전과 참고 자료(템플릿 G): 사전 데이터, 등록, 부록 두 쪽
5. 마무리: `lint_study.py {slug}`(`--pending` 없이), 다시 빌드, `check_render.mjs` 한 번 더, 대표 그림 두 장(소개 페이지 로드맵, 가장 복잡한 그림)을 직접 열어 본다. 사전 표시가 한 문단에 몰려 있지 않은지 한 쪽을 본다.

## 5단계: 배포

```bash
git add docs/_study/{slug} docs/.vuepress/public/images/study-{slug} \
        docs/.vuepress/config.mjs docs/.vuepress/data/knowledge-graph.js \
        docs/.vuepress/data/glossary .claude/study/{slug} \
        docs/.vuepress/public/sitemap.xml
git commit -F - <<'EOF'
feat: {스터디 이름} 스터디 추가

{한 문단 요약}

- {섹션별 구성 요약 3~6줄}
- 그림 N종(light/dark), 용어 사전 N개, sidebar와 knowledge-graph 등록

{세션 attribution 줄}
EOF
git push origin master
```

경로를 하나씩 적어 올린다. `git add docs/_study/`처럼 넓게 잡으면 다른 작업이 딸려 간다. `sitemap.xml`은 빌드가 고치므로 함께 올린다. 이 스킬을 부른 것이 배포까지 맡긴 것이므로 push 전에 다시 묻지 않는다.

배포 확인은 `references/infra.md`의 "빌드와 배포 확인"을 따른다. 워크플로 두 개("Deploy to GitHub Pages", 이어서 "pages build and deployment")가 성공하고 실제 주소가 200으로 열려야 끝이다.

## 6단계: 정리

- 끝난 서브에이전트를 닫는다. 남겨 두면 다음 작업에서 창이 모자란다.
- 검증용 컨테이너, 임시 서버, 헤드리스 브라우저를 끈다. 내려받은 이미지를 지울지는 사용자에게 묻는다.
- 걸어 둔 예약 깨우기를 푼다.
- 에이전트 보고의 "확인하지 못한 사실"을 `.claude/study/{slug}/unverified.md`로 모은다.

## 7단계: 최종 보고

- 구성: 섹션, 장 범위, 내용
- 묻지 않고 정한 기본값과 판단(범위, 리뷰에서 반영한 것, 권고의 결론)
- 검증 결과: 린트, 빌드, 화면 점검, 배포
- 확인하지 못한 사실 목록. 사용자가 실무에 쓰기 전에 직접 확인할 것들이다. 파일 위치(`.claude/study/{slug}/unverified.md`)도 알린다

## 중단됐다가 이어 할 때

장 파일과 작업 폴더가 모두 저장소에 있다. `ls docs/_study/{slug}/`, `ls .claude/study/{slug}/reports/`, `lint_study.py {slug} --pending`으로 어디까지 했는지 되살린다. 집필 지침을 다시 읽고 남은 장만 이어 쓴다.

## 참고 파일

| 파일 | 언제 읽나 |
|------|----------|
| `references/writing-style.md` | 문장, 설명 방법, 고쳐 쓴 예. 지침을 만들 때와 집필 에이전트가 읽는다 |
| `references/tables.md` | 표를 쓸 때와 쓰지 않을 때, 표의 모양 |
| `references/chapter-format.md` | 장의 틀, 점검 목록, 면접 질문 형식, 마크다운 함정 |
| `references/diagrams.md` | 그림의 내용, 경로, 글꼴 함정, 눈으로 확인하는 법 |
| `references/writing-guide-template.md` | 2단계에서 집필 지침을 만들 때 |
| `references/agent-prompts.md` | 단계별 서브에이전트 프롬프트(A 목차 리뷰부터 G 용어 사전까지)와 보고 파일 형식 |
| `references/infra.md` | sidebar, knowledge-graph, 소개 페이지, 용어 사전, 리다이렉트, 배포 확인 |

| 스크립트 | 하는 일 |
|----------|--------|
| `scripts/setup_study.sh {slug}` | 디렉토리, 그림 헬퍼, 작업 폴더를 만든다 |
| `scripts/lint_study.py {slug}` | 기계 점검. `--pending`(집필 중), `--changed`(바뀐 줄만), `--only`(파일 지정), `--all`(전체 스터디) |
| `scripts/check_render.mjs {slug}` | 빌드한 화면을 휴대폰 폭과 다크 모드로 점검한다 |
| `scripts/kg_spot.py X Y --suggest` | knowledge-graph 좌표가 겹치는지 보고 빈자리를 고른다 |

손대지 않아도 되는 기존 인프라는 `docs/.vuepress/utils/studies.js`(스터디 카드), `components/StudyList.vue`와 `StudyCard.vue`, `components/GlossaryPopover.vue`와 `GlossaryList.vue`, `plugins/markdown-glossary.js`, `styles/index.scss`(그림 테마 전환)다. 문제가 생겼을 때만 본다.
