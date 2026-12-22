"""CH18 1절 구글로 로그인할 때 두 번 겹치는 인가 코드 흐름 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("18-broker-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "새싹농장 웹", "blue"),
    ("k", "새싹농장의\nKeycloak", "purple"),
    ("g", "구글\n(바깥 IdP)", "brown"),
], [
    msg("u", "k", "인가 요청 (새싹농장 웹의 client_id)"),
    phase("구글 앞에서 Keycloak은 앱이다"),
    ret("k", "u", "구글로 가라"),
    msg("u", "g", "인가 요청 (Keycloak의 client_id)"),
    act("g", "민지에게 로그인을 받는다", "brown"),
    ret("g", "u", "Keycloak으로 돌아가라 (구글의 코드)"),
    msg("u", "k", "구글의 코드"),
    msg("k", "g", "그 코드로 ID 토큰을\n받아 온다"),
    phase("새싹농장 웹 앞에서 Keycloak은 인가 서버다"),
    act("k", "사용자를 찾거나 만들고\n세션을 연다", "purple"),
    ret("k", "u", "새싹농장 웹으로 돌아가라\n(Keycloak의 코드)"),
    msg("u", "c", "Keycloak의 코드"),
    msg("c", "k", "그 코드로 토큰을\n받아 온다"),
], w=10)
