"""CH26 3절 세션 한 건이 DB에 생기고, 고쳐지고, 지워지기까지 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("26-session-life", [
    ("u", "새싹농장 앱\n(준호)", "blue"),
    ("k", "Keycloak", "purple"),
    ("d", "데이터베이스", "chip"),
], [
    msg("u", "k", "아이디와 비밀번호"),
    msg("k", "d", "두 줄을 넣는다\n(사용자 세션, 클라이언트 세션)"),
    ret("k", "u", "액세스 토큰(5분)과 리프레시 토큰"),
    phase("앱을 쓰는 동안 5분마다"),
    msg("u", "k", "리프레시 토큰"),
    msg("k", "d", "그 두 줄의 마지막 사용 시각을 고친다"),
    ret("k", "u", "새 토큰"),
    phase("30분 넘게 쓰지 않으면"),
    act("k", "3분마다 만료된 세션을 찾는다", "purple"),
    msg("k", "d", "그 두 줄을 지운다"),
], w=9.5)
