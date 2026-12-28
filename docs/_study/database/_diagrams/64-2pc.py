"""64장 2절: 코디네이터가 주문 DB와 적립금 DB를 준비시키고 함께 확정하는 2단계 커밋 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("64-2pc", [
    ("o", "주문 DB\n(참여자)", "purple"),
    ("c", "주문을 받은 앱\n(코디네이터)", "gray"),
    ("p", "적립금 DB\n(참여자)", "purple"),
], [
    phase("첫 단계: 준비"),
    msg("c", "o", "커밋할 수 있나?"),
    msg("c", "p", "커밋할 수 있나?"),
    act("o", "로그에 적고 락을 쥔다", "brown"),
    act("p", "로그에 적고 락을 쥔다", "brown"),
    ret("o", "c", "된다"),
    ret("p", "c", "된다"),
    note("o", "p", "여기서 가운데가 멈추면 두 DB는 락을 쥔 채 기다린다"),
    phase("둘째 단계: 확정"),
    act("c", "결정을 로그에 적는다", "brown"),
    msg("c", "o", "커밋하라"),
    msg("c", "p", "커밋하라"),
], w=8.6)
