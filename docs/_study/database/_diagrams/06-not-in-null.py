"""6장 8절 NOT IN과 NULL: 목록에 NULL이 하나라도 있으면 NOT IN은 참이 될 수 없다 (light/dark PNG).

위: 운영팀(40)이 NOT IN을 통과하지 못하는 과정. 아래: NOT EXISTS는 행이 없으면 참이다.
"""
import matplotlib.pyplot as plt

from _common import diagram


def mono():
    return ["Menlo"] + list(plt.rcParams["font.family"])


def draw(d):
    P = d.P
    # 위: NOT IN
    d.ax.text(2.0, 33.0, "40 NOT IN (10, 20, 30, NULL, 10)", fontsize=10.5,
              family=mono(), color=P["text"], ha="left", va="center", zorder=5,
              fontweight="bold")
    d.text(33.0, 33.0, "← 괄호 안은 서브쿼리 결과(직원들의 dept_id)", size=9, ha="left",
           color=P["dim"])
    terms = [("40 <> 10", "참", False), ("40 <> 20", "참", False),
             ("40 <> 30", "참", False), ("40 <> NULL", "UNKNOWN", True),
             ("40 <> 10", "참", False)]
    x = 2.0
    w = 10.6
    y = 25.0
    for k, (expr, val, bad) in enumerate(terms):
        if bad:
            d.box(x, y - 3.2, w, 6.4, P["brown"], ec=P["orange"], lw=1.8)
        else:
            d.box(x, y - 3.2, w, 6.4, P["chip"], ec=P["edge"], lw=1.1)
        d.ax.text(x + w / 2, y + 1.3, expr, fontsize=9, family=mono(),
                  color=P["text"], ha="center", va="center", zorder=5)
        d.text(x + w / 2, y - 1.6, val, size=9.5, weight="bold",
               color=P["orange"] if bad else P["accent"])
        if k < len(terms) - 1:
            d.text(x + w + 1.8, y, "AND", size=8.5, color=P["dim"])
        x += w + 3.6
    d.arrow(x - 1.2, y, x + 3.0, y, color=P["edge"], lw=1.4)
    d.box(x + 3.4, y - 3.2, 11.0, 6.4, P["brown"], ec=P["orange"], lw=1.8)
    d.text(x + 8.9, y + 1.3, "전체", size=9, color=P["dim"])
    d.text(x + 8.9, y - 1.6, "UNKNOWN", size=9.5, weight="bold", color=P["orange"])
    d.arrow(x + 14.8, y, x + 18.2, y, color=P["edge"], lw=1.4)
    d.text(x + 19.0, y + 1.3, "WHERE", size=9, ha="left", color=P["dim"])
    d.text(x + 19.0, y - 1.6, "제외", size=10.5, ha="left", weight="bold",
           color=P["orange"])

    d.ax.plot([2.0, 98.0], [16.0, 16.0], color=P["edge"], lw=0.8, ls=":", zorder=1)

    # 아래: NOT EXISTS
    d.ax.text(2.0, 12.0, "NOT EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = 40)",
              fontsize=10.5, family=mono(), color=P["text"], ha="left",
              va="center", zorder=5, fontweight="bold")
    y = 4.5
    d.box(2.0, y - 3.0, 37.0, 6.0, P["chip"], ec=P["edge"], lw=1.1)
    d.text(20.5, y + 1.2, "dept_id가 40인 직원 행이 있나?", size=9.5)
    d.text(20.5, y - 1.5, "없음 (NULL 행은 = 40에 맞지 않을 뿐)", size=8.8, color=P["dim"])
    d.arrow(39.6, y, 45.0, y, color=P["edge"], lw=1.4)
    d.box(45.4, y - 3.0, 15.0, 6.0, P["blue"], ec=P["accent"], lw=1.8)
    d.text(52.9, y + 1.2, "NOT EXISTS", size=9, color=P["dim"])
    d.text(52.9, y - 1.5, "참", size=10, weight="bold", color=P["accent"])
    d.arrow(61.0, y, 66.0, y, color=P["edge"], lw=1.4)
    d.text(66.8, y + 1.2, "WHERE", size=9, ha="left", color=P["dim"])
    d.text(66.8, y - 1.5, "남김 (운영팀)", size=10.5, ha="left", weight="bold",
           color=P["accent"])


diagram("06-not-in-null", draw, w=12.5, h=4.6, xmax=100, ymax=36.8)
