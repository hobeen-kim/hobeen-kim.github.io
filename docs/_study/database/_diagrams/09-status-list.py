"""9장 3절: 주문 상태로 쓸 수 있는 값의 목록을 적어 두는 세 자리 (light/dark PNG)."""
from _common import diagram, table

W = 30                       # 칸 하나의 폭. 칸은 셋이다


def draw(d):
    P = d.P
    panels = [(1, "ENUM"), (35, "CHECK"), (69, "목록 테이블")]
    for x, name in panels:
        d.text(x + W / 2, 33.4, name, size=12.5, weight="bold")
        table(d, x, 28, "orders", ("id", "status"), [("20417", "shipping"), ("20418", "paid")], (11, 19))
    for x in (33, 67):
        d.ax.plot([x, x], [1, 35], color=P["edge"], lw=0.9, ls=(0, (4, 4)))

    def listed(x, y, w, h, s, size=10):
        d.box(x, y, w, h, P["chip"], ec=P["accent"], lw=2.2)
        d.text(x + w / 2, y + h / 2, s, size=size)

    # ENUM: 컬럼의 타입 안에
    x = panels[0][0]
    listed(x, 3.2, W, 8.2, "status의 타입\npaid, shipping, done, canceled")
    d.arrow(x + 20.5, 11.8, x + 20.5, 17.2, lw=1.5)

    # CHECK: 테이블에 건 규칙 안에
    x = panels[1][0]
    listed(x, 3.2, W, 8.2, "orders에 건 규칙\nstatus IN (paid, shipping, …)")
    d.arrow(x + 20.5, 11.8, x + 20.5, 17.2, lw=1.5)

    # 목록 테이블: 다른 테이블의 행으로
    x = panels[2][0]
    table(d, x, 11.4, "", ("code", "label"), [("paid", "결제됨"), ("shipping", "배송 중")], (15, 15))
    from matplotlib.patches import Rectangle
    d.ax.add_patch(Rectangle((x, 0.9), 30, 7, facecolor="none", edgecolor=P["accent"], lw=2.4, zorder=6))
    d.text(x, 12.9, "order_status", size=10.5, ha="left")
    d.arrow(x + 20.5, 17.2, x + 20.5, 11.8, lw=1.5)
    d.text(x + 21.8, 14.5, "가리킨다", size=9, color=P["dim"], ha="left")


diagram("09-status-list", draw, w=10, h=3.6, xmax=100, ymax=36)
