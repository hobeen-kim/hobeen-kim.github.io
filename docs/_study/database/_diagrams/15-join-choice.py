"""15장: 옵티마이저가 조인 알고리즘을 고르는 대략의 기준 (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, hw, hh, s, size=9.4):
    P = d.P
    d.ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                           closed=True, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=2))
    d.text(cx, cy, s, size=size)


def leaf(d, x, y, w, h, title, sub, fc):
    P = d.P
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h / 2 + (1.4 if sub else 0), title, size=10.5)
    if sub:
        d.text(x + w / 2, y + h / 2 - 1.8, sub, size=8.8, color=P["dim"])


def draw(d):
    P = d.P
    d.box(40, 46, 20, 5, P["gray"])
    d.text(50, 48.5, "JOIN 쿼리", size=10.5)
    d.arrow(50, 45.6, 50, 42.9)

    diamond(d, 50, 37.5, 22, 5.2, "조인 키에 인덱스가 있고\n바깥 행이 적은가?")
    d.arrow(28, 37.5, 23.6, 37.5)
    d.text(25.8, 39.3, "예", size=9.5, color=P["accent"])
    leaf(d, 2, 33, 21, 9, "Nested Loop", "인덱스 룩업", P["blue"])

    d.arrow(50, 32.3, 50, 29)
    d.text(53.5, 30.6, "아니오", size=9.5, color=P["dim"])
    diamond(d, 50, 24.3, 15, 4.5, "등호(=) 조인인가?")
    d.arrow(65, 24.3, 76.4, 24.3)
    d.text(70.7, 26.1, "아니오(범위)", size=9.5, color=P["dim"])
    leaf(d, 77, 19.8, 21, 9, "Nested Loop", "Oracle은 Sort-Merge도", P["blue"])

    d.arrow(50, 19.8, 50, 16.6)
    d.text(52, 18.2, "예", size=9.5, color=P["accent"])
    diamond(d, 50, 11.5, 19, 5, "빌드 쪽이 메모리에\n들어가는가?")
    d.arrow(31, 11.5, 23.6, 11.5)
    d.text(27.3, 13.3, "예", size=9.5, color=P["accent"])
    leaf(d, 2, 7, 21, 9, "Hash Join", "", P["purple"])
    d.arrow(69, 11.5, 73.6, 11.5)
    d.text(71.3, 13.3, "아니오", size=9.5, color=P["dim"])
    d.box(74, 3, 25, 15, P["brown"])
    d.text(86.5, 13.6, "Sort-Merge Join", size=10.5)
    d.text(86.5, 10.2, "PostgreSQL · Oracle", size=8.8, color=P["dim"])
    d.text(86.5, 6.4, "MySQL: 디스크를 쓰는\nHash Join", size=8.8, color=P["dim"])


diagram("15-join-choice", draw, w=12, h=6.2, xmax=100, ymax=52)
