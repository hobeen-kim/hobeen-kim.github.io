"""50장 5절: 첫 주문인지 확인하는 두 사람이 같은 틈에 갭 락을 걸고, 서로의 갭 락 때문에 넣지 못하는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("50-first-order", [
    ("a", "세션 A\n(첫째 사람의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(둘째 사람의 주문)", "gray"),
], [
    msg("a", "d", "들꽃마을의 주문이 있나?\n(FOR UPDATE)"),
    ret("d", "a", "없다. 틈에 갭 락"),
    msg("b", "d", "들꽃마을의 주문이 있나?\n(FOR UPDATE)"),
    ret("d", "b", "없다. 같은 틈에 갭 락"),
    msg("a", "d", "INSERT"),
    act("d", "B의 갭 락 때문에 A가 기다린다", "blue"),
    msg("b", "d", "INSERT"),
    act("d", "A의 갭 락 때문에 B도 기다린다", "blue"),
    ret("d", "b", "ERROR 1213", "orange"),
    ret("d", "a", "넣었다"),
])
