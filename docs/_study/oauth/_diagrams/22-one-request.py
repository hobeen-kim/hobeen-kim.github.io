"""CH22 3절 민지의 요청 하나가 웹과 Keycloak과 API를 거치는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("22-one-request", [
    ("u", "브라우저\n(민지)", "gray"),
    ("w", "새싹농장 웹\n(8090)", "blue"),
    ("k", "Keycloak\n(8180)", "purple"),
    ("a", "새싹농장 API\n(8092)", "green"),
], [
    msg("u", "w", "GET /bff/fields"),
    ret("w", "u", "401 세션에 아무도 없음"),
    msg("u", "k", "로그인하러 가서\n비밀번호를 넣음"),
    ret("k", "u", "302 코드를 들려 돌려보냄"),
    msg("u", "w", "코드를 들고 콜백"),
    msg("w", "k", "코드를 토큰으로 바꾸고\n공개 키와 사용자 정보를 받음"),
    ret("w", "u", "302 새 세션 쿠키,\n첫 화면으로"),
    msg("u", "w", "GET /bff/fields"),
    msg("w", "a", "GET /fields, 액세스 토큰을 붙임"),
    msg("a", "k", "공개 키\n(첫 토큰일 때만)"),
    act("a", "토큰을 확인하고\n민지의 밭을 찾음", "green"),
    ret("a", "w", "200 밭 목록"),
], w=10.5)
