"""7장 4절 GROUP BY: 같은 dept_id 값끼리 바구니에 담고, 바구니마다 결과 한 행을 만든다 (light/dark PNG)."""
from matplotlib.patches import Polygon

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


def draw(d):
    P = d.P
    ax = d.ax
    color = {"10": P["blue"], "20": P["green"], "NULL": P["gray"]}

    # 왼쪽: 원래 행 7개
    d.text(15, 56.5, "employees (7행)", size=11, color=P["dim"])
    d.text(6.5, 52.8, "emp_name", size=9, color=P["dim"])
    d.text(15.5, 52.8, "dept_id", size=9, color=P["dim"])
    d.text(24, 52.8, "salary", size=9, color=P["dim"])
    row_y = {}
    for i, (name, dept, sal) in enumerate(ROWS):
        y = 46.5 - i * 6.6
        d.box(1.5, y, 28, 4.8, color[dept])
        d.text(6.5, y + 2.4, name, size=10.5)
        d.text(15.5, y + 2.4, dept, size=10.5, weight="bold")
        d.text(24, y + 2.4, sal, size=9.5,
               color=P["dim"] if sal == "NULL" else P["text"])
        row_y[i] = y + 2.4

    # 가운데: 바구니 3개
    baskets = [
        ("10", 40.5, ["김민준", "이서연", "박도윤"]),
        ("20", 21.5, ["최지우", "정하준", "강서아"]),
        ("NULL", 4.5, ["윤시우"]),
    ]
    centers = {}
    for key, by, names in baskets:
        top, bot, left, right = by + 12.5, by, 41, 67
        ax.add_patch(Polygon([(left, top), (right, top), (right - 2.5, bot), (left + 2.5, bot)],
                             closed=True, facecolor=color[key], edgecolor=P["edge"],
                             linewidth=1.6, zorder=0.5))
        d.text((left + right) / 2, top + 1.6, f"dept_id = {key}", size=10.5,
               weight="bold", color=P["accent"])
        for j, n in enumerate(names):
            cx = 47 + j * 7.5 if len(names) > 1 else 54
            d.box(cx - 3.3, by + 3.6, 6.6, 4.2, P["chip"])
            d.text(cx, by + 5.7, n, size=9.5)
        centers[key] = (left, right, by + 6)

    # 행 → 바구니 화살표
    for i, (_, dept, _) in enumerate(ROWS):
        left, _, cy = centers[dept]
        d.arrow(29.8, row_y[i], left + 1.2, cy + (1.5 if dept != "NULL" else 0),
                color=P["edge"], lw=1.2)

    # 오른쪽: 바구니마다 결과 한 행
    d.text(86, 56.5, "결과 (3행)", size=11, color=P["dim"])
    results = [
        ("10", "직원수 3", "평균 5,466,666.67", 46.5),
        ("20", "직원수 3", "평균 3,350,000 (NULL 제외)", 27.5),
        ("NULL", "직원수 1", "평균 4,500,000", 10.5),
    ]
    for key, cnt, avg, cy in results:
        d.box(74, cy - 4.2, 24, 8.4, color[key])
        d.text(86, cy + 1.7, f"dept_id {key} · {cnt}", size=10.5, weight="bold")
        d.text(86, cy - 1.9, avg, size=10)
        d.arrow(67.4, cy, 73.6, cy, color=P["accent"], lw=2.0)



diagram("07-group-by-baskets", draw, w=12, h=7.2, xmax=100, ymax=60)
