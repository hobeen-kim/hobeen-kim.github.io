"""CH24 1절 SAML 로그인: 요청도 어서션도 브라우저가 나른다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("24-saml-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("s", "새싹농장 웹\n(SP)", "blue"),
    ("i", "조합의 로그인 서버\n(IdP)", "purple"),
], [
    msg("u", "s", "조합 계정으로 로그인 누름"),
    ret("s", "u", "302, 주소에 SAML 요청을 싣는다"),
    msg("u", "i", "SAML 요청"),
    act("i", "조합의 화면에서\n로그인을 받는다", "purple"),
    ret("i", "u", "저절로 제출되는 폼, 그 안에 서명한 어서션"),
    msg("u", "s", "POST로 어서션 전달"),
    act("s", "서명과 적힌 값을 확인하고\n세션을 만든다", "blue"),
    ret("s", "u", "앱의 쿠키와 첫 화면"),
    note("s", "i", "두 서버는 서로 부르지 않는다"),
])
