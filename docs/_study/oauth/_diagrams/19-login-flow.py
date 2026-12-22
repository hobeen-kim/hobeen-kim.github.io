"""CH19 2절 로그인 한 번에 오간 요청과 그것을 받은 필터 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("19-login-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("w", "새싹농장 웹\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("u", "w", "GET /me"),
    note("w", "w", "AuthorizationFilter"),
    ret("w", "u", "로그인하러 가라\n(/oauth2/authorization/keycloak)"),
    msg("u", "w", "GET /oauth2/authorization/keycloak"),
    note("w", "w", "OAuth2AuthorizationRequestRedirectFilter"),
    ret("w", "u", "인가 서버로 가라\n(state, nonce, code_challenge)"),
    msg("u", "a", "인가 요청, 로그인"),
    ret("a", "u", "콜백으로 가라 (code, state)"),
    msg("u", "w", "GET /login/oauth2/code/keycloak"),
    note("w", "w", "OAuth2LoginAuthenticationFilter"),
    msg("w", "a", "토큰 요청\n(code, code_verifier, 시크릿)"),
    ret("a", "w", "액세스, 리프레시, ID 토큰"),
    act("w", "ID 토큰을 확인하고\n세션에 민지를 적는다", "blue"),
    ret("w", "u", "열려던 /me로 가라"),
    msg("u", "w", "GET /me (세션 쿠키)"),
], w=10)
