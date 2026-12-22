"""CH15 1절 느슨한 redirect URI 비교와 앱의 오픈 리다이렉트가 이어져 코드가 새는 과정 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("15-open-redirect", [
    ("u", "브라우저\n(민지)", "gray"),
    ("a", "인가 서버", "purple"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("x", "공격자의\n페이지", "brown"),
], [
    msg("u", "a", "공격자가 만든\n링크를 연다", "orange"),
    act("a", "로그인을 확인한다. 돌아갈 주소가\n등록한 주소로 시작하므로 통과", "purple"),
    ret("a", "u", "수확일지의 /go로 가라\n(# 뒤에 민지의 코드)"),
    msg("u", "c", "/go를 연다 (# 뒤는 보내지 않는다)"),
    ret("c", "u", "공격자의 주소로 가라"),
    act("u", "# 뒤를 새 주소에\n이어 붙인다"),
    msg("u", "x", "공격자의 페이지를 연다", "orange"),
    act("x", "스크립트가 주소에서\n코드를 읽는다", "brown"),
])
