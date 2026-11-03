"""CH7 3절 캐시 스탬피드: TTL 만료 순간 요청이 모두 DB로 가는 모습과 SET NX 락으로 막는 모습 (light/dark PNG)."""
from _common import diagram

TOP = 41


def head(d, x, title, fc, w=11):
    P = d.P
    d.box(x - w / 2, TOP, w, 5, P[fc])
    d.text(x, TOP + 2.5, title, size=9.4, weight="bold")
    d.ax.plot([x, x], [TOP - 0.5, 2], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


def msg(d, x1, x2, y, label, reply=False, color=None, lw=None, lx=None, size=8.5):
    P = d.P
    if reply:
        d.arrow(x1, y, x2, y, color=color or P["dim"], lw=lw or 1.4, ls="--")
    else:
        d.arrow(x1, y, x2, y, color=color or P["accent"], lw=lw or 1.8)
    d.text(lx if lx is not None else (x1 + x2) / 2, y + 1.4, label, size=size, color=color)


def note(d, x, y, w, s, color=None, ec=None, size=8.4):
    P = d.P
    d.box(x - w / 2, y - 1.9, w, 3.8, P["chip"], ec=ec or P["edge"], lw=1.1)
    d.text(x, y, s, size=size, color=color)


def draw(d):
    P = d.P
    # 왼쪽: 해결 전
    d.text(1, 48.5, "TTL 만료 순간: 요청이 모두 DB로", size=10.2, weight="bold", ha="left", color=P["orange"])
    r, c, db = 7, 25, 42
    head(d, r, "요청 1~1000", "blue", w=12)
    head(d, c, "Redis", "brown")
    head(d, db, "DB", "green")
    note(d, c, 36, 16, "TTL 만료: hot_key 없음")
    msg(d, r, c, 30, "GET hot_key ×1000")
    msg(d, c, r, 24, "nil ×1000 (동시 미스)", reply=True, color=P["orange"])
    msg(d, r, db, 17, "SELECT ... ×1000 (동시 쿼리)", color=P["orange"], lw=3.0, lx=33.5)
    note(d, db - 2, 9, 17, "DB 과부하 / 장애", color=P["orange"], ec=P["orange"])

    d.ax.plot([50, 50], [2, 50], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: SET NX 락
    d.text(52, 48.5, "SET NX 락: DB 조회는 1번만", size=10.2, weight="bold", ha="left", color=P["accent"])
    r1, r2, c2, db2 = 57, 70, 83, 95
    head(d, r1, "요청 1", "blue", w=9)
    head(d, r2, "요청 2~1000", "blue", w=11)
    head(d, c2, "Redis", "brown", w=9)
    head(d, db2, "DB", "green", w=8)
    msg(d, r1, c2, 37, "SET lock NX: 성공", lx=76)
    msg(d, r2, c2, 32.5, "SET lock NX: 실패", color=P["orange"], lx=76.5)
    msg(d, r1, db2, 27.5, "SELECT (1번만)", lx=88.5)
    msg(d, db2, r1, 23, "결과", reply=True, lx=88.5)
    msg(d, r1, c2, 18, "SET hot_key, 락 해제", lx=76.5)
    note(d, r2, 13, 11, "50ms 대기")
    msg(d, r2, c2, 8.5, "GET hot_key", lx=76.5)
    msg(d, c2, r2, 4, "값 (캐시 히트)", reply=True, color=P["accent"], lx=76.5)


diagram("07-stampede", draw, w=13, h=6.6, xmax=100, ymax=51)
