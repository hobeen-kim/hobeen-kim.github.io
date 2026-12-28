"""44장 4절: 목록을 한 번 읽고 회원 이름을 주문마다 되묻는 N+1과, JOIN으로 한 번에 묻는 흐름 (light/dark PNG)."""
from _common import msg, note, phase, ret, sequence

sequence("44-n-plus-one", [
    ("a", "앱", "gray"),
    ("d", "데이터베이스", "purple"),
], [
    msg("a", "d", "최근 주문 스무 건"),
    ret("d", "a", "20행"),
    msg("a", "d", "98270번 회원의 이름", "orange"),
    ret("d", "a", "1행"),
    msg("a", "d", "78043번 회원의 이름", "orange"),
    ret("d", "a", "1행"),
    note("a", "d", "스무 번째 회원까지 되풀이한다"),
    phase("JOIN으로 고치면"),
    msg("a", "d", "최근 주문 스무 건과 회원의 이름"),
    ret("d", "a", "20행"),
], w=8.2)
