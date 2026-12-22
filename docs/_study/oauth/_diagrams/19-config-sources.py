"""CH19 1절 로그인에 필요한 값이 어디서 오는가 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    src = (
        (31.6, 13.2, "blue", "우리가 적은 네 줄", "client-id, client-secret,\nscope, issuer-uri"),
        (16.6, 10.4, "purple", "인가 서버의 설정 문서", "issuer-uri를 보고 찾아가 읽는다"),
        (1.6, 10.4, "gray", "Spring의 기본값", "적지 않아도 정해져 있다"),
    )
    for y, h, color, name, sub in src:
        d.box(2, y, 30, h, P[color])
        d.text(17, y + h - 3.4, name, size=11.5)
        d.text(17, y + (h - 5.0) / 2, sub, size=9.8)
    d.arrow(17, 31.2, 17, 27.4, color=P["violet"])

    d.box(46, 1.6, 52, 43.2, P["chip"])
    d.text(72, 41.8, "로그인에 필요한 것", size=11.8)
    rows = (
        ("blue", "앱의 이름과 시크릿", "farm-web"),
        ("blue", "청할 스코프", "openid, profile, fields.read …"),
        ("purple", "로그인하러 보낼 주소", "…/protocol/openid-connect/auth"),
        ("purple", "토큰과 공개 키를 받을 주소", "…/token, …/certs"),
        ("gray", "돌아올 주소", "/login/oauth2/code/keycloak"),
        ("gray", "로그인마다 새로 만들 값", "state, nonce, code_verifier"),
    )
    for i, (color, name, value) in enumerate(rows):
        y = 33.6 - i * 6.2
        d.box(48, y, 48, 5.0, P[color])
        d.text(49.6, y + 2.5, name, size=10.3, ha="left")
        d.text(94.6, y + 2.5, value, size=9.4, ha="right")
    d.arrow(33, 38.2, 47, 35.6)
    d.arrow(33, 21.8, 47, 21.2)
    d.arrow(33, 6.8, 47, 8.2)


diagram("19-config-sources", draw, w=11, h=4.9, ymax=46.4)
