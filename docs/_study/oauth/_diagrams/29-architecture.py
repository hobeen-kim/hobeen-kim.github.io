"""CH29 2절 새싹농장의 앱 여섯이 토큰을 받는 길과 그 토큰을 내미는 곳 (light/dark PNG)."""
from _common import diagram

# 이름, 왼쪽 x, 토큰을 받는 길, 토큰에 담긴 스코프
APPS = (
    ("새싹농장 웹", 24.0, "인가 코드\nPKCE", "fields.read\nfields.write\nworklog.read"),
    ("새싹농장 앱\n(휴대폰)", 35.3, "인가 코드\nPKCE", "fields.read\nfields.write\nworklog.read"),
    ("트랙터\n단말기", 46.6, "기기 인증\n심은 열쇠", "fields.read"),
    ("밭 통계\n배치", 57.9, "Client\nCredentials", "fields.read"),
    ("수확일지\n(다른 회사)", 69.2, "인가 코드\nPKCE, 동의", "worklog.read"),
    ("AI 비서\n(다른 회사)", 88.2, "인가 코드\nPKCE, 동의", "worklog.read"),
)
W = 10.3


def draw(d):
    P = d.P
    d.box(24, 40.6, 74.5, 8, P["purple"])
    d.text(61.2, 44.6, "새싹농장 인가 서버 (auth.saessak.example)", size=12)
    d.box(1, 40.6, 13, 8, P["chip"])
    d.text(7.5, 44.6, "조합, 카카오, 네이버\n로그인 서버", size=10)
    d.arrow(14.6, 44.6, 23.4, 44.6, style="<|-|>", color=P["violet"])
    d.text(19, 46.2, "SAML, OIDC", size=9.5, color=P["violet"])

    for name, x, how, scopes in APPS:
        d.box(x, 21.6, W, 8, P["blue"])
        d.text(x + W / 2, 25.6, name, size=10.5)
        d.arrow(x + 1.6, 30.2, x + 1.6, 40.0, style="<|-|>")
        d.text(x + 2.7, 35.1, how, size=9, ha="left")
        d.arrow(x + 1.6, 21.0, x + 1.6, 10.2)
        d.text(x + 2.7, 15.6, scopes, size=9, ha="left")

    d.box(1, 21.6, 13, 8, P["gray"])
    d.text(7.5, 25.6, "브라우저\n(민지)", size=10.5)
    d.arrow(14.6, 25.6, 23.4, 25.6, style="<|-|>")
    d.text(19, 27.2, "세션 쿠키", size=9.5)
    d.text(7.5, 35.1, "토큰을 받는 길", size=9.5, color=P["dim"])
    d.text(7.5, 15.6, "토큰에 담긴\n스코프", size=9.5, color=P["dim"])

    d.box(24, 1.6, 55.5, 8, P["green"])
    d.text(51.7, 5.6, "새싹농장 API (api.saessak.example)", size=12)
    d.box(88.2, 1.6, W, 8, P["green"])
    d.text(88.2 + W / 2, 5.6, "새싹농장\nMCP 서버", size=10.5)
    d.arrow(87.6, 5.6, 80.1, 5.6, color=P["violet"])
    d.text(83.9, 8.2, "API용으로\n바꾼 토큰", size=9, color=P["violet"])
    d.box(1, 1.6, 13, 8, P["green"])
    d.text(7.5, 5.6, "알림 서비스", size=10.5)
    d.arrow(23.4, 5.6, 14.6, 5.6, color=P["violet"])
    d.text(19, 8.2, "알림용으로\n바꾼 토큰", size=9, color=P["violet"])


diagram("29-architecture", draw, w=12.8, h=6.42, ymax=50.2)
