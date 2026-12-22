"""CH22 3절 옛 회원의 첫 로그인에서 비밀번호까지 Keycloak으로 옮겨지는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("22-first-login", [
    ("u", "브라우저\n(member-1001)", "gray"),
    ("k", "Keycloak", "purple"),
    ("x", "우리 확장", "blue"),
    ("m", "옛 회원 DB", "brown"),
], [
    msg("u", "k", "아이디와 비밀번호"),
    act("k", "자기 DB에서\n찾지 못했다", "purple"),
    msg("k", "x", "getUserByUsername"),
    msg("x", "m", "아이디로 찾는다"),
    ret("m", "x", "번호, 이름, 해시"),
    ret("x", "k", "사용자를 만들고\n연결을 적었다"),
    msg("k", "x", "isValid(비밀번호)"),
    act("x", "해시를 다시 읽어 bcrypt로 견준다. 맞으면\nArgon2로 저장하고 연결을 지운다", "blue"),
    ret("x", "k", "맞다"),
    ret("k", "u", "로그인을 마친다"),
    phase("다음 로그인부터"),
    act("k", "자기가 가진 해시로 확인한다.\n회원 DB에는 묻지 않는다", "purple"),
], w=10.5)
