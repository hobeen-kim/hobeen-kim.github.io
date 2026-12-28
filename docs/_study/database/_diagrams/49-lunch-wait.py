"""49장 1절: 준호가 커밋하지 않은 행을 읽는 조회는 지나가고, 고치려는 주문은 50초를 기다리다 오류를 받는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("49-lunch-wait", [
    ("a", "세션 A\n(준호의 창)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "토마토 모종의 재고를\n460으로 고친다"),
    act("d", "토마토 모종의 행에 락을 건다", "blue"),
    msg("b", "d", "재고가 몇 판인지 읽는다"),
    ret("d", "b", "480 (바로 답한다)"),
    msg("b", "d", "재고에서 50판을 뺀다"),
    act("d", "락이 걸려 있어 기다리게 한다", "blue"),
    phase("50초 뒤"),
    ret("d", "b", "ERROR 1205", "orange"),
])
