"""CH38 2절 SSRF가 메타데이터 창구에 닿을 때 IMDSv1과 v2의 차이 (light/dark PNG)."""
from _common import msg, phase, ret, sequence

sequence("38-imds-ssrf", [
    ("x", "공격자", "brown"),
    ("s", "사진 서버 photo", "blue"),
    ("m", "메타데이터 창구\n169.254.169.254", "purple"),
], [
    phase("IMDSv1도 받는 서버"),
    msg("x", "s", "사진 주소 자리에\n169.254.169.254를 넣는다", "orange"),
    msg("s", "m", "GET", "orange"),
    ret("m", "s", "임시 자격 증명", "orange"),
    ret("s", "x", "임시 자격 증명", "orange"),
    phase("IMDSv2만 받는 서버"),
    msg("x", "s", "사진 주소 자리에\n169.254.169.254를 넣는다", "orange"),
    msg("s", "m", "GET(토큰 없음)", "orange"),
    ret("m", "s", "401 Unauthorized"),
    ret("s", "x", "가져오지 못함"),
], w=9.5)
