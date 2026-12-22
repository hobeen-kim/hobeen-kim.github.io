"""CH14 1절 발급자 주소 하나로 설정을 채우고 로그인까지 가는 과정 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("14-discovery-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "새싹농장 웹\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("c", "a", "발급자 주소 뒤에 정해진 경로를 붙여 연다"),
    ret("a", "c", "설정 문서"),
    act("c", "문서의 issuer가 내 설정에 적힌\n발급자 주소와 같은지 본다", "blue"),
    msg("c", "a", "jwks_uri를 연다"),
    ret("a", "c", "공개 키 목록"),
    phase("민지가 로그인할 때"),
    msg("u", "c", "로그인 누름"),
    ret("c", "u", "authorization_endpoint로 가라"),
    msg("u", "a", "로그인하고 코드를 받는다"),
    msg("u", "c", "코드"),
    msg("c", "a", "token_endpoint에 코드를 낸다"),
    ret("a", "c", "ID 토큰, 액세스 토큰"),
    act("c", "5번의 키로 ID 토큰을 확인", "blue"),
])
