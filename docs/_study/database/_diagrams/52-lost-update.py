"""52장 1절: 두 주문이 재고 40판을 함께 읽고 저마다 10판이라고 적어, 60판이 팔렸는데 30판만 줄어드는 순서 (light/dark PNG)."""
from _common import msg, note, ret, sequence

sequence("52-lost-update", [
    ("a", "세션 A\n(민지네 농장의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "딸기 모종은 몇 판인가?"),
    ret("d", "a", "40판"),
    msg("b", "d", "딸기 모종은 몇 판인가?"),
    ret("d", "b", "40판"),
    msg("a", "d", "10판이라고 적고 커밋한다"),
    msg("b", "d", "10판이라고 적고 커밋한다", "orange"),
    note("a", "b", "팔린 것은 60판, 줄어든 것은 30판"),
])
