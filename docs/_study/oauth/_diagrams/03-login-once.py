"""CH03 3절 인증은 한 번, 인가는 요청마다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("03-login-once", [
    ("u", "준호의 브라우저", "gray"),
    ("s", "새싹농장", "blue"),
], [
    msg("u", "s", "로그인 (아이디, 비밀번호)"),
    act("s", "인증: 준호가 맞다", "purple"),
    ret("s", "u", "세션 쿠키"),
    msg("u", "s", "밭 정보 보기 (쿠키)"),
    act("s", "인가: 작업자는 볼 수 있다", "green"),
    ret("s", "u", "200, 밭 정보"),
    msg("u", "s", "밭 이름 바꾸기 (쿠키)"),
    act("s", "인가: 작업자는 고칠 수 없다", "green"),
    ret("s", "u", "403"),
    phase("세션이 만료된 뒤"),
    msg("u", "s", "밭 정보 보기 (쿠키)"),
    ret("s", "u", "401"),
], w=8.5)
