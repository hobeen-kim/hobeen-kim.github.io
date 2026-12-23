"""CH50 3절 802.1X의 세 역할과 PEAP으로 들어오는 흐름 (light/dark PNG)."""
from _common import sequence, msg, ret, note

sequence("50-8021x", [
    ("p", "준호의 휴대폰\n(요청자)", "gray"),
    ("a", "공유기\n(인증자)", "blue"),
    ("r", "dc\n(인증 서버, RADIUS)", "purple"),
], [
    msg("p", "a", "붙겠다"),
    ret("a", "p", "누구인가"),
    msg("p", "a", "junho"),
    msg("a", "r", "RADIUS에 담아 넘김"),
    note("p", "r", "문은 닫혀 있고 인증 메시지만 지나간다"),
    ret("r", "p", "서버 인증서"),
    msg("p", "r", "TLS 터널 안의 비밀번호"),
    ret("r", "a", "허용 + PMK"),
    msg("a", "p", "4단계 핸드셰이크"),
    note("p", "a", "문이 열린다"),
], w=10)
