# 그림 규칙 (matplotlib으로 그린 라이트, 다크 PNG 두 장)

그림은 Mermaid가 아니라 matplotlib으로 그려 PNG로 저장하고 마크다운에서 이미지로 넣는다. 테마를 바꾸면 그림도 함께 바뀌도록 light와 dark 두 장을 만든다.

## 그림에 담을 것

- 구조만 담는다. 노드 이름(괄호로 한 줄 덧붙일 수 있다), 묶음 이름, 화살표와 짧은 라벨까지다. 설명은 본문이 맡는다.
- 큰 제목, 부제, 아래쪽 요약 문장, 본문을 되풀이하는 상자 속 설명은 넣지 않는다. 절 제목과 본문이 그 일을 한다.
- 그림 속 말은 본문과 같아야 한다. 본문의 용어를 바꾸면 그림도 다시 그린다.
- 갈림길의 대답은 "예"와 "아니요"로 적는다. "아니오"가 아니다.
- 범례는 색이 실제로 정보를 가를 때만 작게 둔다.
- 크기는 내용에 맞춘다. 기본은 12×6이고 복잡하면 14×8까지 쓴다.
- 장마다 2개 이상 넣는다. 복잡한 장은 3~4개다. 시간 흐름, 구성 요소의 관계, 선택지 비교, 상태 변화를 그릴 때 효과가 크다.

## 파일과 경로

| 대상 | 경로 |
|------|------|
| 헬퍼 | `docs/_study/{slug}/_diagrams/_common.py` |
| 스크립트 | `docs/_study/{slug}/_diagrams/{장 번호}-{이름}.py` |
| 출력 | `docs/.vuepress/public/images/study-{slug}/{장 번호}-{이름}-light.png`, `-dark.png` |

헬퍼는 `bash .claude/skills/study-add/scripts/setup_study.sh {slug}`가 만든다. 이미 있으면 건드리지 않으므로, 헬퍼가 없는 옛 스터디에 그림을 추가할 때도 이 명령을 먼저 돌린다.

스크립트는 커밋한다. 그래야 값을 고칠 때 다시 그릴 수 있다.

파일 이름을 장 번호로 시작하는 까닭은 둘이다. 병렬로 쓰는 에이전트끼리 이름이 겹치지 않고, 어느 장의 그림인지 바로 보인다. 소개 페이지의 그림은 `readme-`로 시작한다.

실행: `cd docs/_study/{slug}/_diagrams && python3 {파일}.py` (60초 이내)

## 마크다운에 넣기

같은 alt로 두 줄을 연달아 쓴다. alt는 그림에 무엇이 있는지를 한 문장(100자 이내)으로 쓴다. 그림의 내용을 풀어 설명하는 일은 본문이 한다.

```md
![양쪽 단말이 후보 쌍을 점검하고 한쪽이 쓸 쌍을 지명하는 흐름](/images/study-{slug}/06-connectivity-check-light.png)
![양쪽 단말이 후보 쌍을 점검하고 한쪽이 쓸 쌍을 지명하는 흐름](/images/study-{slug}/06-connectivity-check-dark.png)
```

그림 바로 뒤 문단에서 그림을 읽는 법을 한두 문장으로 쓴다.

테마 전환은 `docs/.vuepress/styles/index.scss`가 맡는다. 다크 모드(`html[data-theme="dark"]`)에서는 `-light.png`를, 라이트 모드에서는 `-dark.png`를 숨긴다. 경로가 `/images/study-`로 시작해야 이 규칙에 걸린다. 전환이 실제로 되는지는 빌드한 뒤 `check_render.mjs`가 두 모드에서 확인한다.

## 실물 사진

커넥터나 기계처럼 실제로 어떻게 생겼는지가 중요한 것은 그림보다 사진이 낫다. 처음 배우는 사람은 말과 도식만으로 현장의 물건을 알아보지 못한다. 구조나 흐름을 보일 때는 그대로 matplotlib 그림을 쓴다.

- 다시 쓸 수 있는 라이선스(CC BY, CC BY-SA, CC0, 퍼블릭 도메인)인 것만 쓴다. [Wikimedia Commons](https://commons.wikimedia.org)에서 찾으면 라이선스와 만든 사람이 함께 나온다. 제품 홍보 사진이나 출처를 모르는 사진은 쓰지 않는다.
- 눈으로 확인하고 쓴다. 사람 얼굴이나 차량 번호가 보이는 사진은 피한다.
- 폭 560px 안팎으로 줄여 `docs/.vuepress/public/images/study-{slug}/photo-{이름}.jpg`에 둔다. 위치 같은 정보가 남지 않도록 EXIF는 넣지 않는다. 테마별로 두 장을 만들지 않는다.
- 사진 바로 아래 줄에 만든 사람, 원본 링크, 라이선스 링크, 바꾼 점을 적는다.

```md
![핀 번호를 적은 트랙터 쪽 IBBC 소켓](/images/study-isobus/photo-ibbc-tractor.jpg)

<small>사진: 만든 사람, [Wikimedia Commons](원본 주소), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ko). 크기를 줄였다.</small>
```

## 색과 글꼴

- 색은 팔레트 키로만 쓴다: `bg, text, dim, accent, edge, blue, green, brown, purple, gray, chip, orange, violet`. 색 코드를 직접 쓰면 한쪽 테마에서 깨진다.
- 한글 글꼴(AppleSDGothicNeo 등)에 없는 글리프는 네모로 나온다. 실제로 깨졌던 것은 `✕`, `✓`, `−`(U+2212 마이너스), 이모지다. ASCII(`x`, `O`, `-`)나 한글로 바꾼다.

## 골격

```python
"""CH{N} {절} {그림 이름} (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 묶음 상자: d.box(x, y, w, h, P["gray"], ec=P["accent"])
    # 노드:     d.box(...) + d.text(cx, cy, "이름\n(한 줄)", size=10)
    # 바깥 요소: P["chip"], 색 상자: P["blue"|"green"|"brown"|"purple"]
    # 화살표:   d.arrow(x1, y1, x2, y2)            # 기본 accent
    #           d.arrow(..., color=P["orange"], ls="--")  # 보조 경로, 대체 경로
    # 꺾은 길:  d.path([(x1, y1), (x2, y1), (x2, y2)])  # 화살촉은 마지막 토막에만
    # XOR:      d.xor(x, y)                      # 동그라미 안의 더하기
    # 라벨:     d.text(x, y, "라벨", size=8, color=P["dim"])


diagram("{장 번호}-{이름}", draw, w=12, h=6, ymax=48)
```

참고할 스크립트: `docs/_study/observability/_diagrams/05-core-components.py`(구조), `05-data-flow.py`(시간 흐름), `docs/_study/webrtc/_diagrams/25-architecture.py`(복잡한 구조), `readme-roadmap.py`(로드맵).

## 순서도 (시퀀스)

요청과 응답이 오가는 흐름은 `_common.py`의 `sequence()`로 그린다. 손으로 좌표를 잡으면 에이전트마다 모양이 갈리고, 라벨이 선과 겹치는 일도 대부분 여기서 나온다. 높이와 간격은 함수가 정하고, 단계마다 번호가 붙는다. 본문은 "3번에서 인가 서버가 …"처럼 그 번호로 가리킨다.

```python
from _common import sequence, msg, ret, act, note, phase

sequence("06-code-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "앱 서버\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("u", "c", "로그인 누름"),                      # 요청: 실선
    ret("c", "u", "302 /authorize로 보냄"),            # 응답: 점선
    act("a", "로그인과 동의를 확인", "purple"),          # 혼자 하는 일: 세로줄 위의 상자
    note("c", "a", "여기부터 브라우저를 거치지 않는다"),   # 번호 없는 설명
    phase("한 시간 뒤"),                               # 시간이나 장면이 바뀌는 자리
])
```

- 등장인물은 다섯까지다. 더 필요하면 그림을 나눈다. 네 명까지는 기본 폭(`w=9.5`), 다섯이면 `w=11`로 쓴다.
- 역할마다 색을 정해 스터디 전체에서 같게 쓴다. 집필 지침의 "그림의 색"에 적는다.
- 공격처럼 잘못된 흐름은 화살표에만 `"orange"`를 준다: `msg("x", "a", "훔친 코드", "orange")`
- "라벨이 칸보다 넓다"는 알림이 나오면 `\n`으로 줄을 나눈다.
- 한 그림에 열두 단계를 넘기지 않는다. 넘으면 장면이 바뀌는 자리에서 둘로 나눈다.

## 헤더와 비트의 칸

패킷의 헤더, 프레임, 권한 비트처럼 칸이 이어진 것은 `fields()`로 그린다. 한 줄이 32비트이고, 칸은 `(이름, 비트 수)`다. 셋째 값에 `"accent"`를 주면 테두리가 굵어져 본문에서 다룰 칸이 드러난다. 칸의 합이 맞지 않거나 이름이 칸보다 넓으면 알려 준다.

```python
from _common import fields

fields("43-ipv4-header", [
    [("버전", 4), ("헤더\n길이", 4), ("서비스 종류", 8), ("전체 길이", 16)],
    [("식별자", 16, "accent"), ("플래그", 3, "accent"), ("조각 위치", 13, "accent")],
    [("TTL", 8), ("프로토콜", 8), ("헤더 체크섬", 16)],
    [("출발지 주소", 32)],
    [("목적지 주소", 32)],
], side=["0", "4", "8", "12", "16"])          # 왼쪽에 적을 바이트 위치. 없어도 된다
```

- 여러 줄에 걸친 칸(IPv6 주소)은 `tall={2: 2}`로 그 줄의 높이를 키운다. 위쪽 눈금은 `marks=(0, 4, 12, 31)`로 고른다.
- 바이트로 세는 프레임은 `bits=`에 전체 폭을 주고 `ruler=False`로 눈금을 끈다. 폭은 보기 좋게 정하고 실제 크기는 이름에 적는다(`"데이터\n46~1500바이트"`).

## 눈으로 확인

그린 뒤 Read 도구로 light와 dark PNG를 둘 다 열어 본다. 자주 나오는 문제와 고치는 법은 다음과 같다.

| 증상 | 고치는 법 |
|------|----------|
| 라벨이 화살표나 선과 겹친다 | 라벨의 y를 1~2 띄우거나 화살표 시작점을 옮긴다 |
| 글자가 상자 밖으로 넘치거나 잘린다 | 상자 폭을 키우거나 `\n`으로 줄을 나눈다 |
| 점선이 상자를 뚫고 지나간다 | 화살표 두 개로 꺾어 돌아가게 한다 |
| 다크에서 글자가 안 보인다 | 색 상자 위 글자는 `text` 색, `dim`은 배경 위 라벨에만 |
| 네모 글리프 | 위 "색과 글꼴" |
