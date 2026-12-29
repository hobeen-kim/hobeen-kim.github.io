"""51장 4절: 개발자가 요청서를 보내고, 소라가 승인하고, 컨트롤러 매니저가 CA 열쇠로 서명한다 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("51-csr-flow", [
    ("d", "개발자의\n노트북", "gray"),
    ("s", "소라", "gray"),
    ("a", "API 서버", "purple"),
    ("c", "컨트롤러 매니저\n(CA의 열쇠)", "purple"),
], [
    act("d", "개인 키와\n요청서 만들기", "blue"),
    msg("d", "s", "요청서만 보냄"),
    msg("s", "a", "요청서를 오브젝트로 올림"),
    msg("s", "a", "승인"),
    msg("c", "a", "승인된 것에 서명해\n인증서를 적어 둠"),
    ret("a", "s", "인증서"),
    ret("s", "d", "인증서와 서버의 주소"),
    msg("d", "a", "인증서로 접속: dev, farm-developers"),
], w=10)
