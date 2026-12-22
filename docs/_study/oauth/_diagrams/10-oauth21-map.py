"""CH10 4절 흩어진 문서와 OAuth 2.1 초안 (light/dark PNG)."""
from _common import diagram

DOCS = [
    ("2012-10", "RFC 6749, 6750", "OAuth 2.0과 Bearer 토큰"),
    ("2015-09", "RFC 7636", "PKCE"),
    ("2017-10", "RFC 8252", "휴대폰과 컴퓨터에 깔린 앱"),
    ("2025-01", "RFC 9700", "보안 모범 사례"),
    ("2026-08", "RFC 10017", "브라우저에서 도는 앱"),
]


def draw(d):
    P = d.P
    top, h, gap = 33.8, 6.2, 1.9
    for i, (when, name, what) in enumerate(DOCS):
        y = top - i * (h + gap)
        d.text(5.4, y + h / 2, when, size=10, color=P["dim"])
        d.box(11, y, 38, h, P["gray"])
        d.text(13, y + h / 2, name, size=10.6, ha="left")
        d.text(47.4, y + h / 2, what, size=9.8, ha="right")
        d.arrow(49.8, y + h / 2, 60.4, 20.7 + (2 - i) * 2.6, color=P["accent"], lw=1.4)
    d.box(61, 1.4, 37.5, 38.6, P["chip"], ec=P["accent"], lw=1.8)
    d.text(79.75, 36.6, "OAuth 2.1 초안", size=12)
    d.text(79.75, 33.2, "18판, 2026-12", size=9.8)
    d.box(63.4, 17.6, 32.7, 12.8, P["green"])
    d.text(79.75, 27.8, "남은 흐름", size=9.6)
    d.text(79.75, 22.2, "인가 코드 (PKCE와 함께)\nClient Credentials\n리프레시 토큰", size=10.4)
    d.box(63.4, 3.2, 32.7, 12.8, P["brown"])
    d.text(79.75, 13.4, "뺀 것", size=9.6)
    d.text(79.75, 7.8, "Implicit, ROPC\n주소의 ? 뒤에 실은 토큰\nPKCE의 plain", size=10.4)


diagram("10-oauth21-map", draw, w=9.8, h=4.2, ymax=42)
