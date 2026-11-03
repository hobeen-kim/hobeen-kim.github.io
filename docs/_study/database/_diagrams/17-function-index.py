"""17장: 컬럼을 함수로 감싸면 인덱스의 정렬을 쓰지 못한다. order_date 인덱스에서 범위 조건과 DATE() 조건 비교."""
from matplotlib.lines import Line2D

from _common import diagram

ENTRIES = [("03-14", "21:05"), ("03-14", "23:40"), ("03-15", "00:12"), ("03-15", "08:30"),
           ("03-15", "13:05"), ("03-15", "21:47"), ("03-16", "01:02"), ("03-16", "09:15"),
           ("03-17", "11:20")]


def line(d, x1, y1, x2, y2, color, lw=1.6):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=color, lw=lw, zorder=3))


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    x0, w, gap = 6, 11.2, 1.3
    y0, h = 21, 8

    d.text(6, 31.5, "order_date 인덱스 (시각 순으로 정렬)", size=9.4, color=P["dim"], ha="left")
    for i, (day, tm) in enumerate(ENTRIES):
        x = x0 + i * (w + gap)
        hit = day == "03-15"
        d.box(x, y0, w, h, P["blue"] if hit else P["chip"], ec=A if hit else None, lw=2.2 if hit else 1.0)
        d.text(x + w / 2, y0 + 5.3, f"2024-{day}", size=8.2, weight="bold" if hit else "normal")
        d.text(x + w / 2, y0 + 2.4, tm, size=8.2, color=P["dim"])

    # 위: 범위 조건
    d.text(6, 44, "order_date >= '2024-03-15' AND order_date < '2024-03-16'", size=10, color=A,
           weight="bold", ha="left")
    xs = x0 + 2 * (w + gap)
    xe = x0 + 5 * (w + gap) + w
    d.arrow(14, 41.7, xs + 2, 35.6, color=A, lw=2)
    line(d, xs, 35, xe, 35, A, lw=2.2)
    line(d, xs, 35, xs, 33.4, A, lw=2.2)
    line(d, xe, 35, xe, 33.4, A, lw=2.2)
    d.text((xs + xe) / 2, 37.6, "이 구간만 읽는다", size=9.6, color=A, weight="bold")

    # 아래: 함수 조건
    for i in range(len(ENTRIES)):
        x = x0 + i * (w + gap) + w / 2
        d.arrow(x, y0 - 0.3, x, 13.6, color=O, lw=1.3)
    d.text(6, 10.2, "DATE(order_date) = '2024-03-15'", size=10, color=O, weight="bold", ha="left")
    d.text(6, 5.6, "모든 항목에 DATE()를 계산해 본 뒤 비교한다 (처음부터 끝까지)", size=9.4, color=O, ha="left")


diagram("17-function-index", draw, w=11.5, h=4.6, xmax=120, ymax=48)
