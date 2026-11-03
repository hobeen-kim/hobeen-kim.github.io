"""8장 3절 GROUP BY는 7행을 3행으로 줄이고, 윈도우 함수는 7행을 남긴 채 부서 평균을 붙인다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("김민준", "10"), ("이서연", "10"), ("박도윤", "10"),
    ("최지우", "20"), ("정하준", "20"), ("강서아", "20"),
    ("윤시우", "NULL"),
]
AVG = {"10": "5,466,666.67", "20": "3,350,000", "NULL": "4,500,000"}


def draw(d):
    P = d.P
    ax = d.ax
    color = {"10": P["blue"], "20": P["green"], "NULL": P["gray"]}
    top = 46.0
    step = 5.6

    # 가운데 세로 구분선
    ax.plot([50, 50], [2, 58], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    # 왼쪽 패널: GROUP BY
    d.text(25, 56.5, "GROUP BY dept_id", size=11.5, weight="bold", color=P["accent"])
    in_y = {}
    for i, (name, dept) in enumerate(ROWS):
        y = top - i * step
        d.box(2, y - 2.0, 16, 4.0, color[dept])
        d.text(7, y, name, size=9.5)
        d.text(14.5, y, dept, size=9.5, color=P["dim"])
        in_y[i] = y
    out = {"10": 40.4, "20": 23.6, "NULL": 12.4}
    for dept, y in out.items():
        d.box(29, y - 3.0, 19, 6.0, color[dept])
        d.text(33, y, dept, size=10, weight="bold")
        d.text(42.5, y, AVG[dept], size=9.5)
    for i, (_, dept) in enumerate(ROWS):
        d.arrow(18.3, in_y[i], 28.7, out[dept], color=P["edge"], lw=1.1)
    d.text(25, 3.5, "7행 → 3행", size=12, weight="bold", color=P["orange"])

    # 오른쪽 패널: 윈도우 함수
    d.text(75, 56.5, "AVG(salary) OVER (PARTITION BY dept_id)", size=11.5, weight="bold",
           color=P["accent"])
    for i, (name, dept) in enumerate(ROWS):
        y = top - i * step
        d.box(52, y - 2.0, 16, 4.0, color[dept])
        d.text(57, y, name, size=9.5)
        d.text(64.5, y, dept, size=9.5, color=P["dim"])
        d.arrow(68.3, y, 72.7, y, color=P["edge"], lw=1.1)
        d.box(73, y - 2.0, 25, 4.0, color[dept])
        d.text(78, y, name, size=9.5)
        d.text(84.3, y, dept, size=9.5, color=P["dim"])
        d.text(92.5, y, AVG[dept], size=9, color=P["accent"])
    d.text(92.5, 50.2, "dept_avg", size=9, color=P["dim"])
    d.text(75, 3.5, "7행 → 7행", size=12, weight="bold", color=P["orange"])


diagram("08-groupby-vs-window", draw, w=12.5, h=7.2, xmax=100, ymax=60)
