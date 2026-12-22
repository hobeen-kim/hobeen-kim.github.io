"""CH06 3절 Admin API가 토큰에서 확인하는 두 가지와 응답 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 16, 15, 11, P["blue"])
    d.text(9, 21.5, "밭 통계\n배치", size=10.8)
    d.box(25, 11.5, 55, 23, P["bg"], ec=P["accent"], lw=1.8)
    d.text(52.5, 32, "Keycloak의 Admin API", size=10, color=P["dim"])
    for x, text in ((28, "Admin API에 쓰라고\n받은 토큰인가\n(kc-admin-api)"),
                    (55, "이 일을 해도 되는\n역할이 있는가\n(view-users)")):
        d.box(x, 15, 22, 13.5, P["purple"])
        d.text(x + 11, 21.8, text, size=10)
    d.box(88, 16, 10.5, 11, P["green"])
    d.text(93.2, 21.5, "200", size=12)
    d.arrow(16.9, 21.5, 27.4, 21.5)
    d.text(21, 24, "토큰", size=9.6, color=P["dim"])
    d.arrow(50.5, 21.5, 54.4, 21.5)
    d.arrow(77.5, 21.5, 87.4, 21.5)
    for x, code in ((39, "401"), (66, "403")):
        d.arrow(x, 14.6, x, 7, color=P["orange"])
        d.text(x, 4.4, code, size=12)
        d.text(x + 2, 9.3, "아니다", size=9.6, color=P["dim"], ha="left")


diagram("06-admin-api-gates", draw, w=10.5, h=3.6, ymax=36)
