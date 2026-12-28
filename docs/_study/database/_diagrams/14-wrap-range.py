"""14장 5절: 컬럼을 함수로 감싸면 30만 행을 모두 읽고, 범위로 적으면 하루치만 읽는 차이 (light/dark PNG).

읽은 자리는 청록으로 칠한다. 읽은 행 수는 주문 30만 행에 ordered_at 인덱스를 만들고 Handler_read로 잰 값이다.
12월 8일은 앞에서 94.6%쯤에 있다. 하루치는 0.5%뿐이라 보이도록 넓혀 그렸다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, X1 = 1, 82
S0, S1 = 76.6, 78.8  # 12월 8일의 자리
H = 4.6


def draw(d):
    P = d.P
    for y, query, note, read, n in (
            (17.8, "DATE(ordered_at) = '2026-12-08'", "하나씩 날짜를 뽑아 견준다", True, "300,000"),
            (3.2, "ordered_at >= '2026-12-08' AND ordered_at < '2026-12-09'", "읽지 않는다", False, "1,393")):
        d.text(X0, y + H + 2.4, query, size=11, ha="left")
        d.ax.add_patch(Rectangle((X0, y), X1 - X0, H, facecolor=P["accent"] if read else P["bg"], edgecolor=P["accent"] if read else P["edge"],
                                 lw=1.0, ls="-" if read else (0, (4, 4)), zorder=2))
        d.ax.add_patch(Rectangle((S0, y), S1 - S0, H, facecolor=P["accent"], edgecolor=P["accent"], lw=1.0, zorder=3))
        if read:
            for x in (S0, S1):
                d.ax.plot([x, x], [y, y + H], color=P["bg"], lw=2.0, zorder=5)
        d.text((X0 + S0) / 2, y + H / 2 - 0.1, note, size=10.5, color=P["bg"] if read else P["dim"])
        d.text(X0, y - 1.8, "5월 18일", size=9, color=P["dim"], ha="left")
        d.text((S0 + S1) / 2, y - 1.8, "12월 8일", size=9, color=P["dim"])
        d.text(X1 + 1.8, y + H / 2 - 0.1, f"읽은 행 {n}", size=10.5, ha="left")


diagram("14-wrap-range", draw, w=10, h=2.65, xmax=100, ymax=26.5)
