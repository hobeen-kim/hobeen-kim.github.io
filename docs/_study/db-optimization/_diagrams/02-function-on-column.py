"""2장: 컬럼에 함수를 씌우면 모든 인덱스 항목에 함수를 적용(풀 스캔), 범위 조건이면 시작점부터 구간만(인덱스 레인지 스캔)."""
from _common import diagram

ENTRIES = ["2023-11-02", "2023-12-30", "2024-01-03", "2024-05-17",
           "2024-09-08", "2024-12-28", "2025-01-04", "2025-03-09"]
IN_2024 = {2, 3, 4, 5}


def leaf_row(d, y, highlight=None, dim_others=False):
    P = d.P
    x0, w, gap = 22.0, 8.6, 0.9
    xs = []
    for i, e in enumerate(ENTRIES):
        x = x0 + i * (w + gap)
        fc = P["green"] if highlight and i in highlight else P["chip"]
        d.box(x, y, w, 5.0, fc, lw=1.0)
        d.text(x + w / 2, y + 2.5, e, size=8.6,
               color=P["dim"] if (dim_others and not (highlight and i in highlight)) else P["text"])
        xs.append(x + w / 2)
    return xs, x0, x0 + len(ENTRIES) * (w + gap) - gap


def draw(d):
    P = d.P
    # 위: YEAR(created_at) = 2024
    d.box(1.0, 28.0, 98.0, 21.0, P["gray"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.6)
    d.text(2.5, 46.6, "WHERE YEAR(created_at) = 2024", size=10.5, weight="bold", ha="left")
    xs, left, right = leaf_row(d, 30.5)
    d.text(left - 1.5, 33.0, "created_at\n인덱스", size=8.8, color=P["dim"], ha="right")
    for x in xs:
        d.text(x, 39.4, "YEAR()", size=8.2, color=P["orange"])
        d.arrow(x, 38.2, x, 35.8, color=P["orange"], lw=1.1)
    d.text(2.5, 42.6, "모든 항목에 YEAR 함수 적용", size=9.5, color=P["dim"], ha="left")
    d.text(98.0, 42.6, "→ Full Table Scan", size=10.5, color=P["orange"], weight="bold", ha="right")

    # 아래: 범위 조건
    d.box(1.0, 2.0, 98.0, 23.0, P["blue"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.5)
    d.text(2.5, 22.4, "WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01'",
           size=10.5, weight="bold", ha="left")
    xs, left, right = leaf_row(d, 5.0, highlight=IN_2024, dim_others=True)
    d.text(left - 1.5, 7.5, "created_at\n인덱스", size=8.8, color=P["dim"], ha="right")
    # 시작점 찾기
    d.arrow(xs[2], 16.6, xs[2], 10.4, color=P["accent"], lw=1.8)
    d.text(xs[2], 17.8, "시작점으로 바로 이동", size=9, color=P["accent"])
    # 구간 읽기
    d.ax.annotate("", xy=(xs[5] + 3.6, 3.4), xytext=(xs[2] - 3.6, 3.4),
                  arrowprops=dict(arrowstyle="-|>", color=P["accent"], lw=1.8, mutation_scale=14))
    d.text(xs[6] + 1.0, 14.2, "필요한 구간만 읽고\n2025년에서 멈춘다", size=9, color=P["dim"], ha="left")
    d.text(98.0, 18.6, "→ Index Range Scan", size=10.5, color=P["accent"], weight="bold", ha="right")


diagram("02-function-on-column", draw, w=13, h=6.2, xmax=100, ymax=50)
