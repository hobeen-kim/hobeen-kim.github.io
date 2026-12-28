"""54장 5절: 앱 서버 스무 대가 저마다 풀을 쥐고 곧장 붙을 때와, 가운데에 풀을 하나 더 두었을 때 데이터베이스가 받는 연결의 수 (light/dark PNG)."""
from _common import diagram


def apps(d, x):
    P = d.P
    ys = []
    for i, s in enumerate(("앱 서버 1", "앱 서버 2", "앱 서버 20")):
        y = (24.2, 17.2, 5.4)[i]
        d.box(x, y, 13.5, 5.2, P["gray"])
        d.text(x + 6.75, y + 2.6, f"{s}\n(풀 10)", size=10)
        ys.append(y + 2.6)
    d.text(x + 6.75, 13.9, "…", size=15, color=P["dim"])
    return ys


def draw(d):
    P = d.P
    d.text(1.5, 32.4, "앱의 풀만 있을 때", size=11.5, ha="left", weight="bold")
    d.text(47.0, 32.4, "가운데에 풀을 하나 더 둘 때", size=11.5, ha="left", weight="bold")
    for y in apps(d, 1.5):
        d.arrow(15.4, y, 28.6, 17.4 + (y - 17.4) * 0.25, color=P["orange"])
    d.box(29.0, 12.4, 12.5, 10.0, P["purple"], ec=P["orange"], lw=2.2)
    d.text(35.25, 17.4, "PostgreSQL\n(한도 100)", size=10.5)
    d.text(22.2, 8.6, "연결 200개", size=10.5, color=P["orange"])
    for y in apps(d, 47.0):
        d.arrow(60.9, y, 69.6, 17.4 + (y - 17.4) * 0.25, color=P["edge"])
    d.text(65.4, 8.6, "200개", size=10.5, color=P["dim"])
    d.box(70.0, 12.4, 11.0, 10.0, P["chip"], ec=P["accent"], lw=2.2)
    d.text(75.5, 17.4, "PgBouncer\n(풀 5)", size=10.5)
    d.arrow(81.4, 17.4, 87.0, 17.4)
    d.text(84.2, 19.4, "5개", size=10.5, color=P["accent"])
    d.box(87.4, 12.4, 11.6, 10.0, P["purple"])
    d.text(93.2, 17.4, "PostgreSQL\n(한도 100)", size=10.5)


diagram("54-middle-pool", draw, w=11, h=3.75, xmax=100, ymax=34)
