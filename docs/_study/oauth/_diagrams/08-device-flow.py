"""CH08 4절 기기 인증 흐름 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note, phase

sequence("08-device-flow", [
    ("u", "휴대폰\n(민지)", "gray"),
    ("d", "트랙터 단말기\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("d", "a", "기기 인증 요청 (client_id, scope)"),
    ret("a", "d", "device_code, user_code, 주소"),
    act("d", "화면에 주소와 user_code를 띄운다", "blue"),
    msg("d", "a", "토큰 요청 (device_code)"),
    ret("a", "d", "아직 (authorization_pending)"),
    note("u", "d", "민지가 화면의 코드를\n휴대폰에 옮겨 친다"),
    msg("u", "a", "주소를 열고 user_code를 넣는다"),
    act("a", "로그인과 동의를 받는다", "purple"),
    phase("단말기가 다시 물을 때"),
    msg("d", "a", "토큰 요청 (device_code)"),
    ret("a", "d", "액세스 토큰, 리프레시 토큰"),
])
