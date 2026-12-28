"""23장 3절: 월급이 같은 두 사람에게 세 순위 함수가 주는 번호 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

NAMES = ["소라", "준호", "서연", "하은", "도윤", "민서", "지우"]
ROWS = [("salary", ["430", "380", "360", "350", "320", "320", "300"]),
        ("ROW_NUMBER", ["1", "2", "3", "4", "5", "6", "7"]),
        ("RANK", ["1", "2", "3", "4", "5", "5", "7"]),
        ("DENSE_RANK", ["1", "2", "3", "4", "5", "5", "6"])]
X0, LW, CW = 2, 19, 11


def draw(d):
    P = d.P
    y = 18.8
    cell(d, X0, y, LW, "name", P["gray"], size=9.5)
    for i, n in enumerate(NAMES):
        cell(d, X0 + LW + i * CW, y, CW, n, P["gray"], size=10)
    for r, (label, values) in enumerate(ROWS):
        y -= ROW_H + (1.0 if r == 1 else 0)
        cell(d, X0, y, LW, label, P["gray"], size=9.5)
        for i, v in enumerate(values):
            cell(d, X0 + LW + i * CW, y, CW, v, P["blue"] if r else P["bg"], size=10.5 if r else 10)
    top = 18.8 + ROW_H
    d.ax.add_patch(Rectangle((X0 + LW + 4 * CW, y), 2 * CW, top - y, facecolor="none",
                             edgecolor=P["accent"], linewidth=2.4, zorder=6))
    d.text(X0 + LW + 5 * CW, y - 1.9, "월급이 같다", size=10, color=P["accent"])


diagram("23-three-ranks", draw, w=10, h=2.3, xmax=100, ymax=23.0)
