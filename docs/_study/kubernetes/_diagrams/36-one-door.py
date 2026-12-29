"""36장 1절: 앱마다 로드밸런서를 두는 것과, 로드밸런서 하나 뒤에서 프록시가 이름을 보고 나누는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = ((33, "farm.saessak.example", "farm-web"), (17, "api.saessak.example", "farm-api"))
    # 왼쪽: 앱마다 하나씩
    d.text(18, 45.5, "앱마다 하나씩", size=11)
    for y, host, app in rows:
        d.text(8.5, y + (5.6 if y > 25 else -5.8), host, size=8.8, color=P["dim"])
        d.box(1, y - 3.5, 8, 7, P["gray"])
        d.text(5, y, "손님", size=10)
        d.box(15, y - 3.5, 11, 7, P["green"])
        d.text(20.5, y, "로드밸런서", size=9.8)
        d.box(31, y - 3.5, 9, 7, P["blue"])
        d.text(35.5, y, app, size=10)
        d.arrow(9.3, y, 14.7, y)
        d.arrow(26.3, y, 30.7, y)
    d.ax.plot([44.5, 44.5], [6, 47], color=P["edge"], lw=1.0, ls=":")

    # 오른쪽: 문 하나
    d.text(74, 45.5, "문은 하나, 이름으로 가른다", size=11)
    for y, host, app in rows:
        d.text(56, y + (5.6 if y > 25 else -5.8), host, size=8.8, color=P["dim"])
        d.box(48, y - 3.5, 8, 7, P["gray"])
        d.text(52, y, "손님", size=10)
        d.arrow(56.3, y, 61.7, 25 + (y - 25) * 0.2)
        d.box(89.5, y - 3.5, 9, 7, P["blue"])
        d.text(94, y, app, size=10)
        d.arrow(85.3, 25 + (y - 25) * 0.2, 89.2, y)
    d.box(62, 21.5, 9.5, 7, P["green"])
    d.text(66.8, 25, "로드밸런서", size=9.8)
    d.arrow(71.8, 25, 75.2, 25)
    d.box(75.5, 20, 9.5, 10, P["blue"], ec=P["accent"], lw=2)
    d.text(80.2, 25, "프록시\n(Host를\n읽는다)", size=9)


diagram("36-one-door", draw, w=12.5, h=4.6, ymax=49)
