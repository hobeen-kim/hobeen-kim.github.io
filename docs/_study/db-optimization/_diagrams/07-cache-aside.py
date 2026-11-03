"""CH7 2절 Cache-Aside 읽기 흐름: 첫 요청은 캐시 미스, 다음 요청은 캐시 히트 (light/dark PNG)."""
from _common import diagram

XA, XC, XD = 14, 50, 86
TOP = 55


def head(d, x, title, sub, fc):
    P = d.P
    d.box(x - 10, TOP, 20, 7, P[fc])
    d.text(x, TOP + 4.6, title, size=10.5, weight="bold")
    d.text(x, TOP + 2.0, sub, size=8.3, color=P["dim"])
    d.ax.plot([x, x], [TOP - 0.5, 1], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


def msg(d, x1, x2, y, label, reply=False, color=None):
    P = d.P
    if reply:
        d.arrow(x1, y, x2, y, color=color or P["dim"], lw=1.4, ls="--")
    else:
        d.arrow(x1, y, x2, y, color=color or P["accent"])
    d.text((x1 + x2) / 2, y + 1.6, label, size=9, color=color)


def note(d, x, y, w, s):
    P = d.P
    d.box(x - w / 2, y - 2, w, 4, P["chip"], ec=P["edge"], lw=1.1)
    d.text(x, y, s, size=8.8)


def draw(d):
    P = d.P
    head(d, XA, "애플리케이션", "Application", "blue")
    head(d, XC, "Redis", "캐시", "brown")
    head(d, XD, "데이터베이스", "Database", "green")

    d.text(1, 51.5, "첫 요청", size=9, color=P["dim"], ha="left", weight="bold")
    msg(d, XA, XC, 48, "GET user:42")
    msg(d, XC, XA, 43, "nil (캐시 미스)", reply=True, color=P["orange"])
    msg(d, XA, XD, 37, "SELECT * FROM users WHERE id = 42")
    msg(d, XD, XA, 32, '{id:42, name:"홍길동"}', reply=True)
    msg(d, XA, XC, 26, 'SET user:42 {id:42, name:"홍길동"} EX 300')
    note(d, XA, 21, 16, "데이터 반환")

    d.ax.plot([1, 99], [17, 17], color=P["edge"], lw=0.8, zorder=1)
    d.text(1, 15, "다음 요청", size=9, color=P["dim"], ha="left", weight="bold")
    msg(d, XA, XC, 12, "GET user:42")
    msg(d, XC, XA, 7, '{id:42, name:"홍길동"} (캐시 히트)', reply=True, color=P["accent"])
    note(d, XA, 2.8, 22, "DB를 거치지 않고 반환")


diagram("07-cache-aside", draw, w=12, h=7.6, xmax=100, ymax=63)
