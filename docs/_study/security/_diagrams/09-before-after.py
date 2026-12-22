"""같은 요청이 조회 조건을 고치기 전과 뒤에 어떻게 달라지나 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("09-before-after", [
    ("j", "준호의 앱", "gray"),
    ("a", "새싹농장 API", "blue"),
    ("d", "데이터베이스", "green"),
], [
    phase("고치기 전"),
    msg("j", "a", "101번 기록 주세요 (준호의 토큰)", "orange"),
    msg("a", "d", "번호가 101인 기록"),
    ret("d", "a", "민지의 기록"),
    ret("a", "j", "200 민지의 기록", "orange"),
    phase("고친 뒤"),
    msg("j", "a", "101번 기록 주세요 (준호의 토큰)", "orange"),
    msg("a", "d", "번호가 101이고\n준호가 볼 수 있는 기록"),
    ret("d", "a", "없음"),
    ret("a", "j", "404"),
], w=9.2)
