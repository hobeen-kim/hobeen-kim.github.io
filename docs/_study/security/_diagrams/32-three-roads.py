"""새싹농장의 지도에 얹은 공격의 길: 들어온 길 셋과, 그 자리에 놓여 있던 열쇠 (light/dark PNG).

숫자는 이 스터디가 사슬 그림으로 끝까지 따라간 사고 가운데 공격자가 있던 스물세 건을 센 것이다.
길마다 적은 수는 6, 11, 6이고, 열쇠에 적은 수는 안에 놓인 열쇠를 가져간 사고 2, 11, 3이다.
"""
from importlib import import_module

from matplotlib.patches import Rectangle

from _common import diagram

base = import_module("01-saessak-map")
FONT = base.FONT


def draw(d):
    P = d.P
    base.draw(d)
    # 바탕의 짧은 "운영" 화살표는 작업용 서버까지 가는 화살표로 바꾼다
    d.ax.add_patch(Rectangle((85.0, 44.95), 2.0, 3.3, facecolor=P["bg"], edgecolor="none", zorder=4))

    def road(x1, y1, x2, y2):
        d.arrow(x1, y1, x2, y2, color=P["orange"], lw=3.4)

    def name(x, y, title, count, gap=1.9):
        d.text(x, y + gap, title, size=FONT, weight="bold", color=P["orange"])
        d.text(x, y - gap, count, size=FONT - 0.6, color=P["orange"])

    def key(x, y, count):
        """그 자리에 놓여 있던 열쇠"""
        d.box(x, y, 9.4, 3.4, P["bg"], ec=P["orange"], lw=2.0, r=0.05)
        d.text(x + 4.7, y + 1.7, f"열쇠 {count}건", size=FONT - 1.6, color=P["orange"], weight="bold")

    # 지도에 없던 상자: 소라가 데이터베이스를 볼 때 거치는 서버
    d.box(79, 35.0, 14, 5.6, P["blue"])
    d.text(86, 37.8, "작업용 서버", size=FONT)

    # 손님과 기기의 길
    road(15.9, 35.6, 42.6, 35.6)
    road(33.9, 26.4, 42.6, 26.4)
    road(33.9, 17.2, 42.6, 24.6)
    name(26.6, 35.6, "손님과 기기의 길", "사고 6건")
    # 코드의 길
    road(15.9, 51.4, 42.6, 51.4)
    road(52, 48.0, 52, 42.8)
    name(29.2, 51.4, "코드의 길", "사고 11건")
    # 운영의 길
    road(86, 48.0, 86, 41.0)
    name(70.4, 51.4, "운영의 길", "사고 6건", gap=1.3)

    # 놓여 있던 열쇠와, 그 열쇠가 연 문
    key(56.4, 46.4, 11)
    road(66.2, 46.6, 79.6, 32.4)
    key(56.4, 21.4, 2)
    road(66.2, 23.6, 75.6, 24.6)
    key(88.2, 33.0, 3)
    road(86, 34.6, 86, 32.4)


if __name__ == "__main__":
    diagram("32-three-roads", draw, **base.SIZE)
