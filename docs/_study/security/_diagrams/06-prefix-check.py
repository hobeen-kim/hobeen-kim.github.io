"""비밀번호를 보내지 않고 유출된 것인지 묻는 순서. 값은 password로 직접 본 것이다 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("06-prefix-check", [
    ("a", "새싹농장 API", "blue"),
    ("s", "유출 확인 서비스", "chip"),
], [
    act("a", "비밀번호의 SHA-1 해시를 만든다\n5BAA61E4C9B93F3F06822…", "blue"),
    msg("a", "s", "앞의 다섯 글자만 보낸다\nGET /range/5BAA6"),
    ret("s", "a", "5BAA6으로 시작하는\n유출된 해시 1,978줄"),
    act("a", "나머지 글자가 그 안에 있는지\n내 쪽에서 견준다", "blue"),
], w=8.4)
