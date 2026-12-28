"""22장 5절: CTE를 그 자리에 풀어 넣을 때와 한 번 계산해 두고 두 번 읽을 때 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    top, h = 24.0, 7.0
    mid = 12.0  # 두 갈래의 가운데 높이

    # 왼쪽: 이름만 있고 실제로는 만들지 않는다
    d.text(1, top + 1.6, "풀어 넣기", size=10.5, ha="left")
    d.box(1, mid - h / 2, 12, h, P["blue"], r=0.02)
    d.text(7, mid, "orders\n100만 행", size=10)
    ax.add_patch(Rectangle((17.5, mid + 2.6), 13, 5.4, facecolor=P["bg"], edgecolor=P["edge"],
                           lw=1.2, ls=(0, (3, 3)), zorder=2))
    d.text(24, mid + 5.2, "brief", size=10, color=P["dim"])
    d.arrow(13.5, mid, 34.6, mid)
    d.text(24, mid - 2.2, "한 행만 읽는다", size=9.5, color=P["dim"])
    d.box(35, mid - h / 2, 11, h, P["gray"], r=0.02)
    d.text(40.5, mid, "900000번\n주문", size=10)

    # 오른쪽: 결과를 임시 테이블에 적어 두고 두 번 읽는다
    d.text(53, top + 1.6, "계산해 두기", size=10.5, ha="left")
    d.box(53, mid - h / 2, 11, h, P["blue"], r=0.02)
    d.text(58.5, mid, "orders\n100만 행", size=10)
    d.arrow(64.4, mid, 72.4, mid)
    d.text(68.3, mid + 1.9, "한 번 센다", size=9.5, color=P["dim"])
    d.box(73, mid - h / 2, 12, h, P["blue"], ec=P["accent"], lw=2.0, r=0.02)
    d.text(79, mid, "per_member\n27만 행", size=10)
    for y, s in ((mid + 6.2, "거르기"), (mid - 6.2, "최댓값")):
        d.arrow(85.4, mid, 89.7, y, lw=1.6)
        d.box(90, y - 2.6, 9, 5.2, P["gray"], r=0.02)
        d.text(94.5, y, s, size=10)


diagram("22-merge-or-store", draw, w=10, h=2.7, xmax=100, ymax=27)
