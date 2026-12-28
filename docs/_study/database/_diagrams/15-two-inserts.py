"""15장 4절: 두 세션이 먼저 찾아보고 넣을 때, 둘 다 없다는 답을 받고 한쪽이 오류를 만나는 순서 (light/dark PNG)."""
from _common import msg, ret, sequence

sequence("15-two-inserts", [
    ("a", "세션 A\n(준호의 화면)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(다른 직원의 화면)", "gray"),
], [
    msg("a", "d", "오늘 고추 모종의 기록이 있나?"),
    ret("d", "a", "없다"),
    msg("b", "d", "오늘 고추 모종의 기록이 있나?"),
    ret("d", "b", "없다"),
    msg("a", "d", "INSERT"),
    ret("d", "a", "넣었다"),
    msg("b", "d", "INSERT", "orange"),
    ret("d", "b", "ERROR 1062: 이미 있다", "orange"),
])
