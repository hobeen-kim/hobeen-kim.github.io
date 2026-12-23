"""CH13 3절 PKI의 구성 요소가 인증서를 발급하고 쓰는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("13-issue-flow", [
    ("w", "web 서버\n(가입자)", "blue"),
    ("r", "등록기관\n(RA)", "purple"),
    ("c", "인증기관\n(CA)", "purple"),
    ("s", "저장소", "green"),
    ("u", "민지의 브라우저\n(확인하는 쪽)", "gray"),
], [
    act("w", "키 쌍을 만든다", "blue"),
    msg("w", "r", "인증서 서명 요청\n(이름, 공개키)"),
    act("r", "신원을 확인한다", "purple"),
    msg("r", "c", "확인을 마친 요청"),
    act("c", "개인키로 서명한다", "purple"),
    ret("c", "w", "인증서"),
    msg("c", "s", "인증서,\n폐지 목록"),
    phase("민지가 접속할 때"),
    msg("w", "u", "인증서"),
    ret("s", "u", "폐지 목록"),
    act("u", "인증기관의 공개키로\n서명을 확인한다", "gray"),
], w=11)
