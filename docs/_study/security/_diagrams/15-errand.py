"""사진 주소 칸에 안쪽 주소를 넣으면 서버가 대신 연다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("15-errand", [
    ("x", "공격자", "brown"),
    ("f", "방화벽", "purple"),
    ("c", "새싹농장 API", "blue"),
    ("s", "안쪽 통계 화면", "green"),
], [
    phase("직접 열면"),
    msg("x", "f", "통계 화면을 연다", "orange"),
    act("f", "바깥에서 온 접속이라 버린다", "purple"),
    phase("사진 주소 칸에 넣으면"),
    msg("x", "c", "사진 주소로 통계 화면의 주소를 적는다", "orange"),
    msg("c", "s", "그 주소를 연다", "orange"),
    ret("s", "c", "통계 화면"),
    ret("c", "x", "사진으로 저장된 통계 화면"),
])
