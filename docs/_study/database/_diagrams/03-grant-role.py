"""3장: DBA가 역할에 권한을 묶어 주고, 사용자에게 역할을 주고, 필요하면 회수하는 흐름."""
from _common import diagram


def draw(d):
    P = d.P
    # DBA
    d.box(2, 17, 14, 12, P["gray"])
    d.text(9, 23, "DBA\n(관리자)", size=11, weight="bold")
    # 역할
    d.box(28, 16, 20, 14, P["purple"])
    d.text(38, 25.3, "역할 read_only", size=11, weight="bold")
    d.text(38, 20.3, "SELECT 권한 묶음", size=9.5, color=P["dim"])
    d.arrow(16.4, 23, 27.6, 23)
    d.text(22, 25.6, "GRANT", size=9, color=P["accent"])
    # 사용자
    d.box(60, 30, 13, 8, P["blue"])
    d.text(66.5, 34, "user1", size=11)
    d.box(60, 8, 13, 8, P["blue"])
    d.text(66.5, 12, "user2", size=11)
    d.arrow(48.4, 25, 59.6, 33)
    d.arrow(48.4, 21, 59.6, 13)
    d.text(51, 30.6, "GRANT", size=9, color=P["accent"])
    d.text(51, 15.4, "GRANT", size=9, color=P["accent"])
    # 테이블
    d.box(84, 16, 14, 14, P["green"])
    d.text(91, 24.5, "employees", size=10.5, weight="bold")
    d.text(91, 20.2, "테이블", size=9.5, color=P["dim"])
    d.arrow(73.4, 34, 83.6, 26)
    d.arrow(73.4, 12, 83.6, 20)
    d.text(80.5, 32.2, "SELECT", size=9, color=P["accent"])
    d.text(80.5, 13.4, "SELECT", size=9, color=P["accent"])
    # 회수
    d.arrow(9, 29.4, 64, 38.4, color=P["orange"], rad=-0.25, ls="--")
    d.text(36, 45.6, "REVOKE read_only FROM user1", size=9, color=P["orange"])


diagram("03-grant-role", draw, w=12, h=5.76, xmax=100, ymax=48)
