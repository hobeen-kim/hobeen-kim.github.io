"""10장 5절: 같은 이메일의 가입 두 건이 앱의 검사를 모두 통과하고 UNIQUE에서 하나가 막히는 순서 (light/dark PNG)."""
from _common import msg, note, ret, sequence

sequence("10-two-signups", [
    ("a", "가입 요청 A", "gray"),
    ("d", "데이터베이스\n(email에 UNIQUE)", "purple"),
    ("b", "가입 요청 B", "gray"),
], [
    msg("a", "d", "이 이메일이 있나?"),
    ret("d", "a", "없다"),
    msg("b", "d", "이 이메일이 있나?"),
    ret("d", "b", "없다"),
    note("a", "b", "둘 다 앱의 검사를 통과했다"),
    msg("a", "d", "INSERT"),
    ret("d", "a", "넣었다"),
    msg("b", "d", "INSERT"),
    ret("d", "b", "오류 1062: 겹친다", "orange"),
])
