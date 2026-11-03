"""6장 1절: 서브쿼리가 들어가는 세 자리, SELECT 절(스칼라), FROM 절(인라인 뷰), WHERE 절(중첩) (light/dark PNG)."""
import matplotlib.pyplot as plt

from _common import diagram

MONO = "Menlo"


def mono():
    return [MONO] + list(plt.rcParams["font.family"])


ROWS = [
    ("SELECT emp_name,", "(SELECT dept_name FROM departments ...)", "blue",
     "스칼라 서브쿼리", "값 하나 (한 행, 한 컬럼)"),
    ("FROM", "(SELECT dept_id, AVG(salary) ... GROUP BY dept_id)", "green",
     "인라인 뷰", "임시 테이블처럼 쓰는 결과"),
    ("WHERE salary >", "(SELECT AVG(salary) FROM employees)", "purple",
     "중첩 서브쿼리", "조건에 쓸 값이나 목록"),
]


def draw(d):
    P = d.P
    ys = [22.0, 13.5, 5.0]
    bx = 17.0
    lx = 70.0
    for (prefix, sub, color, name, role), y in zip(ROWS, ys):
        d.ax.text(3.0, y, prefix, fontsize=10, family=mono(), color=P["text"],
                  ha="left", va="center", zorder=5, fontweight="bold")
        w = 0.62 * len(sub) + 2.4
        d.box(bx, y - 2.3, w, 4.6, P[color], ec=P["accent"], lw=1.6)
        d.ax.text(bx + 1.2, y, sub, fontsize=9.2, family=mono(), color=P["text"],
                  ha="left", va="center", zorder=5)
        ax0 = bx + w + 0.8
        if name == "인라인 뷰":
            d.ax.text(ax0, y, "sub", fontsize=10, family=mono(), color=P["text"],
                      ha="left", va="center", zorder=5, fontweight="bold")
            ax0 += 3.6
        d.arrow(ax0, y, lx - 0.8, y, color=P["edge"], lw=1.4)
        d.box(lx, y - 3.0, 27.5, 6.0, P["chip"], ec=P["edge"], lw=1.2)
        d.text(lx + 13.75, y + 1.2, name, size=10.5, weight="bold")
        d.text(lx + 13.75, y - 1.4, role, size=9, color=P["dim"])


diagram("06-subquery-positions", draw, w=12.5, h=3.45, xmax=100, ymax=27.6)
