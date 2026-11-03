"""CH8 2절 커넥션 풀의 동작: 미리 만들고, 빌려 주고, 돌려받아 다시 쓴다 (light/dark PNG)."""
from _common import diagram

XA, XP, XD = 14, 50, 86
TOP = 52


def msg(d, x1, x2, y, label, reply=False, color=None, lx=None):
    P = d.P
    if reply:
        d.arrow(x1, y, x2, y, color=color or P["dim"], lw=1.4, ls="--")
    else:
        d.arrow(x1, y, x2, y, color=color or P["accent"])
    d.text(lx if lx is not None else (x1 + x2) / 2, y + 1.5, label, size=9, color=color)


def draw(d):
    P = d.P
    for x, title, sub, fc in ((XA, "애플리케이션 스레드", "요청 처리", "blue"),
                              (XP, "커넥션 풀", "HikariCP", "purple"),
                              (XD, "데이터베이스", "Database", "green")):
        d.box(x - 11, TOP, 22, 7, P[fc])
        d.text(x, TOP + 4.6, title, size=10.3, weight="bold")
        d.text(x, TOP + 2.0, sub, size=8.3, color=P["dim"])
        d.ax.plot([x, x], [TOP - 0.5, 2], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)

    msg(d, XP, XD, 46.5, "애플리케이션 시작 시 커넥션 N개 미리 생성", color=P["violet"])
    msg(d, XA, XP, 39.5, "커넥션 요청 (getConnection)")
    msg(d, XP, XA, 34.5, "유휴 커넥션 반환 (즉시)", reply=True)
    msg(d, XA, XD, 28.5, "SQL 실행", lx=68)
    msg(d, XD, XA, 23.5, "결과 반환", reply=True, lx=68)
    msg(d, XA, XP, 17.5, "커넥션 반환 (close)")
    d.box(XP - 17, 7.5, 34, 6, P["chip"], ec=P["edge"], lw=1.1)
    d.text(XP, 11.6, "커넥션 재사용 가능 상태로 복귀", size=9)
    d.text(XP, 9.0, "close()는 실제로 연결을 끊지 않는다", size=8.2, color=P["dim"])


diagram("08-pool-lifecycle", draw, w=12, h=7.2, xmax=100, ymax=60)
