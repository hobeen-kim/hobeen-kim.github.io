"""CH27 1절 SameSite=Lax 쿠키가 실리는 요청과 빠지는 요청 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("27-cookie-samesite", [
    ("s", "주문 사이트", "blue"),
    ("b", "민지의 브라우저", "gray"),
    ("x", "공격자의 페이지", "brown"),
], [
    msg("b", "s", "로그인"),
    ret("s", "b", "Set-Cookie: __Host-sid=…\nSameSite=Lax"),
    msg("b", "s", "주문 내역 보기\n(쿠키 실림)"),
    phase("로그인해 둔 채로 다른 페이지를 연다"),
    ret("x", "b", "숨은 폼이 든 페이지", "orange"),
    msg("b", "s", "폼이 보낸 POST\n(쿠키 빠짐)", "orange"),
    act("s", "누구인지 모르는 요청이라 거절", "blue"),
], w=9.5)
