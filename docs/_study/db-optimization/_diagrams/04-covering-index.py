"""4장 3절 일반 인덱스(행마다 테이블 접근) vs 커버링 인덱스(인덱스만으로 끝) (light/dark PNG)."""
from _common import diagram


def entries(d, x, y_top, w, rows, rh=4.6, size=8.0):
    P = d.P
    for i, r in enumerate(rows):
        y = y_top - rh * (i + 1)
        d.box(x, y, w, rh, P["chip"], lw=1.0)
        d.text(x + 0.8, y + rh / 2, r, size=size, ha="left")
    return [y_top - rh * (i + 1) + rh / 2 for i in range(len(rows))]


def draw(d):
    P = d.P
    # 왼쪽: 일반 인덱스
    d.text(24, 48, "일반 인덱스 (user_id, status)", size=10, weight="bold")
    d.box(1.5, 17, 27, 27, P["blue"])
    d.text(15, 41.2, "인덱스", size=9, color=P["dim"])
    ys = entries(d, 2.5, 38.5, 25, ["(100, PENDING) → id 99", "(100, PENDING) → id 40099",
                                    "(100, PENDING) → id 80099", "(100, PENDING) → id 120099"])
    d.text(40.5, 45.5, "테이블", size=9, color=P["dim"])
    page_y = [36.5, 28.5, 20.5, 12.5]
    labels = ["id 80099\n페이지", "id 99\n페이지", "id 120099\n페이지", "id 40099\n페이지"]
    for py, lab in zip(page_y, labels):
        d.box(35, py - 3, 11, 6.4, P["gray"], ec=P["orange"], lw=1.2)
        d.text(40.5, py + 0.2, lab, size=7.6)
    target = {0: 28.5, 1: 12.5, 2: 36.5, 3: 20.5}
    for i, y in enumerate(ys):
        d.arrow(27.7, y, 34.7, target[i], color=P["orange"], lw=1.2)
    d.text(24, 5.5, "찾은 행마다 흩어진 테이블 페이지를 읽는다 (랜덤 I/O)", size=8.6, color=P["orange"])

    d.ax.plot([50, 50], [2, 48], color=P["edge"], lw=1.0, ls=(0, (3, 3)))

    # 오른쪽: 커버링 인덱스
    d.text(75.5, 48, "커버링 인덱스 (user_id, status, created_at, id)", size=10, weight="bold")
    d.box(53, 21, 45, 23, P["green"])
    d.text(75.5, 41.2, "인덱스", size=9, color=P["dim"])
    entries(d, 55, 38.5, 41, ["(100, PENDING, 2024-01-01 00:24, 99)", "(100, PENDING, 2024-01-07 23:04, 40099)",
                              "(100, PENDING, 2024-01-14 21:44, 80099)", "(100, PENDING, 2024-01-21 20:24, 120099)"],
            rh=4.0, size=8.2)
    d.arrow(75.5, 20.7, 75.5, 14.4, color=P["accent"])
    d.box(64, 7, 23, 7, P["chip"], ec=P["accent"], lw=1.4)
    d.text(75.5, 10.5, "결과 (테이블 안 읽음)", size=9, weight="bold", color=P["accent"])
    d.text(75.5, 3.5, "Extra: Using index / Index Only Scan", size=8.6, color=P["accent"])


diagram("04-covering-index", draw, w=12, h=6, xmax=100, ymax=50)
