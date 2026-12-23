"""CH30 2절 로그인 한 번이 도메인 서버와 파일 서버에 다른 이름으로 남는 자리 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("30-logon-audit", [
    ("p", "소라의 PC", "gray"),
    ("d", "dc\n(도메인 서버)", "purple"),
    ("f", "file\n(파일 서버)", "green"),
], [
    msg("p", "d", "비밀번호를 확인해 달라"),
    act("d", "계정 로그온 이벤트로\n기록한다", "purple"),
    ret("d", "p", "티켓"),
    msg("p", "f", "티켓을 내고 들어간다"),
    act("f", "로그온 이벤트로\n기록한다", "green"),
    ret("f", "p", "폴더가 열린다"),
], w=9.5)
