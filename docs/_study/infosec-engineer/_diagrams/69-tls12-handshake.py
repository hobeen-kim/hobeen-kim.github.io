"""CH69 3절 TLS 1.2의 연결 과정: ECDHE로 키를 나눌 때 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("69-tls12-handshake", [
    ("c", "브라우저\n(민지)", "gray"),
    ("s", "web\n(주문 사이트)", "blue"),
], [
    msg("c", "s", "ClientHello: 쓸 수 있는 판과 암호 조합, 난수"),
    ret("s", "c", "ServerHello: 고른 판과 암호 조합, 난수"),
    ret("s", "c", "Certificate: 서버의 인증서"),
    ret("s", "c", "ServerKeyExchange: 키 교환 값과 그 서명"),
    ret("s", "c", "ServerHelloDone: 보낼 것을 다 보냈다"),
    act("c", "인증서와 서명을 확인", "purple"),
    msg("c", "s", "ClientKeyExchange: 키 교환 값"),
    note("c", "s", "둘 다 같은 세션 키를 계산한다"),
    msg("c", "s", "ChangeCipherSpec: 이제부터 새 키로 보낸다"),
    msg("c", "s", "Finished: 지금까지의 대화를 확인하는 값 (암호화)"),
    ret("s", "c", "ChangeCipherSpec"),
    ret("s", "c", "Finished (암호화)"),
    note("c", "s", "HTTP 요청과 응답을 암호화해 주고받는다"),
], w=9)
