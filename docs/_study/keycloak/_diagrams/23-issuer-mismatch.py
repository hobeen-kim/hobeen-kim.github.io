"""CH23 3절 토큰의 iss와 API 설정의 발급자가 달라 거절되는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("23-issuer-mismatch", [
    ("k", "Keycloak", "purple"),
    ("w", "새싹농장 웹", "blue"),
    ("a", "새싹농장 API", "green"),
], [
    msg("w", "k", "코드를 토큰으로 바꾼다"),
    act("k", "iss에 --hostname의 주소를 적는다\nhttps://id.saessak.example/…", "purple"),
    ret("k", "w", "액세스 토큰"),
    msg("w", "a", "밭 목록 요청 + 토큰"),
    act("a", "설정의 발급자와 견준다\nhttps://auth.saessak.example/…", "green"),
    ret("a", "w", "401\nThe iss claim is not valid", "orange"),
], w=10)
