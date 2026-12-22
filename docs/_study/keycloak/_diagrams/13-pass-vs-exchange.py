"""CH13 1절 받은 토큰을 그대로 넘길 때와 교환할 때의 비교 (light/dark PNG)."""
from _common import diagram


def lane(d, base, title, second, bad):
    """앱 셋을 한 줄에 놓고 화살표마다 실려 가는 토큰을 적는다. base는 상자의 아래 y."""
    P = d.P
    color = P["orange"] if bad else P["accent"]
    d.text(2, base + 21.4, title, size=11.5, ha="left")
    for x, name, fill in ((2, "새싹농장 웹", "blue"), (42, "새싹농장 API", "green"), (82, "알림 서비스", "green")):
        d.box(x, base, 16, 10, P[fill])
        d.text(x + 8, base + 5, name, size=11)
    d.arrow(18.6, base + 5, 41.4, base + 5)
    d.arrow(58.6, base + 5, 81.4, base + 5, color=color, ls="--" if bad else "-")
    for x, card, edge in ((20.5, "sub: 민지\naud: farm-api\nazp: farm-web", P["edge"]), (60.5, second, color)):
        d.box(x, base + 7.4, 19, 10, P["chip"], ec=edge)
        d.text(x + 9.5, base + 12.4, card, size=10.4)


def draw(d):
    P = d.P
    lane(d, 41, "그대로 넘길 때", "sub: 민지\naud: farm-api\nazp: farm-web", True)
    d.ax.plot([1, 99], [37.6, 37.6], color=P["edge"], lw=1.0, ls=":")
    lane(d, 13, "교환할 때", "sub: 민지\naud: farm-notify\nazp: farm-api", False)
    d.box(42, 1, 16, 7, P["purple"])
    d.text(50, 4.5, "Keycloak", size=11)
    d.arrow(47.4, 12.6, 47.4, 8.4, lw=1.6)
    d.arrow(52.6, 8.4, 52.6, 12.6, lw=1.6)
    d.text(59.6, 10.5, "토큰을 바꿔 받는다", size=9.6, color=P["dim"], ha="left")


diagram("13-pass-vs-exchange", draw, w=10.5, h=6.5, ymax=65)
