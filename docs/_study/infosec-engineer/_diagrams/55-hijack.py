"""CH55 4절 TCP 세션 하이재킹: 서버 쪽 연결만 새 순서 번호로 갈아 끼운다 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("55-hijack", [
    ("j", "소라의 PC", "gray"),
    ("x", "공격자", "brown"),
    ("s", "스위치 SW1\n(텔넷)", "blue"),
], [
    msg("j", "s", "연결을 맺었다. 다음에 보낼 번호는 5001"),
    act("x", "오가는 번호를 읽는다", "brown"),
    msg("x", "s", "RST (소라인 척)", "orange"),
    msg("x", "s", "SYN, 번호 80000\n(소라인 척)", "orange"),
    ret("s", "x", "SYN + ACK"),
    msg("x", "s", "ACK", "orange"),
    note("j", "s", "소라는 5001을 보내고, 스위치는 80001을 기다린다"),
    msg("j", "s", "5001번부터 보낸다"),
    ret("s", "j", "ACK: 80001을 달라"),
    ret("j", "s", "ACK: 내 다음 번호는 5001이다"),
    note("j", "s", "8번과 9번이 되풀이된다: ACK 폭풍"),
], w=9.5)
