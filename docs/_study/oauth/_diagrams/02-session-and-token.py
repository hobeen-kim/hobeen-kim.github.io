"""CH02 6절 실제 앱은 브라우저와는 세션으로, API와는 토큰으로 이야기한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 17, 18, 10, P["gray"])
    d.text(11, 22, "브라우저\n(민지)", size=11)
    d.box(41, 17, 18, 10, P["blue"])
    d.text(50, 22, "수확일지 서버", size=11)
    d.box(80, 17, 18, 10, P["green"])
    d.text(89, 22, "새싹농장 API", size=11)

    d.arrow(20.6, 22, 40.4, 22, color=P["accent"], lw=2.2)
    d.text(30.5, 26.2, "수확일지의\n세션 쿠키", size=10.5)
    d.arrow(59.6, 22, 79.4, 22, color=P["accent"], lw=2.2)
    d.text(69.5, 26.2, "새싹농장이 준\n토큰", size=10.5)

    d.box(33, 2, 34, 8.4, P["chip"])
    d.text(50, 6.2, "세션 저장소\n세션 ID = 민지, 민지의 토큰", size=10.5)
    d.arrow(50, 16.6, 50, 10.8, color=P["edge"], lw=1.6, style="<|-|>")


diagram("02-session-and-token", draw, w=10.5, h=3.4, ymax=32)
