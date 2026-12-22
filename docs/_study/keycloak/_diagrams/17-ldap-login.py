"""17장 3절: 소라가 로그인할 때 Keycloak과 회사 LDAP 사이에 오가는 것."""
from _common import act, msg, note, ret, sequence

sequence("17-ldap-login", [
    ("u", "브라우저\n(소라)", "gray"),
    ("k", "Keycloak", "purple"),
    ("l", "회사 LDAP", "brown"),
], [
    msg("u", "k", "아이디 sora와 회사 비밀번호"),
    msg("k", "l", "읽기 전용 계정으로 바인드"),
    msg("k", "l", "sora라는 사람을 찾는다"),
    ret("l", "k", "소라의 DN과 이름, 이메일"),
    msg("k", "l", "소라의 DN과 방금 받은 비밀번호로 바인드"),
    ret("l", "k", "맞다"),
    act("k", "세션을 만든다\n비밀번호는 저장하지 않는다", "purple"),
    ret("k", "u", "로그인을 마치고 앱으로"),
], w=9.5)
