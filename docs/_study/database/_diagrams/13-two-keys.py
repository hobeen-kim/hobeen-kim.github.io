"""13장 1절: 재고 하나로 세운 줄과, 종류로 먼저 세우고 그 안에서 재고로 세운 줄 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

PRODUCT = [("토마토 모종", "모종", 480), ("고추 모종", "모종", 300), ("상추 모종", "모종", 650), ("딸기 모종", "모종", 40),
           ("퇴비 20kg", "비료", 120), ("요소 비료 20kg", "비료", 35), ("모종삽", "도구", 80), ("물뿌리개", "도구", 0)]
GAP = 1.5  # 종류가 바뀌는 자리를 띄운다


def panel(d, x, top, title, rows, split):
    P = d.P
    d.text(x, top + 1.5, title, size=10.5, ha="left")
    y, before = top - ROW_H, None
    for name, kind, stock in rows:
        if split and before not in (None, kind):
            y -= GAP
        cell(d, x, y, 7, kind, P["blue"])
        cell(d, x + 7, y, 14, name, P["blue"])
        long = 17 * stock / 650
        d.ax.add_patch(Rectangle((x + 22, y + 0.7), max(long, 0.25), ROW_H - 1.4, facecolor=P["accent"], edgecolor="none", zorder=2))
        d.text(x + 22 + max(long, 0.25) + 0.7, y + ROW_H / 2 - 0.1, str(stock), size=9.5, ha="left")
        before = kind
        y -= ROW_H


def draw(d):
    top = 32.6
    panel(d, 1, top, "ORDER BY stock", sorted(PRODUCT, key=lambda r: r[2]), split=False)
    panel(d, 54, top, "ORDER BY kind, stock", sorted(PRODUCT, key=lambda r: (r[1], r[2])), split=True)


diagram("13-two-keys", draw, w=10, h=3.6, xmax=100, ymax=36)
