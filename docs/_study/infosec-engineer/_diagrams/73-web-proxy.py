"""CH73 5절 웹 프록시로 내 서비스를 점검하는 흐름 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("73-web-proxy", [
    ("b", "점검자의\n브라우저", "gray"),
    ("p", "웹 프록시\n(점검자의 PC)", "purple"),
    ("s", "시험 서버", "blue"),
], [
    msg("b", "p", "수량 100, 가격 1200"),
    act("p", "요청을 붙잡아 가격을 12로 고친다", "purple"),
    msg("p", "s", "수량 100, 가격 12", "orange"),
    act("s", "받은 가격으로 합계를 낸다", "blue"),
    ret("s", "p", "주문 완료, 합계 1,200원"),
    ret("p", "b", "그대로 전달"),
], w=9.5)
