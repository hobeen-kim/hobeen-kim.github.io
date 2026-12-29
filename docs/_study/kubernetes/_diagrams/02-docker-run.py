"""02장 2절: docker run 한 줄이 지나가는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("02-docker-run", [
    ("c", "docker 명령", "gray"),
    ("e", "도커 엔진", "blue"),
    ("h", "도커 허브\n(레지스트리)", "brown"),
], [
    msg("c", "e", "nginx:1.29-alpine을 띄워 달라"),
    act("e", "이미지가 있는지 찾는다: 없음", "blue"),
    msg("e", "h", "nginx:1.29-alpine을 달라"),
    ret("h", "e", "이미지"),
    act("e", "이미지로 컨테이너를 만든다", "blue"),
    act("e", "이미지에 적힌 명령을 실행한다", "blue"),
    ret("e", "c", "컨테이너의 ID"),
])
