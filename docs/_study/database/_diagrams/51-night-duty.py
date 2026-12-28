"""51장 1절: 두 사람이 당직이 둘인 것을 함께 확인하고 저마다 자기를 빼서 당직이 0명이 되는 순서 (light/dark PNG)."""
from _common import msg, note, ret, sequence

sequence("51-night-duty", [
    ("a", "세션 A\n(준호의 신청)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(도윤의 신청)", "gray"),
], [
    msg("a", "d", "당직은 몇 명인가?"),
    ret("d", "a", "2명"),
    msg("b", "d", "당직은 몇 명인가?"),
    ret("d", "b", "2명"),
    msg("a", "d", "준호를 빼고 커밋한다"),
    msg("b", "d", "도윤을 빼고 커밋한다"),
    note("a", "b", "남은 당직 0명. 기다린 사람도, 오류도 없다"),
])
