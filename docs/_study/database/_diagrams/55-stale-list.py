"""55장 3절: 민지가 넣은 주문이 레플리카에 닿기 전에 내 주문 목록을 읽어 빠져 보이는 순서 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("55-stale-list", [
    ("a", "민지의 화면\n(앱 서버)", "gray"),
    ("p", "프라이머리", "purple"),
    ("r", "레플리카", "purple"),
], [
    msg("a", "p", "주문 20419를 넣는다"),
    ret("p", "a", "됐다"),
    msg("a", "r", "내 주문 목록을 보여 달라", "orange"),
    ret("r", "a", "20418까지", "orange"),
    note("a", "a", "내 주문이 없다"),
    msg("p", "r", "바이너리 로그"),
    act("r", "20419를 따라 한다", "blue"),
], w=9.5)
