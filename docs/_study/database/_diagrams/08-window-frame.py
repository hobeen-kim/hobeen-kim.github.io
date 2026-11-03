"""8장 8절 프레임: 현재 행을 기준으로 PRECEDING/FOLLOWING이 가리키는 행과 두 가지 프레임 범위 (light/dark PNG)."""
from _common import diagram

ORDERS = [
    (1, "2026-01-05", "30,000"), (2, "2026-01-20", "50,000"),
    (3, "2026-02-03", "20,000"), (4, "2026-02-03", "40,000"),
    (5, "2026-02-25", "60,000"), (6, "2026-03-14", "80,000"),
    (7, "2026-04-02", "25,000"), (8, "2026-04-18", "35,000"),
    (9, "2026-05-09", "90,000"), (10, "2026-05-27", "60,000"),
]
CUR = 4  # 0부터 센 현재 행 위치(주문 5번)


def draw(d):
    P = d.P
    ax = d.ax
    top, step = 50.0, 4.8
    ys = [top - i * step for i in range(len(ORDERS))]

    d.text(33, 54.6, "order_id", size=9, color=P["dim"])
    d.text(43.5, 54.6, "order_date", size=9, color=P["dim"])
    d.text(54, 54.6, "amount", size=9, color=P["dim"])
    for i, (oid, dt, amt) in enumerate(ORDERS):
        if i == CUR:
            fc = P["blue"]
        elif CUR - 2 <= i < CUR:
            fc = P["green"]
        elif i < CUR:
            fc = P["chip"]
        else:
            fc = P["gray"]
        d.box(29, ys[i] - 1.9, 30, 3.8, fc, ec=P["accent"] if i == CUR else P["edge"],
              lw=2.2 if i == CUR else 1.2)
        w = "bold" if i == CUR else "normal"
        d.text(33, ys[i], str(oid), size=9.5, weight=w)
        d.text(43.5, ys[i], dt, size=9.5, weight=w)
        d.text(54, ys[i], amt, size=9.5, weight=w)

    # 왼쪽: 키워드가 가리키는 행
    marks = [(0, "UNBOUNDED PRECEDING"), (CUR - 2, "2 PRECEDING"), (CUR, "CURRENT ROW"),
             (CUR + 1, "1 FOLLOWING"), (len(ORDERS) - 1, "UNBOUNDED FOLLOWING")]
    for i, label in marks:
        d.text(24.5, ys[i], label, size=9.5, ha="right",
               color=P["accent"] if i == CUR else P["text"],
               weight="bold" if i == CUR else "normal")
        d.arrow(25.0, ys[i], 28.6, ys[i], color=P["edge"], lw=1.1)

    def bracket(x, i_top, i_bot, color):
        y1, y2 = ys[i_top] + 1.9, ys[i_bot] - 1.9
        ax.plot([x - 1.2, x, x, x - 1.2], [y1, y1, y2, y2], color=color, lw=2.0, zorder=6)
        return (y1 + y2) / 2

    # 오른쪽: 이동 평균(3행) 프레임과 누계 프레임
    ym = bracket(62.5, CUR - 2, CUR, P["accent"])
    d.text(64.5, ym + 1.6, "2 PRECEDING ~ CURRENT ROW", size=9.5, ha="left", color=P["accent"])
    d.text(64.5, ym - 1.8, "AVG(amount) = 40,000", size=9.5, ha="left", weight="bold")
    yr = bracket(88.0, 0, CUR, P["orange"])
    d.text(90.0, yr + 1.6, "UNBOUNDED PRECEDING\n~ CURRENT ROW", size=9.5, ha="left",
           color=P["orange"])
    d.text(90.0, yr - 3.6, "SUM(amount) = 200,000", size=9.5, ha="left", weight="bold")


diagram("08-window-frame", draw, w=13, h=6.4, xmax=112, ymax=57)
