"""CH11 4절 API가 Keycloak에 판단을 물어보는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("11-ask-decision", [
    ("w", "새싹농장 웹\n(준호)", "blue"),
    ("a", "새싹농장 API", "green"),
    ("k", "Keycloak", "purple"),
], [
    phase("준호가 3번 밭을 고친다"),
    msg("w", "a", "PUT /fields/3\n준호의 액세스 토큰"),
    act("a", "토큰을 확인하고, 주소를 보고\n무엇을 물을지 정한다", "green"),
    msg("a", "k", "field-3#edit 해도 되나?\n준호의 토큰을 함께 낸다"),
    act("k", "field-3의 edit에 걸린\n권한과 정책을 따진다", "purple"),
    ret("k", "a", "200, result: true"),
    ret("a", "w", "200, 고쳤다"),
    phase("준호가 1번 밭을 고친다"),
    msg("w", "a", "PUT /fields/1\n준호의 액세스 토큰"),
    msg("a", "k", "field-1#edit 해도 되나?"),
    ret("k", "a", "403, not_authorized", "orange"),
    ret("a", "w", "403", "orange"),
])
