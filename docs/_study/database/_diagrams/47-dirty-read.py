"""47장 2절: 준호가 커밋하지 않은 재고를 햇살농협의 주문 화면이 읽고, 준호는 롤백한다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("47-dirty-read", [
    ("a", "세션 A\n(햇살농협의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(준호의 재고 고치기)", "gray"),
], [
    msg("b", "d", "딸기 모종에 2,000판을 더한다\n(커밋 전)"),
    msg("a", "d", "딸기 모종이 몇 판 남았나?"),
    ret("d", "a", "2,040판", "orange"),
    msg("b", "d", "ROLLBACK"),
    act("d", "다시 40판", "blue"),
    act("a", "300판 주문을 받는다"),
])
