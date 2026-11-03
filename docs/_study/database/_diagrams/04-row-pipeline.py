"""4장: 논리적 실행 순서를 따라 6행이 1행으로 줄어드는 과정(실습 데이터 기준)."""
from _common import diagram

DEPT_COLOR = {1: "blue", 2: "green", 3: "brown", None: "gray"}
ROWS = [("김민준", 1), ("이서연", 1), ("박지훈", 2), ("최유진", 2), ("강이슬", 3), ("한지민", None)]


def draw(d):
    P = d.P
    d.ax.set_ylim(5, 55)  # 아래쪽 빈 공간을 잘라낸다
    w, step = 10.6, 14.0
    centers = [8 + i * step for i in range(7)]
    stages = [
        ("FROM", "employees", "6행"),
        ("WHERE", "salary >= 3000", "5행"),
        ("GROUP BY", "dept_id", "3묶음"),
        ("HAVING", "COUNT(*) >= 2", "2묶음"),
        ("SELECT", "dept_id, cnt, avg", "2행"),
        ("ORDER BY", "avg_salary DESC", "2행"),
        ("LIMIT", "1", "1행"),
    ]
    bar_h, gap = 3.6, 1.0
    top = 41.5

    def bar(cx, y, label, color, bw=w):
        d.box(cx - bw / 2, y, bw, bar_h, P[color], lw=1.0)
        d.text(cx, y + bar_h / 2, label, size=8.4)

    for i, (name, cond, count) in enumerate(stages):
        cx = centers[i]
        d.box(cx - w / 2, 48, w, 5, P["gray"])
        d.text(cx, 50.5, name, size=10, weight="bold")
        d.text(cx, 45.6, cond, size=7.6, color=P["dim"])
        d.text(cx, 8.6, count, size=10.5, color=P["accent"], weight="bold")
        if i < 6:
            d.arrow(cx + w / 2 + 0.3, 50.5, centers[i + 1] - w / 2 - 0.3, 50.5, lw=1.4)

    # FROM: 6행
    for j, (n, dept) in enumerate(ROWS):
        bar(centers[0], top - j * (bar_h + gap) - bar_h, n, DEPT_COLOR[dept])
    # WHERE: 한지민(월급 2500) 제외 5행
    for j, (n, dept) in enumerate(ROWS[:5]):
        bar(centers[1], top - j * (bar_h + gap) - bar_h, n, DEPT_COLOR[dept])

    # GROUP BY: 부서별 묶음 3개, HAVING: 그중 인원 2명 이상인 2개
    def groups(cx, depts):
        y = top
        inner = w - 2.0
        for dept in depts:
            members = [n for n, dd in ROWS[:5] if dd == dept]
            gh = len(members) * (bar_h + 0.7) + 0.9
            d.box(cx - w / 2, y - gh, w, gh, P["chip"], lw=1.0)
            for k, n in enumerate(members):
                yy = y - 0.6 - (k + 1) * (bar_h + 0.7) + 0.7
                bar(cx, yy, n, DEPT_COLOR[dept], bw=inner)
            y -= gh + 1.4

    groups(centers[2], [1, 2, 3])
    groups(centers[3], [1, 2])

    # SELECT 이후: 묶음 하나가 결과 행 하나가 된다
    bar(centers[4], top - bar_h, "부서1  5650", "blue")
    bar(centers[4], top - 2 * bar_h - gap, "부서2  6150", "green")
    bar(centers[5], top - bar_h, "부서2  6150", "green")
    bar(centers[5], top - 2 * bar_h - gap, "부서1  5650", "blue")
    bar(centers[6], top - bar_h, "부서2  6150", "green")


diagram("04-row-pipeline", draw, w=12, h=6.0, xmax=100, ymax=55)
