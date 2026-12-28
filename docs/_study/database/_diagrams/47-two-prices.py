"""47장 3절: 한 주문의 트랜잭션이 값을 두 번 읽는 사이에 준호가 값을 올리고 커밋한다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("47-two-prices", [
    ("a", "세션 A\n(초록영농조합의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(준호의 값 고치기)", "gray"),
], [
    msg("a", "d", "토마토 모종이 얼마인가?"),
    ret("d", "a", "1,200원"),
    act("a", "100판, 12만 원 결제"),
    msg("b", "d", "1,300원으로 고치고 커밋한다"),
    ret("d", "b", "고쳤다"),
    msg("a", "d", "토마토 모종이 얼마인가?"),
    ret("d", "a", "1,300원", "orange"),
    act("a", "주문서에 13만 원을 적는다"),
])
