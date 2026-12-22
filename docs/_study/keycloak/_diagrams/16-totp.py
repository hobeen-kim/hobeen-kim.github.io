"""16장 2절: 휴대폰과 Keycloak이 같은 키와 같은 시각으로 같은 계산을 한다."""
from _common import diagram


def draw(d):
    P = d.P
    d.ax.set_ylim(3.5, 45)
    for x, who, fill, key in ((4, "민지의 휴대폰", "gray", "등록할 때 받은\n키"), (62, "Keycloak", "purple", "등록할 때 만든\n같은 키")):
        d.box(x, 5.5, 34, 37.5, P[fill])
        d.text(x + 17, 40, who, size=12, weight="bold")
        d.box(x + 2.5, 30, 13.5, 6, P["chip"])
        d.text(x + 9.25, 33, key, size=9.5)
        d.box(x + 18, 30, 13.5, 6, P["chip"])
        d.text(x + 24.75, 33, "지금 시각을\n30초로 나눈 수", size=9.5)
        d.arrow(x + 9.25, 29.7, x + 14, 25.4)
        d.arrow(x + 24.75, 29.7, x + 20, 25.4)
        d.box(x + 7, 19.6, 20, 5.4, P["chip"])
        d.text(x + 17, 22.3, "섞어서 6자리로 자른다", size=10)
        d.arrow(x + 17, 19.3, x + 17, 15.2)
        d.box(x + 9.5, 9.2, 15, 5.6, P["chip"], ec=P["accent"])
        d.text(x + 17, 12, "630786", size=14, weight="bold", color=P["accent"])
    d.arrow(61.5, 33, 38.6, 33)
    d.text(50, 36.2, "등록할 때 한 번\nQR 코드로 키를 건넨다", size=10)
    d.text(50, 22.3, "이 사이에는\n아무것도 오가지 않는다", size=10, color=P["dim"])
    d.arrow(28.9, 12, 71.2, 12)
    d.text(50, 15, "로그인할 때 민지가 옮겨 적는다", size=10)
    d.text(50, 9, "두 번호가 같으면 통과", size=10, color=P["dim"])


diagram("16-totp", draw, w=10.5, h=4.5, ymax=45)
