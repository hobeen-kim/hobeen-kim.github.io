"""CH7 2절 쓰기 패턴 비교: Write-Through(동기)와 Write-Behind(비동기) (light/dark PNG)."""
from _common import diagram

TOP = 44


def head(d, x, title, fc, w=13):
    P = d.P
    d.box(x - w / 2, TOP, w, 5.5, P[fc])
    d.text(x, TOP + 2.75, title, size=9.8, weight="bold")
    d.ax.plot([x, x], [TOP - 0.5, 3], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


def msg(d, x1, x2, y, label, reply=False, color=None, size=8.8, lx=None):
    P = d.P
    if reply:
        d.arrow(x1, y, x2, y, color=color or P["dim"], lw=1.4, ls="--")
    else:
        d.arrow(x1, y, x2, y, color=color or P["accent"])
    d.text(lx if lx is not None else (x1 + x2) / 2, y + 1.5, label, size=size, color=color)


def note(d, x, y, w, s, color=None, ec=None):
    P = d.P
    d.box(x - w / 2, y - 2, w, 4, P["chip"], ec=ec or P["edge"], lw=1.1)
    d.text(x, y, s, size=8.6, color=color)


def draw(d):
    P = d.P
    ax = d.ax
    # 왼쪽: Write-Through
    d.text(2, 52.5, "Write-Through (동기)", size=10.5, weight="bold", ha="left", color=P["accent"])
    a, db, c = 8, 25, 42
    head(d, a, "앱", "blue")
    head(d, db, "DB", "green")
    head(d, c, "Redis", "brown")
    msg(d, a, db, 38, "UPDATE users ...")
    msg(d, db, a, 33, "OK", reply=True)
    msg(d, a, c, 27, "SET user:42 {...}", lx=33.5)
    msg(d, c, a, 22, "OK", reply=True, lx=33.5)
    note(d, a + 4, 15, 16, "쓰기 완료 응답")
    ax.plot([2, 2], [38, 15], color=P["violet"], lw=2.2, zorder=3)
    d.text(1, 11, "응답까지\nDB + 캐시", size=8.4, color=P["violet"], ha="left")

    ax.plot([50, 50], [3, 54], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: Write-Behind
    d.text(53, 52.5, "Write-Behind (비동기)", size=10.5, weight="bold", ha="left", color=P["orange"])
    a2, c2, q2, db2 = 58, 71, 84, 95
    head(d, a2, "앱", "blue", w=10)
    head(d, c2, "Redis", "brown", w=10)
    head(d, q2, "큐·워커", "purple", w=10)
    head(d, db2, "DB", "green", w=8)
    msg(d, a2, c2, 38, "SET user:42")
    msg(d, c2, a2, 33, "OK", reply=True)
    msg(d, a2, q2, 27, "변경 이벤트 발행", lx=77.5)
    note(d, a2 + 2, 21, 12, "즉시 응답")
    msg(d, q2, db2, 13, "나중에\nUPDATE", size=8.4)
    note(d, (c2 + q2) / 2 + 2, 6, 25, "DB 반영 전 장애: 유실 위험", color=P["orange"], ec=P["orange"])


diagram("07-write-patterns", draw, w=13, h=7.15, xmax=100, ymax=55)
