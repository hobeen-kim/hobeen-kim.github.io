"""47장 1절: 건수를 세는 쿼리와 목록을 읽는 쿼리 사이에 새 주문이 끼어든다 (light/dark PNG)."""
from _common import msg, ret, sequence

sequence("47-two-queries", [
    ("a", "세션 A\n(출고 목록)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "보낼 주문이 몇 건인가?"),
    ret("d", "a", "1건"),
    msg("b", "d", "새 주문 20419번을 넣는다"),
    ret("d", "b", "넣었다"),
    msg("a", "d", "보낼 주문을 모두 달라"),
    ret("d", "a", "20418번과 20419번, 두 줄", "orange"),
])
