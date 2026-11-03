"""7장 7절 SQL 논리적 실행 순서: WHERE는 행을, HAVING은 그룹을 거른다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("김민준", "6,000,000", True),
    ("이서연", "5,200,000", True),
    ("박도윤", "5,200,000", True),
    ("최지우", "3,800,000", True),
    ("정하준", "2,900,000", False),
    ("강서아", "NULL", False),
    ("윤시우", "4,500,000", True),
]


def draw(d):
    P = d.P
    ax = d.ax
    xs = [11, 33, 55, 77, 99]
    heads = [
        ("1. FROM", "employees"),
        ("2. WHERE", "salary > 3000000"),
        ("3. GROUP BY", "dept_id"),
        ("4. HAVING", "AVG(salary) > 5000000"),
        ("5~7. SELECT,\nORDER BY, LIMIT", "avg_sal DESC, 5행까지"),
    ]
    for i, (x, (h, sub)) in enumerate(zip(xs, heads)):
        d.box(x - 10, 50, 20, 9, P["purple"])
        d.text(x, 56.0 if "\n" not in h else 55.6, h, size=10.5 if "\n" not in h else 9.5,
               weight="bold")
        d.text(x, 51.9, sub, size=8.8, color=P["dim"])
        if i < 4:
            d.arrow(x + 10.2, 54.5, xs[i + 1] - 10.2, 54.5, color=P["accent"], lw=2.0)

    # 1, 2단계: 행 막대
    for col in (0, 1):
        x = xs[col]
        for i, (name, sal, keep) in enumerate(ROWS):
            y = 43.5 - i * 5.2
            gone = col == 1 and not keep
            d.box(x - 9, y - 1.9, 18, 3.8, P["gray"] if not gone else P["bg"],
                  ec=P["edge"], alpha=1.0)
            d.text(x - 4.2, y, name, size=9, color=P["dim"] if gone else P["text"])
            d.text(x + 4.4, y, sal, size=8.5, color=P["dim"] if gone else P["text"])
            if gone:
                ax.plot([x - 9, x + 9], [y, y], color=P["orange"], lw=1.6, zorder=6)

    # 3, 4단계: 바구니
    groups = [
        ("10", ["김민준", "이서연", "박도윤"], "평균 5,466,666.67", 31.5, 14.0, True),
        ("20", ["최지우"], "평균 3,800,000", 21.0, 8.0, False),
        ("NULL", ["윤시우"], "평균 4,500,000", 10.5, 8.0, False),
    ]
    for col in (2, 3):
        x = xs[col]
        for key, names, avg, by, bh, keep in groups:
            gone = col == 3 and not keep
            fc = {"10": P["blue"], "20": P["green"], "NULL": P["gray"]}[key]
            d.box(x - 9.5, by, 19, bh, fc if not gone else P["bg"], ec=P["edge"])
            d.text(x - 6.3, by + bh - 1.8, key, size=9, weight="bold",
                   color=P["dim"] if gone else P["accent"])
            for j, n in enumerate(names):
                d.text(x + 1.5, by + bh - 1.8 - j * 3.2, n, size=9,
                       color=P["dim"] if gone else P["text"])
            d.text(x, by + 1.6, avg, size=8.5, color=P["dim"] if gone else P["text"])
            if gone:
                ax.plot([x - 9.5, x + 9.5], [by + bh / 2, by + bh / 2],
                        color=P["orange"], lw=1.6, zorder=6)

    # 5~7단계: 결과
    x = xs[4]
    d.box(x - 9.5, 40.2, 19, 6.8, P["chip"])
    d.text(x - 5.2, 45.0, "dept_id", size=8.8, color=P["dim"])
    d.text(x + 4.0, 45.0, "avg_sal", size=8.8, color=P["dim"])
    ax.plot([x - 9.5, x + 9.5], [43.5, 43.5], color=P["edge"], lw=1.0)
    d.text(x - 5.2, 41.8, "10", size=9.5, weight="bold")
    d.text(x + 4.0, 41.8, "5466666.6667", size=9)

    # 단계별 개수
    for x, label in zip(xs, ("7행", "5행", "3그룹", "1그룹", "결과 1행")):
        d.text(x, 2.2, label, size=11, weight="bold", color=P["accent"])


diagram("07-execution-order", draw, w=13, h=7.2, xmax=110, ymax=61)
