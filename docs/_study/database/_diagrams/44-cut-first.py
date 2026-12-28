"""44장 5절: 다 잇고 나서 스무 건을 자르는 쿼리와, 스무 건을 먼저 고르고 잇는 쿼리가 단계마다 다루는 행의 수 (light/dark PNG).

띠의 두께가 행의 수다. shop_big에서 EXPLAIN ANALYZE로 읽은 값이고, 아래쪽은 idx_ordered가 있을 때다. 아래쪽 띠는 선보다 가늘어 2점짜리 선으로 그렸다.
"""
from matplotlib.patches import Polygon

from _common import diagram

X = [1, 21, 40, 59, 78, 99]            # 단계의 경계
FULL = 8.6 / 1_498_929                 # 행 하나의 두께


def band(d, y, steps, thin=0.42):
    """단계마다 (이름, 행의 수)를 받아 띠를 그린다. y는 띠의 가운데다."""
    P = d.P
    up, down = [], []
    for k, (_, n) in enumerate(steps):
        h = max(n * FULL, thin) / 2
        up += [(X[k] + (1.6 if k else 0), y + h), (X[k + 1] - 1.6 if k < len(steps) - 1 else X[k + 1], y + h)]
        down += [(X[k] + (1.6 if k else 0), y - h), (X[k + 1] - 1.6 if k < len(steps) - 1 else X[k + 1], y - h)]
    d.ax.add_patch(Polygon(up + down[::-1], closed=True, facecolor=P["accent"], alpha=0.38, edgecolor="none", zorder=2))
    d.ax.add_patch(Polygon(up + down[::-1], closed=True, facecolor="none", edgecolor=P["accent"], lw=1.6, zorder=3))
    for k, (name, n) in enumerate(steps):
        x = (X[k] + X[k + 1]) / 2
        big = n * FULL > 3
        d.text(x, y + 6.3, name, size=10.5)
        d.text(x, y if big else y + 1.9, f"{n:,}행", size=11)


def draw(d):
    P = d.P
    d.text(1, 34.6, "다 잇고 나서 자르기", size=11.5, ha="left")
    band(d, 24.4, [("주문과 회원 잇기", 1_000_000), ("상품 잇기", 1_498_929), ("주문마다 묶기", 1_000_000),
                   ("시각으로 세우기", 1_000_000), ("자르기", 20)])
    d.ax.plot([1, 99], [16.2, 16.2], color=P["edge"], lw=0.8, alpha=0.6)
    d.text(1, 13.4, "먼저 자르고 잇기", size=11.5, ha="left")
    band(d, 3.6, [("스무 건 고르기", 20), ("회원 잇기", 20), ("상품 잇기", 27), ("주문마다 묶기", 20)])


diagram("44-cut-first", draw, w=10, h=3.7, xmax=100, ymax=37)
