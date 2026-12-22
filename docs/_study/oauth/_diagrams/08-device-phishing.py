"""CH08 6절 남의 코드를 입력하게 만드는 공격 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("08-device-phishing", [
    ("u", "휴대폰\n(민지)", "gray"),
    ("x", "공격자의\n컴퓨터", "brown"),
    ("a", "인가 서버", "purple"),
], [
    msg("x", "a", "기기 인증 요청\n(client_id=tractor-terminal)", "orange"),
    ret("a", "x", "device_code, user_code, 주소"),
    msg("x", "u", "이 코드를 넣어 달라는\n메시지 (user_code)", "orange"),
    msg("u", "a", "진짜 주소를 열고 user_code를 넣는다"),
    act("a", "비밀번호, 다중 인증, 동의를\n모두 제대로 받는다", "purple"),
    msg("x", "a", "토큰 요청 (device_code)", "orange"),
    ret("a", "x", "민지의 액세스 토큰,\n리프레시 토큰", "orange"),
])
