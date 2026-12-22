"""CH07 3절 옛 해시로 확인한 다음 새 해시로 바꿔 저장하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("07-rehash", [
    ("u", "브라우저\n(옛 회원)", "gray"),
    ("k", "Keycloak", "purple"),
    ("d", "데이터베이스", "chip"),
], [
    msg("u", "k", "아이디와 비밀번호"),
    msg("k", "d", "저장된 자격 증명을 꺼낸다"),
    ret("d", "k", "PBKDF2로 만든 해시와 소금"),
    act("k", "PBKDF2로 계산해 견준다", "purple"),
    act("k", "맞으면 같은 비밀번호를\nArgon2로 다시 계산한다", "purple"),
    msg("k", "d", "Argon2 해시로 바꿔 저장"),
    ret("k", "u", "로그인 끝"),
])
