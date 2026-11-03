"""CH8 2절 커넥션이 모두 빌려 나갔을 때: 대기, 반환 뒤 재사용, connectionTimeout 초과 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    reqs = [("요청 1", 40), ("요청 2", 30), ("요청 3", 13)]
    for name, y in reqs:
        d.box(2, y - 3, 14, 6, P["blue"])
        d.text(9, y, name, size=10, weight="bold")

    d.box(28, 24, 32, 23, P["gray"])
    d.text(44, 44.3, "커넥션 풀 (최대 2개)", size=9.6, weight="bold")
    d.box(33, 37.5, 22, 5, P["purple"])
    d.text(44, 40, "conn1 (사용 중)", size=9.2)
    d.box(33, 27.5, 22, 5, P["purple"])
    d.text(44, 30, "conn2 (사용 중)", size=9.2)

    d.box(82, 27, 16, 16, P["green"])
    d.text(90, 35, "DB", size=11, weight="bold")

    d.arrow(16, 40, 33, 40)
    d.text(24.5, 41.6, "빌림", size=8.8)
    d.arrow(16, 30, 33, 30)
    d.text(24.5, 31.6, "빌림", size=8.8)
    d.arrow(55, 40, 82, 37.5, color=P["dim"], lw=1.4)
    d.arrow(55, 30, 82, 32.5, color=P["dim"], lw=1.4)

    d.box(28, 8, 32, 10, P["chip"], ec=P["orange"], lw=1.6)
    d.text(44, 14.6, "대기: 유휴 커넥션 없음", size=9.4, color=P["orange"], weight="bold")
    d.text(44, 11, "요청 3은 반환을 기다린다", size=8.6, color=P["dim"])
    d.arrow(16, 13, 28, 13, color=P["orange"])

    d.arrow(56, 37.6, 58, 18.4, color=P["accent"], rad=-0.45, ls="--", lw=1.6)
    d.text(66.5, 27, "conn1 반환\n→ 요청 3이 재사용", size=8.6, color=P["accent"])

    d.arrow(60, 11, 66, 6.2, color=P["orange"])
    d.box(66, 1.5, 33, 8, P["chip"], ec=P["orange"], lw=1.6)
    d.text(82.5, 7.3, "connectionTimeout(기본 30초) 초과", size=8.6, color=P["orange"])
    d.text(82.5, 3.9, "SQLTransientConnectionException", size=8.4, color=P["orange"])


diagram("08-pool-wait", draw, w=12, h=5.88, xmax=100, ymax=49)
