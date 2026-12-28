"""48장 5절: 출고 목록에는 한 줄인데 상태를 바꾸는 UPDATE는 그 뒤에 들어온 주문까지 두 행을 고친다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("48-missing-order", [
    ("a", "세션 A\n(출고 목록)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "보낼 주문을 모두 달라"),
    ret("d", "a", "20418번, 한 줄"),
    msg("b", "d", "새 주문 20419번을 넣고 커밋한다"),
    ret("d", "b", "넣었다"),
    msg("a", "d", "보낼 주문을 배송 중으로 바꾼다"),
    ret("d", "a", "두 행을 고쳤다", "orange"),
    act("a", "20418번만 싣는다"),
])
