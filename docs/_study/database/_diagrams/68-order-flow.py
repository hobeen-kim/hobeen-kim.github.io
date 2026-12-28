"""68장 4절: 결제를 사이에 두고 트랜잭션 둘로 나눈 주문 한 건 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("68-order-flow", [
    ("m", "민지네 농장", "gray"),
    ("a", "앱 서버", "gray"),
    ("d", "데이터베이스", "purple"),
    ("c", "카드 회사", "chip"),
], [
    msg("m", "a", "주문\n(멱등 키)"),
    msg("a", "d", "첫째 트랜잭션"),
    act("d", "재고 -30, 적립금 -5,000\n주문은 pending", "purple"),
    ret("d", "a", "커밋"),
    note("a", "c", "연결을 돌려주고 기다린다"),
    msg("a", "c", "70,000원 결제(같은 멱등 키)"),
    ret("c", "a", "승인"),
    msg("a", "d", "둘째 트랜잭션"),
    act("d", "pending이면 paid로\n결제 기록, 보낼 소식", "purple"),
    ret("d", "a", "커밋"),
    ret("a", "m", "주문 완료"),
], w=10)
