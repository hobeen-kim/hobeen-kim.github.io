"""CH28 4절 NTLM의 시도-응답. 비밀번호도 해시도 네트워크를 지나지 않는다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("28-ntlm-steps", [
    ("p", "소라의 PC", "gray"),
    ("f", "file\n(파일 서버)", "green"),
    ("d", "dc\n(도메인 서버)", "purple"),
], [
    msg("p", "f", "나는 소라다"),
    ret("f", "p", "난수 (시도)"),
    act("p", "비밀번호의 해시로\n난수를 계산한다", "gray"),
    msg("p", "f", "계산한 값 (응답)"),
    msg("f", "d", "소라, 난수, 응답"),
    act("d", "보관한 해시로\n똑같이 계산해 견준다", "purple"),
    ret("d", "f", "맞다"),
    ret("f", "p", "들어와도 된다"),
], w=9.5)
