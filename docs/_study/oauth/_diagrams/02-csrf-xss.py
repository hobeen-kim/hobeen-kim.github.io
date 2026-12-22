"""CH02 5절 CSRF와 XSS가 시작되는 곳, 쿠키 속성이 막는 화살표 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # 왼쪽: CSRF
    d.text(24, 51.4, "CSRF: 남의 페이지에서 시작된다", size=11.5)
    d.box(2, 27.5, 44, 20.5, P["chip"])
    d.text(24, 45, "민지의 브라우저", size=10.5, color=P["dim"])
    d.box(4.5, 30.5, 18, 11, P["blue"])
    d.text(13.5, 36, "새싹농장 웹\n(로그인해 둔 탭)", size=10.5)
    d.box(25.5, 30.5, 18, 11, P["brown"])
    d.text(34.5, 36, "공격자의 페이지\n(다른 탭)", size=10.5)
    d.box(14, 3, 20, 8, P["blue"])
    d.text(24, 7, "새싹농장 웹 서버", size=10.5)
    d.arrow(33.5, 30, 26.5, 11.6, color=P["orange"], lw=2.2)
    d.text(18.2, 20.6, "밭 지우기 요청\n+ 저절로 붙은 쿠키", size=10.5)
    d.text(38.6, 20.6, "SameSite가\n막는다", size=10.5, color=P["accent"])

    # 오른쪽: XSS
    d.text(75, 51.4, "XSS: 우리 페이지 안에서 시작된다", size=11.5)
    d.box(51, 27.5, 47, 20.5, P["chip"])
    d.text(74.5, 45, "민지의 브라우저", size=10.5, color=P["dim"])
    d.box(54, 29.5, 41, 13.4, P["blue"])
    d.text(74.5, 40.4, "새싹농장 웹", size=10.5)
    d.box(63.5, 31, 22, 7, P["brown"])
    d.text(74.5, 34.5, "끼어든 스크립트", size=10.5)
    d.box(51, 3, 18, 8, P["brown"])
    d.text(60, 7, "공격자의 서버", size=10.5)
    d.box(78, 3, 20, 8, P["blue"])
    d.text(88, 7, "새싹농장 웹 서버", size=10.5)
    d.arrow(69.5, 30.6, 61.5, 11.6, color=P["orange"], lw=2.2)
    d.arrow(79.5, 30.6, 87, 11.6, color=P["orange"], lw=2.2)
    d.text(56.8, 22.6, "읽어 낸\n세션 ID나 토큰", size=10.5)
    d.text(56.4, 15.8, "HttpOnly가 막는다", size=10.5, color=P["accent"])
    d.text(91.8, 22.6, "그 자리에서\n보낸 요청", size=10.5)
    d.text(92.8, 15.8, "둘 다 못 막는다", size=10.5, color=P["orange"])


diagram("02-csrf-xss", draw, w=11.5, h=5.8, ymax=54)
