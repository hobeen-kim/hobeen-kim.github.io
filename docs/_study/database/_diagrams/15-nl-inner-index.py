"""15장: Nested Loop에서 안쪽 테이블에 인덱스가 있을 때와 없을 때 (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, hw, hh, s, size=9.5):
    P = d.P
    d.ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                           closed=True, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=2))
    d.text(cx, cy, s, size=size)


def draw(d):
    P = d.P
    d.box(34, 39, 32, 5.5, P["blue"])
    d.text(50, 41.75, "employees (드라이빙 테이블)", size=10.5)
    d.arrow(50, 38.6, 50, 35.4)
    d.box(40, 30, 20, 5, P["purple"])
    d.text(50, 32.5, "각 행마다", size=10.5)
    d.arrow(50, 29.6, 50, 27.2)
    diamond(d, 50, 22, 19, 5, "departments에\n인덱스가 있는가?")

    # 있음
    d.arrow(31, 22, 22, 17.2)
    d.text(24.5, 21.6, "있음", size=9.5, color=P["accent"])
    d.box(3, 9, 28, 8, P["green"], ec=P["accent"], lw=2.0)
    d.text(17, 14.6, "인덱스 룩업  O(log N)", size=10.5)
    d.text(17, 11.2, "루트에서 리프까지 몇 페이지", size=9, color=P["dim"])
    # 없음
    d.arrow(69, 22, 78, 17.2, color=P["orange"])
    d.text(75.5, 21.6, "없음", size=9.5, color=P["orange"])
    d.box(69, 9, 28, 8, P["brown"])
    d.text(83, 14.6, "풀 스캔  O(N)", size=10.5)
    d.text(83, 11.2, "안쪽 테이블 전체를 매번", size=9, color=P["dim"])

    d.box(38, 1, 24, 5, P["gray"])
    d.text(50, 3.5, "매칭 행 반환", size=10.5)
    d.arrow(31.5, 11, 37.5, 4.5)
    d.arrow(68.5, 11, 62.5, 4.5)


diagram("15-nl-inner-index", draw, w=12, h=5.4, xmax=100, ymax=46)
