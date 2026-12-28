"""56장 3절: 12월만 묻는 쿼리는 파티션 하나를, 회원으로 묻는 쿼리는 파티션마다 인덱스를 따로 읽는다 (light/dark PNG)."""
from matplotlib.patches import Polygon, Rectangle

from _common import diagram

PARTS = ("10월", "11월", "12월", "1월")


def draw(d):
    P = d.P
    xs = [42 + i * 14.6 for i in range(4)]

    # 위: 날짜 조건. 12월 파티션만 읽는다
    d.box(1, 22.6, 25, 10, P["gray"], lw=1.2)
    d.text(13.5, 27.6, "12월에 4번 상품을\n몇 번 보았나", size=10.5)
    for x, name in zip(xs, PARTS):
        hot = name == "12월"
        d.box(x, 21.6, 12.6, 12, P["blue"] if hot else P["bg"], ec=P["accent"] if hot else P["edge"], lw=2.4 if hot else 1.0)
        d.text(x + 6.3, 27.6, name + ("\n모두 읽음" if hot else "\n건너뜀"), size=10, color=None if hot else P["dim"])
    d.path([(26.4, 27.6), (33.8, 27.6), (33.8, 37), (xs[2] + 6.3, 37), (xs[2] + 6.3, 34.2)])

    # 아래: 회원 조건. 파티션마다 인덱스를 따로 내려간다
    d.box(1, 4, 25, 10, P["gray"], lw=1.2)
    d.text(13.5, 9, "회원 1042번이\n본 상품", size=10.5)
    d.ax.plot([33.8, 33.8], [9, 17.6], color=P["accent"], lw=1.8, zorder=4)
    d.ax.plot([26.4, 33.8], [9, 9], color=P["accent"], lw=1.8, zorder=4)
    d.ax.plot([33.8, xs[3] + 6.3], [17.6, 17.6], color=P["accent"], lw=1.8, zorder=4)
    for x, name in zip(xs, PARTS):
        d.box(x, 1, 12.6, 13.6, P["blue"], ec=P["accent"], lw=2.4)
        d.ax.add_patch(Polygon([(x + 6.3, 12.4), (x + 2.4, 5.6), (x + 10.2, 5.6)], closed=True, facecolor=P["green"],
                               edgecolor=P["edge"], lw=1.2, zorder=3))
        d.text(x + 6.3, 7.4, "인덱스", size=8.5)
        d.text(x + 6.3, 3.4, name, size=10)
        d.arrow(x + 6.3, 17.8, x + 6.3, 13.0)


diagram("56-pruning", draw, w=10, h=3.8, xmax=100, ymax=38)
