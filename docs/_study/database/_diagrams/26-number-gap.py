"""26장 3절: 되돌린 트랜잭션이 받아 간 번호가 구멍으로 남는 과정 (light/dark PNG)."""
from _common import act, msg, sequence

sequence("26-number-gap", [
    ("a", "세션 A\n(소라의 시험)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(준호의 변경)", "gray"),
], [
    msg("a", "d", "모종 네 행의 값을 올린다"),
    act("d", "기록에 1, 2, 3, 4번을 매긴다", "blue"),
    msg("b", "d", "모종삽의 값을 올린다"),
    act("d", "기록에 5번을 매긴다", "blue"),
    msg("b", "d", "COMMIT"),
    msg("a", "d", "ROLLBACK"),
    act("d", "1~4번 기록은 사라지고 5번만 남는다", "blue"),
])
