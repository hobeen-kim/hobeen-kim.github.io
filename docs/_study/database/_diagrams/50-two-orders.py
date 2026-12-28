"""50장 1절: 두 주문이 상품 둘을 반대 순서로 고치다가 서로의 락을 기다리고, 한쪽이 1213 오류로 되돌아가는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("50-two-orders", [
    ("a", "세션 A\n(민지네 농장의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "토마토 모종 100판을 뺀다"),
    msg("b", "d", "퇴비 10포를 뺀다"),
    msg("a", "d", "퇴비 5포를 뺀다"),
    act("d", "퇴비의 락은 B에게 있다: A가 기다린다", "blue"),
    msg("b", "d", "토마토 모종 50판을 뺀다"),
    act("d", "토마토 모종의 락은 A에게 있다: B도 기다린다", "blue"),
    ret("d", "b", "ERROR 1213 (모두 되돌린다)", "orange"),
    ret("d", "a", "퇴비 5포를 뺐다"),
])
