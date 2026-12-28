"""23장 2절: OVER의 괄호에 무엇을 적느냐에 따라 창이 달라지는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, badge, cell, diagram

DEPTS = [[("소라", "430"), ("하은", "350")],
         [("준호", "380"), ("도윤", "320"), ("민서", "320")],
         [("서연", "360"), ("지우", "300")]]
RANKS = [[1, 2], [1, 2, 2], [1, 2]]
W1, W2 = 9, 8


def rows(d, x, top, gap, ranks=False):
    """부서 사이를 gap만큼 띄워 행을 늘어놓고, 부서마다 (위, 아래)를 돌려준다."""
    y, spans = top, []
    for k, dept in enumerate(DEPTS):
        hi = y
        for r, (name, salary) in enumerate(dept):
            y -= ROW_H
            cell(d, x, y, W1, name, d.P["blue"])
            cell(d, x + W1, y, W2, salary, d.P["blue"])
            if ranks:
                badge(d, x + W1 + W2 + 3.2, y + ROW_H / 2, RANKS[k][r])
        spans.append((hi, y))
        y -= gap
    return spans


def window(d, x, hi, lo):
    pad = 0.75
    d.ax.add_patch(Rectangle((x - pad, lo - pad), W1 + W2 + 2 * pad, hi - lo + 2 * pad, facecolor="none",
                             edgecolor=d.P["accent"], linewidth=2.4, zorder=6))


def draw(d):
    top = 31.0
    panels = [(3, "OVER ()", False), (37, "PARTITION BY dept_id", False),
              (71, "PARTITION BY dept_id\nORDER BY salary DESC", True)]
    for k, (x, title, ranks) in enumerate(panels):
        d.text(x - 0.7, top + 3.4, title, size=10, ha="left")
        if k == 0:
            spans = rows(d, x, top, 0)
            window(d, x, spans[0][0], spans[-1][1])
        else:
            for hi, lo in rows(d, x, top, 2.3, ranks):
                window(d, x, hi, lo)


diagram("23-windows", draw, w=10, h=3.7, xmax=100, ymax=37)
