"""CH12 1절 회계 프로그램에 SAML로 로그인하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("12-saml-flow", [
    ("s", "회계 프로그램\n(SP)", "blue"),
    ("u", "브라우저\n(소라)", "gray"),
    ("k", "Keycloak\n(IdP)", "purple"),
], [
    msg("u", "s", "로그인 누름"),
    ret("s", "u", "확인해 달라는 요청\n(AuthnRequest)"),
    msg("u", "k", "요청을 들고 이동"),
    act("k", "로그인 화면으로 소라를 확인", "purple"),
    ret("k", "u", "서명한 응답이 담긴 폼\n(SAMLResponse)"),
    msg("u", "s", "폼을 ACS 주소로 제출"),
    act("s", "서명, 대상, 시간을 확인", "blue"),
    ret("s", "u", "로그인된 화면"),
])
