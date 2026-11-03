"""8장 9절 기본 프레임 함정: ORDER BY 값이 같은 행(동점)이 있으면 RANGE는 동점을 함께 더한다 (light/dark PNG)."""
from _common import diagram

ORDERS = [
    (1, "2026-01-05", "30,000", "30,000", "30,000"),
    (2, "2026-01-20", "50,000", "80,000", "80,000"),
    (3, "2026-02-03", "20,000", "100,000", "140,000"),
    (4, "2026-02-03", "40,000", "140,000", "140,000"),
    (5, "2026-02-25", "60,000", "200,000", "200,000"),
]
CUR = 2  # 주문 3번


def draw(d):
    P = d.P
    ax = d.ax
    ys = [36 - i * 7 for i in range(len(ORDERS))]

    for x, label in ((17, "order_id"), (27.5, "order_date"), (39, "amount")):
        d.text(x, 42.5, label, size=9.5, color=P["dim"])
    d.text(71, 42.5, "ROWS 누계", size=10.5, weight="bold", color=P["accent"])
    d.text(90, 42.5, "기본 프레임 누계", size=10.5, weight="bold", color=P["orange"])

    for i, (oid, dt, amt, rows_sum, range_sum) in enumerate(ORDERS):
        y = ys[i]
        peer = dt == "2026-02-03"
        fc = P["blue"] if i == CUR else (P["brown"] if peer else P["gray"])
        d.box(13, y - 2.4, 31, 4.8, fc, ec=P["accent"] if i == CUR else P["edge"],
              lw=2.2 if i == CUR else 1.2)
        d.text(17, y, str(oid), size=10)
        d.text(27.5, y, dt, size=10, color=P["orange"] if peer else P["text"])
        d.text(39, y, amt, size=10)
        diff = i == CUR
        d.box(63, y - 2.4, 16, 4.8, P["chip"], ec=P["accent"] if diff else P["edge"],
              lw=2.0 if diff else 1.2)
        d.text(71, y, rows_sum, size=10.5, weight="bold" if diff else "normal",
               color=P["accent"] if diff else P["text"])
        d.box(82, y - 2.4, 16, 4.8, P["chip"], ec=P["orange"] if diff else P["edge"],
              lw=2.0 if diff else 1.2)
        d.text(90, y, range_sum, size=10.5, weight="bold" if diff else "normal",
               color=P["orange"] if diff else P["text"])

    d.text(6.5, ys[CUR], "현재 행", size=10, weight="bold", color=P["accent"])

    def bracket(x, i_top, i_bot, color, label, ly):
        y1, y2 = ys[i_top] + 2.4, ys[i_bot] - 2.4
        ax.plot([x - 1.2, x, x, x - 1.2], [y1, y1, y2, y2], color=color, lw=2.2, zorder=6)
        d.text(x + 1.0, ly, label, size=9.5, ha="left", color=color, weight="bold")

    bracket(47.5, 0, CUR, P["accent"], "ROWS:\n1~3번", ys[1] + 0.3)
    bracket(55.0, 0, CUR + 1, P["orange"], "RANGE:\n1~4번", ys[3] + 0.3)

    # 동점 표시
    d.text(28.5, ys[4] - 6.0, "3번과 4번: 같은 날짜(동점)", size=9.5,
           color=P["orange"])


diagram("08-range-vs-rows", draw, w=12, h=4.9, xmax=100, ymax=45)
