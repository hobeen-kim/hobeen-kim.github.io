"""CH76 5절 DNS 싱크홀: 명령 제어 서버의 이름에 안쪽 서버의 주소를 답한다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("76-sinkhole", [
    ("p", "감염된 PC\n(192.168.30.24)", "gray"),
    ("n", "ns\n(싱크홀 목록)", "blue"),
    ("l", "log\n(192.168.20.30)", "blue"),
    ("c", "공격자의\n명령 제어 서버", "brown"),
], [
    msg("p", "n", "cdn-update.example의\n주소는?"),
    act("n", "목록에 있는 이름이다", "blue"),
    ret("n", "p", "192.168.20.30"),
    msg("p", "l", "명령을 달라"),
    act("l", "누가 접속했는지 적는다", "green"),
    act("c", "연락을 받지 못한다", "brown"),
], w=10.5)
