"""6장 7절 IN과 EXISTS: IN은 값 목록을 만들어 비교하고, EXISTS는 바깥 행마다 짝이 있는지만 본다 (light/dark PNG).

예: 개발팀 직원 찾기. 두 방식 모두 결과는 김철수, 정다은이다.
"""
import matplotlib.pyplot as plt

from _common import diagram

EMP = [("김철수", "10", True), ("이영희", "20", False), ("박민준", "30", False),
       ("최지아", "NULL", False), ("정다은", "10", True)]


def mono():
    return ["Menlo"] + list(plt.rcParams["font.family"])


def draw(d):
    P = d.P

    # 왼쪽: IN
    d.text(2.0, 35.5, "IN", size=12, weight="bold", ha="left", color=P["accent"])
    d.box(2.0, 27.6, 45.0, 5.6, P["purple"], ec=P["edge"], lw=1.2)
    d.ax.text(3.2, 30.4, "SELECT dept_id FROM departments\nWHERE dept_name = '개발팀'",
              fontsize=8.6, family=mono(), color=P["text"], ha="left",
              va="center", zorder=5, linespacing=1.4)
    d.text(42.5, 30.4, "1번 실행", size=9, color=P["dim"], ha="right")
    d.arrow(24.5, 27.2, 24.5, 25.4, color=P["edge"], lw=1.3)
    d.box(18.0, 22.9, 13.0, 2.4, P["brown"], ec=P["orange"], lw=1.3)
    d.text(24.5, 24.1, "목록 (10)", size=9.5, weight="bold")
    rows_y = [19.0, 15.0, 11.0, 7.0, 3.0]
    for (name, dept, keep), y in zip(EMP, rows_y):
        d.box(2.0, y - 1.5, 15.0, 3.0, P["chip"], ec=P["edge"], lw=1.0)
        d.text(3.2, y, name, size=9.5, ha="left")
        d.text(15.8, y, dept, size=9.5, ha="right", color=P["dim"])
        d.arrow(17.4, y, 21.0, y, color=P["edge"], lw=1.1)
        if dept == "NULL":
            msg = "NULL IN (10) → 알 수 없음"
        elif keep:
            msg = f"{dept} IN (10) → 참"
        else:
            msg = f"{dept} IN (10) → 거짓"
        d.text(21.8, y, msg, size=9, ha="left")
        d.text(46.5, y, "남김" if keep else "제외", size=9.5, ha="right",
               weight="bold", color=P["accent"] if keep else P["orange"])

    # 가운데 구분선
    d.ax.plot([50.5, 50.5], [1.0, 36.5], color=P["edge"], lw=0.8, ls=":", zorder=1)

    # 오른쪽: EXISTS
    d.text(53.0, 35.5, "EXISTS", size=12, weight="bold", ha="left", color=P["accent"])
    d.box(53.0, 27.6, 45.0, 5.6, P["purple"], ec=P["edge"], lw=1.2)
    d.ax.text(54.2, 30.4, "SELECT 1 FROM departments d\nWHERE d.dept_id = e.dept_id\n  AND d.dept_name = '개발팀'",
              fontsize=8.6, family=mono(), color=P["text"], ha="left",
              va="center", zorder=5, linespacing=1.3)
    d.text(96.5, 30.4, "행마다 실행", size=9, color=P["dim"], ha="right")
    for (name, dept, keep), y in zip(EMP, rows_y):
        d.box(53.0, y - 1.5, 15.0, 3.0, P["chip"], ec=P["edge"], lw=1.0)
        d.text(54.2, y, name, size=9.5, ha="left")
        d.text(66.8, y, dept, size=9.5, ha="right", color=P["dim"])
        d.arrow(68.4, y, 72.0, y, color=P["edge"], lw=1.1)
        if keep:
            msg = "짝을 찾음, 바로 멈춤 → 참"
        else:
            msg = "짝 없음 → 거짓"
        d.text(72.8, y, msg, size=9, ha="left")
        d.text(97.5, y, "남김" if keep else "제외", size=9.5, ha="right",
               weight="bold", color=P["accent"] if keep else P["orange"])


diagram("06-in-vs-exists", draw, w=12.5, h=4.75, xmax=100, ymax=38)
