"""CH18 6절 앱이 받은 ID 토큰을 서버가 확인하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("18-sdk-login", [
    ("k", "카카오톡", "purple"),
    ("c", "새싹농장 앱\n(민지)", "blue"),
    ("s", "새싹농장 서버", "blue"),
], [
    msg("c", "s", "로그인을 시작하겠다"),
    act("s", "nonce를 만들어 적어 둔다", "blue"),
    ret("s", "c", "nonce"),
    msg("c", "k", "SDK로 로그인 (nonce)"),
    act("k", "민지에게 확인을 받는다", "purple"),
    ret("k", "c", "ID 토큰\n(aud, nonce가 적혀 있다)"),
    msg("c", "s", "ID 토큰"),
    act("s", "서명, iss, aud, exp,\nnonce를 확인", "blue"),
    ret("s", "c", "새싹농장의 세션이나 토큰"),
])
