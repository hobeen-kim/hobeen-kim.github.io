"""CH52 4절 SSH 포트 전달로 방화벽을 지나는 DB 접속 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5


def draw(d):
    P = d.P

    # 단말
    d.box(1.5, 10.5, 19, 17, P["gray"])
    d.text(11, 23, "소라의 PC", size=SIZE + 0.5, weight="bold")
    d.text(11, 16, "자기 3306번에\n말을 건다", size=SIZE)

    # 방화벽
    d.box(34, 2, 12, 32, P["chip"], ec=P["accent"], lw=2.4)
    d.text(40, 31, "방화벽", size=SIZE + 0.5, weight="bold")

    # 서버 둘
    d.box(59.5, 10.5, 15, 17, P["blue"])
    d.text(67, 23, "web", size=SIZE + 0.5, weight="bold")
    d.text(67, 16, "sshd", size=SIZE)
    d.box(84, 10.5, 14.5, 17, P["green"])
    d.text(91.2, 23, "db", size=SIZE + 0.5, weight="bold")
    d.text(91.2, 16, "3306번", size=SIZE)

    # 겉은 SSH, 속은 DB 접속
    d.box(21.6, 13, 36.8, 12.4, P["purple"], lw=1.4)
    d.text(40, 22.6, "겉은 SSH (22번)", size=SIZE)
    d.text(40, 18.4, "속은 DB 접속", size=SIZE)
    d.arrow(22.6, 15.6, 57.6, 15.6, color=P["orange"])
    d.arrow(75, 15.6, 83.6, 15.6, color=P["orange"])

    # 곧장 가는 길은 막힌다
    d.path([(11, 10), (11, 5.4), (33.4, 5.4)], color=P["dim"], ls="--")
    d.text(22.6, 7.4, "db의 3306번으로 바로", size=SIZE - 1, color=P["dim"])
    d.text(40, 5.4, "막는다", size=SIZE)


diagram("52-port-forward", draw, w=11, h=4, ymax=36)
