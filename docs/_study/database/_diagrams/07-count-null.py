"""7장 3절 COUNT(*), COUNT(salary), COUNT(DISTINCT dept_id)가 각각 어떤 행을 세는지 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

ROWS = [
    ("김민준", "10", "6,000,000"),
    ("이서연", "10", "5,200,000"),
    ("박도윤", "10", "5,200,000"),
    ("최지우", "20", "3,800,000"),
    ("정하준", "20", "2,900,000"),
    ("강서아", "20", "NULL"),
    ("윤시우", "NULL", "4,500,000"),
]

# (COUNT(*), COUNT(salary), COUNT(DISTINCT dept_id)) 행마다 셈 여부와 안 셀 때 이유
MARKS = [
    ((True, ""), (True, ""), (True, "새 값 10")),
    ((True, ""), (True, ""), (False, "중복")),
    ((True, ""), (True, ""), (False, "중복")),
    ((True, ""), (True, ""), (True, "새 값 20")),
    ((True, ""), (True, ""), (False, "중복")),
    ((True, ""), (False, "NULL"), (False, "중복")),
    ((True, ""), (True, ""), (False, "NULL")),
]


def draw(d):
    P = d.P
    ax = d.ax
    cols = [(57, "COUNT(*)"), (73, "COUNT(salary)"), (90, "COUNT(DISTINCT\ndept_id)")]

    # 머리칸
    d.text(8, 51.5, "emp_name", size=9.5, color=P["dim"])
    d.text(20, 51.5, "dept_id", size=9.5, color=P["dim"])
    d.text(33, 51.5, "salary", size=9.5, color=P["dim"])
    for x, label in cols:
        d.box(x - 7.5, 48.6, 15, 6.0, P["purple"])
        d.text(x, 51.6, label, size=9.5, weight="bold")

    for i, (name, dept, sal) in enumerate(ROWS):
        y = 43 - i * 5.6
        d.box(2, y - 2.2, 39, 4.4, P["gray"] if "NULL" not in (dept, sal) else P["brown"])
        d.text(8, y, name, size=10)
        d.text(20, y, dept, size=10, color=P["orange"] if dept == "NULL" else P["text"])
        d.text(33, y, sal, size=10, color=P["orange"] if sal == "NULL" else P["text"])
        for (x, _), (counted, why) in zip(cols, MARKS[i]):
            if counted:
                ax.add_patch(Circle((x - (2.2 if why else 0), y), 1.25,
                                    facecolor=P["accent"], edgecolor=P["accent"], zorder=5))
            else:
                ax.add_patch(Circle((x - 2.2, y), 1.25, facecolor="none",
                                    edgecolor=P["edge"], lw=1.4, zorder=5))
            if why:
                d.text(x + 0.2, y, why, size=8.5, ha="left",
                       color=P["accent"] if counted else P["dim"])

    # 합계
    ty = 43 - 7 * 5.6 - 0.6
    ax.plot([2, 98], [ty + 2.9, ty + 2.9], color=P["edge"], lw=1.2)
    d.text(21.5, ty, "결과", size=10.5, weight="bold", color=P["dim"])
    for (x, _), n in zip(cols, ("7", "6", "2")):
        d.text(x, ty, n, size=13, weight="bold", color=P["accent"])


diagram("07-count-null", draw, w=12, h=6.6, xmax=100, ymax=55)
