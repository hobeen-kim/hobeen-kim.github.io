"""6장 6절 상관 서브쿼리: 바깥 행마다 자기 부서 평균을 다시 계산하고 비교한다 (light/dark PNG).

쿼리: WHERE e.salary > (SELECT AVG(e2.salary) FROM employees e2 WHERE e2.dept_id = e.dept_id)
값은 sqlite3로 실행한 결과다.
"""
from _common import diagram

ROWS = [
    ("김철수", "10", "6,000,000", "5,250,000", True, ">"),
    ("이영희", "20", "5,500,000", "5,500,000", False, "="),
    ("박민준", "30", "4,800,000", "4,800,000", False, "="),
    ("최지아", "NULL", "4,200,000", "NULL", False, "?"),
    ("정다은", "10", "4,500,000", "5,250,000", False, "<"),
]


def draw(d):
    P = d.P
    ys = [27.0, 21.5, 16.0, 10.5, 5.0]
    d.text(2.5, 32.0, "바깥 쿼리의 행 (e)", size=10, weight="bold", ha="left",
           color=P["dim"])
    d.text(36.0, 32.0, "서브쿼리를 이 행의 dept_id로 다시 실행", size=10,
           weight="bold", ha="left", color=P["dim"])
    d.text(74.0, 32.0, "비교", size=10, weight="bold", ha="left", color=P["dim"])
    for k, ((name, dept, sal, avg, keep, _), y) in enumerate(zip(ROWS, ys)):
        d.box(2.5, y - 1.8, 26.5, 3.6, P["chip"], ec=P["edge"], lw=1.1)
        d.text(4.0, y, name, size=10, ha="left", weight="bold")
        d.text(14.0, y, f"dept {dept}", size=9.5, ha="left", color=P["dim"])
        d.text(27.6, y, sal, size=9.5, ha="right")

        d.arrow(29.4, y, 35.6, y, color=P["accent"], lw=1.4)
        d.text(32.5, y + 1.4, f"{k + 1}회", size=8.5, color=P["accent"])

        d.box(36.0, y - 1.8, 33.5, 3.6, P["purple"], ec=P["edge"], lw=1.1)
        d.text(37.4, y, f"AVG(salary) WHERE dept_id = {dept}", size=9.2,
               ha="left")
        d.text(68.4, y, avg, size=9.5, ha="right", weight="bold")

        if keep:
            fc, ec, res, col = P["blue"], P["accent"], "남김", P["accent"]
        else:
            fc, ec, res, col = P["chip"], P["edge"], "제외", P["orange"]
        expr = f"{sal} > {avg}"
        d.box(74.0, y - 1.8, 23.5, 3.6, fc, ec=ec, lw=1.2)
        d.text(75.3, y, expr, size=9, ha="left")
        d.text(96.4, y, res, size=9.5, ha="right", weight="bold", color=col)


diagram("06-correlated", draw, w=12.5, h=4.3, xmax=100, ymax=34.4)
