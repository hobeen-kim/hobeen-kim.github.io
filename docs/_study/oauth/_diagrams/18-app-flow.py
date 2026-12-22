"""CH18 3절 새싹농장 앱의 로그인을 처음부터 끝까지 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("18-app-flow", [
    ("c", "새싹농장 앱\n(클라이언트)", "blue"),
    ("u", "시스템 브라우저\n(민지)", "gray"),
    ("a", "인가 서버", "purple"),
    ("r", "새싹농장 API", "green"),
], [
    act("c", "verifier와 state를\n만든다", "blue"),
    msg("c", "u", "인가 요청 주소를 연다\n(challenge, state)"),
    msg("u", "a", "인가 요청\n(challenge, state)"),
    act("a", "민지에게 로그인을 받는다", "purple"),
    ret("a", "u", "앱 링크로 돌아가라\n(code, state)"),
    msg("u", "c", "운영 체제가 앱을 연다\n(code, state)"),
    act("c", "state를 비교", "blue"),
    msg("c", "a", "토큰 요청 (code, verifier)"),
    ret("a", "c", "액세스 토큰, 리프레시 토큰"),
    act("c", "리프레시 토큰을\n안전한 곳에 둔다", "blue"),
    msg("c", "r", "API 호출 (액세스 토큰)"),
    ret("r", "c", "밭 정보"),
])
