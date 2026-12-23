"""CH72 2절 로그인한 브라우저가 공격자의 사이트 때문에 요청을 보내는 흐름 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("72-csrf-flow", [
    ("x", "공격자의 사이트", "brown"),
    ("b", "민지의 브라우저", "gray"),
    ("w", "주문 사이트 web", "blue"),
], [
    msg("b", "w", "로그인"),
    ret("w", "b", "세션 쿠키"),
    phase("로그인한 채로 다른 사이트를 연다"),
    msg("b", "x", "경품 행사 화면을 연다"),
    ret("x", "b", "저절로 보내지는 양식", "orange"),
    msg("b", "w", "배송지 변경 요청\n(쿠키가 따라붙는다)", "orange"),
    act("w", "쿠키만 보면\n민지가 맞다", "blue"),
    note("b", "w", "토큰을 확인했다면 여기서 거절한다"),
], w=9.5)
