"""36장 4절: TLS는 문에서 끝나고 안쪽으로는 평문이 간다 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("36-tls", [
    ("u", "손님", "gray"),
    ("t", "Traefik 파드", "blue"),
    ("w", "farm-web 파드", "blue"),
], [
    msg("u", "t", "farm.saessak.example에\n연결하고 싶다"),
    ret("t", "u", "farm-tls의 인증서"),
    msg("u", "t", "암호화한 요청 GET /"),
    act("t", "암호를 푼다", "blue"),
    msg("t", "w", "평문 GET /\nX-Forwarded-For: 손님의 주소"),
    ret("w", "t", "평문 응답"),
    ret("t", "u", "암호화한 응답"),
], w=9.5)
