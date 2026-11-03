"""5장 2절 예제 테이블: 직원과 부서, 어떤 행끼리 짝이 맞고 어떤 행이 짝이 없는지 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, s, fc=None, ec=None, lw=1.0, color=None, size=10,
         weight="normal", ls="-"):
    """표의 칸 하나. (x, y)는 왼쪽 아래 모서리."""
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc or P["bg"],
                             edgecolor=ec or P["edge"], linewidth=lw,
                             linestyle=ls, zorder=2))
    if s:
        d.text(x + w / 2, y + h / 2, s, size=size, color=color, weight=weight)


def table(d, x, top, name, cols, widths, rows, style, rh=4.2, hh=4.6):
    """표를 그리고 각 행의 가운데 y 목록과 열 경계 x 목록을 돌려준다."""
    P = d.P
    xs = [x]
    for w in widths:
        xs.append(xs[-1] + w)
    d.text(x, top + 2.0, name, size=11, weight="bold", ha="left")
    for j, c in enumerate(cols):
        cell(d, xs[j], top - hh, widths[j], hh, c, fc=P["gray"], weight="bold",
             size=10)
    centers = []
    y = top - hh
    for i, r in enumerate(rows):
        y -= rh
        for j, v in enumerate(r):
            cell(d, xs[j], y, widths[j], rh, v, size=10, **(style(i, j) or {}))
        centers.append(y + rh / 2)
    return xs, centers


EMP = [["1", "김철수", "10"], ["2", "이영희", "20"], ["3", "박민준", "30"],
       ["4", "최지아", "NULL"], ["5", "정다은", "10"]]
DEPT = [["10", "개발팀"], ["20", "기획팀"], ["40", "운영팀"]]


def draw(d):
    P = d.P
    match_fc = {"10": P["blue"], "20": P["green"]}

    def emp_style(i, j):
        dept = EMP[i][2]
        if dept in match_fc:
            return {"fc": match_fc[dept]} if j == 2 else None
        # 짝이 없는 직원: 행 전체를 흐린 갈색, dept_id 칸은 테두리 강조
        if j == 2:
            return {"fc": P["brown"], "ec": P["orange"], "lw": 2.0,
                    "color": P["orange"], "weight": "bold"}
        return {"fc": P["brown"]}

    def dept_style(i, j):
        dept = DEPT[i][0]
        if dept in match_fc:
            return {"fc": match_fc[dept]} if j == 0 else None
        if j == 0:
            return {"fc": P["purple"], "ec": P["violet"], "lw": 2.0,
                    "color": P["violet"], "weight": "bold"}
        return {"fc": P["purple"]}

    exs, ey = table(d, 6, 29, "employees (직원)", ["emp_id", "emp_name", "dept_id"],
                    [8, 10, 9], EMP, emp_style)
    dxs, dy = table(d, 62, 29, "departments (부서)", ["dept_id", "dept_name"],
                    [9, 11], DEPT, dept_style)

    x0 = exs[-1]
    x1 = dxs[0]
    # 짝이 맞는 행: 김철수, 이영희는 곧게, 정다은은 아래로 휘어 개발팀으로
    d.arrow(x0 + 0.4, ey[0], x1 - 0.4, dy[0] + 0.7, color=P["accent"], lw=1.6)
    d.arrow(x0 + 0.4, ey[1], x1 - 0.4, dy[1], color=P["accent"], lw=1.6)
    d.arrow(x0 + 0.4, ey[4], x1 - 0.4, dy[0] - 0.9, color=P["accent"], lw=1.6,
            rad=0.28)

    # 짝이 없는 행 표시
    for i in (2, 3):
        d.text(x0 + 1.4, ey[i], "짝 없음", size=9.5, color=P["orange"],
               weight="bold", ha="left")
    d.text(dxs[-1] + 1.4, dy[2], "짝 없음", size=9.5, color=P["violet"],
           weight="bold", ha="left")
    # 개발팀에 두 직원이 붙는다는 표시
    d.text(dxs[-1] + 1.4, dy[0], "직원 2명", size=9.5, color=P["accent"],
           weight="bold", ha="left")


diagram("05-example-tables", draw, w=12.5, h=4.0, xmax=100, ymax=32)
