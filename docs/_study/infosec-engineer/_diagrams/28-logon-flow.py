"""CH28 3절 로컬 계정으로 로그인해 파일을 열기까지 LSA, SAM, SRM이 하는 일 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("28-logon-flow", [
    ("u", "소라", "gray"),
    ("w", "winlogon\n(로그인 창)", "blue"),
    ("l", "LSA\n(lsass.exe)", "purple"),
    ("s", "SAM\n(해시 보관)", "green"),
    ("r", "SRM\n(커널)", "blue"),
], [
    msg("u", "w", "이름과 비밀번호"),
    msg("w", "l", "확인해 달라"),
    msg("l", "s", "소라의 해시를 달라"),
    ret("s", "l", "저장된 해시"),
    act("l", "두 해시가 같으면\n액세스 토큰을 만든다", "purple"),
    ret("l", "u", "토큰을 단 바탕화면을 띄운다"),
    phase("파일을 열 때마다"),
    msg("u", "r", "프로그램이 토큰을 달고 파일을 연다"),
    act("r", "토큰과 파일의 ACL을\n견준다", "blue"),
    ret("r", "u", "허락 또는 거부"),
], w=11)
