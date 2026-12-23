"""CH19 2절 커버로스에서 티켓 둘을 받아 파일 서버에 들어가는 여섯 메시지 (light/dark PNG)."""
from _common import msg, note, phase, ret, sequence

sequence("19-kerberos-flow", [
    ("p", "소라의 PC", "gray"),
    ("a", "인증 서버\n(AS)", "purple"),
    ("t", "티켓 발급 서버\n(TGS)", "purple"),
    ("f", "파일 서버", "green"),
], [
    note("a", "t", "둘을 합쳐 키 배포 센터(KDC)"),
    msg("p", "a", "소라, TGS"),
    ret("a", "p", "소라의 키로 암호화한\n[세션 키 1]\nTGT: TGS의 키로 암호화한\n[세션 키 1, 소라, 끝 시각]"),
    msg("p", "t", "TGT, 인증자, 파일 서버"),
    ret("t", "p", "세션 키 1로 암호화한 [세션 키 2]\n서비스 티켓: 파일 서버의 키로 암호화한\n[세션 키 2, 소라, 끝 시각]"),
    msg("p", "f", "서비스 티켓, 인증자"),
    ret("f", "p", "세션 키 2로 암호화한 [인증자의 시각]"),
    phase("다른 서버에 들어갈 때는 3번부터 되풀이한다"),
], w=11)
