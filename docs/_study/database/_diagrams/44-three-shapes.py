"""44장 2절: 느린 까닭 세 가지. 한 번에 많이 읽는 쿼리, 같은 것을 여러 번 읽는 쿼리, 락을 기다리는 쿼리의 시간이 쓰인 모양 (light/dark PNG).

막대의 길이는 셋을 같게 맞추었다. 청록으로 칠한 곳이 읽거나 고친 시간이고, 점선으로 비운 곳이 기다린 시간이다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, W, H = 27, 58, 4.6


def draw(d):
    P = d.P
    rows = [("최근 주문 목록", "18.2초", "세 테이블 280만 행을 한 번씩"),
            ("상품 20개의 마지막 주문", "4.6초", "order_item 150만 행을 스무 번"),
            ("재고 하나 줄이기", "3.3초", "기다리다가 1행")]
    for k, (name, sec, what) in enumerate(rows):
        y = 24.6 - k * 9.6
        d.text(X0 - 2, y + H / 2, name, size=11, ha="right")
        d.text(X0 + W + 2, y + H / 2, sec, size=11, ha="left")
        if k == 0:
            d.ax.add_patch(Rectangle((X0, y), W, H, facecolor=P["accent"], alpha=0.38, edgecolor="none", zorder=2))
            d.ax.add_patch(Rectangle((X0, y), W, H, facecolor="none", edgecolor=P["accent"], lw=2.0, zorder=3))
        elif k == 1:
            step = W / 20
            for i in range(20):
                d.ax.add_patch(Rectangle((X0 + i * step, y), step * 0.78, H, facecolor=P["accent"], alpha=0.38, edgecolor="none", zorder=2))
                d.ax.add_patch(Rectangle((X0 + i * step, y), step * 0.78, H, facecolor="none", edgecolor=P["accent"], lw=1.2, zorder=3))
        else:
            d.ax.add_patch(Rectangle((X0, y), W - 0.9, H, facecolor=P["bg"], edgecolor=P["edge"], lw=1.3, ls=(0, (4, 3)), zorder=2))
            d.ax.add_patch(Rectangle((X0 + W - 0.9, y), 0.9, H, facecolor=P["accent"], edgecolor=P["accent"], lw=1.0, zorder=3))
            d.text(X0 + W / 2, y + H / 2, "락을 기다린다", size=10.5, color=P["dim"])
        d.text(X0, y - 1.9, what, size=10, color=P["dim"], ha="left")


diagram("44-three-shapes", draw, w=10, h=3.1, xmax=100, ymax=31)
