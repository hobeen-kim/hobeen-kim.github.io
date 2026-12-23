"""CH54 2절 열린 80번 포트에 연결 스캔과 SYN 스캔이 주고받는 패킷 (light/dark PNG)."""
from _common import msg, note, phase, ret, sequence

sequence("54-connect-syn", [
    ("s", "스캐너", "brown"),
    ("w", "web의 80번 포트\n(열려 있다)", "blue"),
], [
    phase("연결 스캔"),
    msg("s", "w", "SYN", "orange"),
    ret("w", "s", "SYN + ACK"),
    msg("s", "w", "ACK", "orange"),
    note("s", "w", "연결이 맺어졌다. 서버 프로그램이 접속을 안다"),
    msg("s", "w", "RST + ACK", "orange"),
    phase("SYN 스캔"),
    msg("s", "w", "SYN", "orange"),
    ret("w", "s", "SYN + ACK"),
    msg("s", "w", "RST", "orange"),
    note("s", "w", "연결이 맺어지지 않았다. 서버 프로그램은 모른다"),
], w=8.4)
