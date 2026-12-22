"""CH20 5절 새싹농장 API가 민지의 토큰을 바꿔 알림 서비스를 부르는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("20-token-exchange", [
    ("w", "새싹농장 웹", "blue"),
    ("f", "새싹농장 API", "green"),
    ("a", "인가 서버", "purple"),
    ("n", "알림 서비스", "green"),
], [
    msg("w", "f", "준호에게 알려 달라\n토큰 A (aud: farm-api)"),
    act("f", "토큰 A를 확인하고\n민지의 밭인지 본다", "green"),
    msg("f", "a", "토큰 A를 내고\n알림 서비스용으로 청한다"),
    ret("a", "f", "토큰 B\n(aud: farm-notify)"),
    msg("f", "n", "알림을 보내 달라, 토큰 B"),
    act("n", "토큰 B를 확인한다\n민지의 일이다", "green"),
    ret("n", "f", "보냈다"),
    ret("f", "w", "알렸다"),
], w=10.5)
