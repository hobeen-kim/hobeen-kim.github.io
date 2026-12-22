"""CH27 2절 자동화 계정이 토큰을 받아 Admin API를 부르는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("27-call-order", [
    ("s", "작업자 등록 스크립트\n(user-import)", "blue"),
    ("t", "Keycloak\n토큰 주소", "purple"),
    ("a", "Keycloak\nAdmin API", "purple"),
], [
    msg("s", "t", "user-import의 이름과 시크릿"),
    act("t", "kc-admin-api 스코프가 붙어 있으니\naud에 Admin API의 주소를 적는다", "purple"),
    ret("t", "s", "5분짜리 액세스 토큰"),
    msg("s", "a", "POST /users, 토큰을 붙여서"),
    act("a", "Admin API에 쓰라고 준 토큰인가\n(아니면 401)", "purple"),
    act("a", "manage-users 역할이 있는가\n(없으면 403)", "purple"),
    ret("a", "s", "201, Location에 새 사용자의 ID"),
    msg("s", "a", "그 ID로 다음 요청"),
])
