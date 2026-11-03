"""16장: 범위 조건 뒤 컬럼은 정렬에 못 쓰인다. (dept_id, salary, hire_date) vs (dept_id, hire_date, salary)."""
from _common import diagram

LEFT = [("5", "50,200", "2019-03-02"), ("5", "51,700", "2012-07-15"), ("5", "53,400", "2023-01-09"),
        ("5", "55,100", "2015-11-30"), ("5", "58,600", "2010-05-21")]
RIGHT = [("5", "2010-05-21", "58,600", True), ("5", "2012-07-15", "51,700", True),
         ("5", "2014-02-03", "38,000", False), ("5", "2015-11-30", "55,100", True),
         ("5", "2019-03-02", "50,200", True), ("5", "2023-01-09", "53,400", True)]


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    rh, gap = 4.6, 1.0
    top = 38.5

    d.box(22, 50, 76, 6, P["purple"])
    d.text(60, 53, "WHERE dept_id = 5 AND salary > 50000 ORDER BY hire_date", size=10.5, weight="bold")

    # ---------- 왼쪽 ----------
    d.text(29, 46, "인덱스 (dept_id, salary, hire_date)", size=10, weight="bold")
    d.box(3, 5.5, 52, 37.5, P["gray"], alpha=0.85)
    cols_l = [10, 25, 43]
    for x, h in zip(cols_l, ["dept_id", "salary", "hire_date"]):
        d.text(x, 40.9, h, size=8.4, color=P["dim"])
    for i, (dep, sal, hd) in enumerate(LEFT):
        y = top - (i + 1) * (rh + gap) + gap
        d.box(5, y, 48, rh, P["blue"])
        d.text(cols_l[0], y + rh / 2, dep, size=9)
        d.text(cols_l[1], y + rh / 2, sal, size=9, weight="bold", color=A)
        d.text(cols_l[2], y + rh / 2, hd, size=9, weight="bold", color=O)
    d.arrow(19.5, 37.3, 19.5, 11.6, color=A, lw=1.4)
    d.text(29, 2.4, "salary 순서라 hire_date가 뒤섞인다: Using filesort", size=9.4, color=O, weight="bold")

    # ---------- 오른쪽 ----------
    d.text(91, 46, "인덱스 (dept_id, hire_date, salary)", size=10, weight="bold")
    d.box(65, 5.5, 52, 37.5, P["gray"], alpha=0.85)
    cols_r = [72, 89, 107]
    for x, h in zip(cols_r, ["dept_id", "hire_date", "salary"]):
        d.text(x, 40.9, h, size=8.4, color=P["dim"])
    for i, (dep, hd, sal, ok) in enumerate(RIGHT):
        y = top - (i + 1) * (rh + gap) + gap
        d.box(67, y, 48, rh, P["blue"] if ok else P["bg"], ec=None if ok else P["edge"])
        col = P["text"] if ok else P["dim"]
        d.text(cols_r[0], y + rh / 2, dep, size=9, color=col)
        d.text(cols_r[1], y + rh / 2, hd, size=9, weight="bold", color=A if ok else P["dim"])
        d.text(cols_r[2], y + rh / 2, sal if ok else f"{sal} 거름", size=9, color=col)
    d.arrow(81.5, 37.3, 81.5, 6.2, color=A, lw=1.4)
    d.text(91, 2.4, "이미 hire_date 순서: 정렬 없음, LIMIT이면 일찍 멈춘다", size=9.4, color=A, weight="bold")


diagram("16-range-sort", draw, w=12, h=5.8, xmax=120, ymax=57)
