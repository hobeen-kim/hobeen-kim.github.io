"""11장 4절: 소라가 서버마다 들어가 맞추던 때와, 적어 두면 쿠버네티스가 세 서버를 맞추는 때 (light/dark PNG)."""
from _common import diagram

SERVERS = [("서버 1", 29), ("서버 2", 16), ("서버 3", 3)]


def server(d, x, y, name):
    P = d.P
    d.box(x, y, 16, 10, P["chip"])
    d.text(x + 8, y + 7.9, name, size=9.5)
    d.box(x + 2, y + 1.3, 12, 4.7, P["blue"])
    d.text(x + 8, y + 3.7, "farm-api", size=9.5)


def draw(d):
    P = d.P
    d.text(20.5, 44.5, "사람이 맞출 때", size=11.5)
    d.box(1.5, 16.5, 10, 9, P["gray"])
    d.text(6.5, 21, "소라", size=11)
    for name, y in SERVERS:
        server(d, 24, y, name)
        d.arrow(11.9, 21 + (y - 16) * 0.12, 23.7, y + 5)
    d.text(14.4, 31.5, "들어가서\n명령한다", size=9.5, color=P["dim"])

    d.ax.plot([43.5, 43.5], [2, 46], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)

    d.text(73, 44.5, "적어 두고 맡길 때", size=11.5)
    d.box(47, 16.5, 9, 9, P["gray"])
    d.text(51.5, 21, "소라", size=11)
    d.box(63.5, 10.5, 12, 21, P["purple"])
    d.text(69.5, 28.6, "쿠버네티스", size=10.5)
    d.box(64.9, 12, 9.2, 13.6, P["bg"])
    d.text(69.5, 18.8, "farm-api\n수 3\n판 1.0", size=9.5)
    d.arrow(56.4, 21, 63.2, 21)
    d.text(59.7, 25.2, "한 번\n적는다", size=9.5, color=P["dim"])
    for name, y in SERVERS:
        server(d, 82.5, y, name)
        d.arrow(75.9, 21 + (y - 16) * 0.35, 82.2, y + 5, style="<|-|>")
    d.text(74.2, 36, "쉬지 않고\n견준다", size=9.5, color=P["dim"])


diagram("11-hand-vs-written", draw, w=11, h=5.1, ymax=47)
