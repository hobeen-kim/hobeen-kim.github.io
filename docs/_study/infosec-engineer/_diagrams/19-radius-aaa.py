"""CH19 5절 VPN 장비가 RADIUS 서버에 대신 물어보는 순서 (light/dark PNG)."""
from _common import msg, phase, ret, sequence

sequence("19-radius-aaa", [
    ("u", "소라의 노트북\n(집)", "gray"),
    ("n", "VPN 장비\n(접속 서버, NAS)", "blue"),
    ("r", "RADIUS 서버", "purple"),
], [
    msg("u", "n", "아이디, 비밀번호"),
    msg("n", "r", "Access-Request\n(아이디, 가린 비밀번호)"),
    ret("r", "n", "Access-Accept\n(허락하는 조건)"),
    ret("n", "u", "연결"),
    msg("n", "r", "Accounting-Request\n(쓰기 시작)"),
    phase("두 시간 뒤"),
    msg("n", "r", "Accounting-Request\n(끝, 쓴 시간과 양)"),
], w=9.5)
