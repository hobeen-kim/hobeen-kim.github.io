"""CH14 5절 남의 액세스 토큰을 섞어 보냈을 때 sub를 견줘 걸러 내는 과정 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("14-userinfo-sub", [
    ("x", "휴대폰\n(공격자)", "brown"),
    ("c", "수확일지 서버\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("x", "c", "로그인 요청\n(공격자의 ID 토큰,\n민지의 액세스 토큰)", "orange"),
    act("c", "ID 토큰을 확인한다\nsub는 공격자", "blue"),
    msg("c", "a", "UserInfo 요청\n(민지의 액세스 토큰)"),
    ret("a", "c", "sub는 민지,\n이메일도 민지의 것"),
    act("c", "두 sub가 다르므로\n응답을 버린다", "blue"),
])
