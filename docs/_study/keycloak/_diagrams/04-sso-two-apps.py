"""CH04 3절 도메인이 다른 두 앱이 Keycloak의 쿠키 하나로 이어지는 순서 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("04-sso-two-apps", [
    ("u", "민지의\n브라우저", "gray"),
    ("w", "새싹농장 웹\nfarm.saessak.example", "blue"),
    ("d", "수확일지\ndiary.example", "blue"),
    ("k", "Keycloak\nauth.saessak.example", "purple"),
], [
    msg("u", "w", "로그인 누름"),
    ret("w", "u", "302 Keycloak으로"),
    msg("u", "k", "인가 요청. 가진 쿠키가 없다"),
    act("k", "비밀번호를 묻고\n세션을 적어 둔다", "purple"),
    ret("k", "u", "302 새싹농장 웹의 코드, 그리고 쿠키"),
    note("u", "u", "쿠키는 auth.saessak.example에 붙는다"),
    phase("잠시 뒤, 같은 브라우저로 수확일지를 연다"),
    msg("u", "d", "새싹농장 연결 누름"),
    ret("d", "u", "302 Keycloak으로"),
    msg("u", "k", "인가 요청. 쿠키가 함께 간다"),
    act("k", "쿠키로 세션을\n찾는다", "purple"),
    ret("k", "u", "302 수확일지의 코드. 비밀번호 없이"),
])
