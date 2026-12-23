"""CH60 2절 상태 기반 검사: 나간 요청의 답은 들이고 짝이 없는 ACK은 버린다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("60-stateful", [
    ("p", "소라의 PC", "gray"),
    ("f", "방화벽\n(상태 기반)", "chip"),
    ("w", "바깥 웹 서버", "blue"),
    ("x", "공격자", "brown"),
], [
    msg("p", "f", "연결 요청 (SYN)"),
    act("f", "규칙이 허락한다\n연결 표에 적는다", "green"),
    msg("f", "w", "연결 요청 (SYN)"),
    ret("w", "f", "응답 (SYN+ACK)"),
    act("f", "연결 표에 있다", "green"),
    ret("f", "p", "응답 (SYN+ACK)"),
    phase("맺은 적 없는 연결의 패킷이 올 때"),
    msg("x", "f", "ACK만 켠 패킷", "orange"),
    act("f", "연결 표에 없다, 버린다", "brown"),
], w=10.4)
