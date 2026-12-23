"""CH70 5절 프록시가 X-Forwarded-For 뒤에 자기가 본 주소를 덧붙이는 흐름 (light/dark PNG)."""
from _common import act, msg, sequence

sequence("70-xff", [
    ("a", "공격자\n198.51.100.23", "brown"),
    ("p", "리버스 프록시\n(앞의 Apache)", "blue"),
    ("b", "뒤의 서버\n(WAS 자리)", "blue"),
], [
    msg("a", "p", "X-Forwarded-For:\n192.168.30.11 (꾸민 값)", "orange"),
    act("p", "자기가 본 주소를\n오른쪽에 덧붙인다"),
    msg("p", "b", "X-Forwarded-For:\n192.168.30.11, 198.51.100.23"),
    act("b", "오른쪽 끝만 믿는다", "green"),
], w=9.5)
