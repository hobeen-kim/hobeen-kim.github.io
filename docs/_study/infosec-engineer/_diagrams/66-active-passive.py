"""CH66 1절 능동 모드와 수동 모드에서 두 연결이 방화벽을 지나는 방향 (light/dark PNG)."""
from _common import diagram

PORT_ACTIVE, PORT_PASSIVE = 220 * 256 + 211, 52 * 256 + 31
assert (PORT_ACTIVE, PORT_PASSIVE) == (56531, 13343)


def draw(d):
    P = d.P

    def panel(y, title, data):
        d.text(1, y + 23.4, title, size=12, weight="bold", ha="left")
        d.box(1, y, 21, 21, P["gray"])
        d.text(11.5, y + 16.6, "민지의 PC", size=11)
        d.box(44, y - 0.6, 12, 22.2, P["bg"], ec=P["accent"], lw=2.4)
        d.text(50, y + 23.6, "민지 쪽 방화벽", size=10.5, color=P["accent"])
        d.box(78, y, 21, 21, P["blue"])
        d.text(88.5, y + 16.6, "ftp 서버", size=11)
        d.text(11.5, y + 11.2, "아무 포트", size=10)
        d.text(88.5, y + 11.2, "21번", size=11)
        d.arrow(22.3, y + 11.2, 77.7, y + 11.2)
        d.text(33, y + 13.2, "제어 연결", size=10)
        data(y + 4.6)

    def active(y):
        d.text(11.5, y, f"{PORT_ACTIVE}번", size=11)
        d.text(88.5, y, "20번", size=11)
        d.arrow(77.7, y, 56.4, y, color=P["orange"])
        d.text(67, y + 2, "데이터 연결", size=10)
        d.text(50, y, "막힘", size=11, color=P["orange"], weight="bold")

    def passive(y):
        d.text(11.5, y, "아무 포트", size=10)
        d.text(88.5, y, f"{PORT_PASSIVE}번", size=11)
        d.arrow(22.3, y, 77.7, y)
        d.text(33, y + 2, "데이터 연결", size=10)

    panel(30, "능동 모드", active)
    panel(1.2, "수동 모드", passive)


diagram("66-active-passive", draw, w=10.5, h=5.8, ymax=56)
