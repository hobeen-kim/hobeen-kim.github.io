"""43장 1절: 주문 셋에 이름을 붙이는 중첩 루프. 안쪽인 회원에 인덱스가 없을 때와 있을 때 읽는 자리 (light/dark PNG).

읽은 회원의 행은 청록으로 칠한다. 작은 가게 shop의 최근 주문 셋과 회원 여섯이다.
"""
from matplotlib.patches import Rectangle

from _common import ROW_H, badge, diagram, table

TOP = 27.0
ORDERS = [("20418", "1042"), ("20417", "1044"), ("20416", "1046")]
MEMBER = [("1041", "언덕농원"), ("1042", "민지네 농장"), ("1043", "초록영농조합"),
          ("1044", "햇살농협"), ("1045", "들꽃마을"), ("1046", "바람골농장")]
W_O, W_M = (7.2, 9.6), (6.6, 13.4)


def read(d, x, w, y0, y1):
    """읽은 자리: y0(위)부터 y1(아래)까지 청록으로 덮는다."""
    d.ax.add_patch(Rectangle((x, y1), w, y0 - y1, facecolor=d.P["accent"], alpha=0.38, edgecolor="none", zorder=3))
    d.ax.add_patch(Rectangle((x, y1), w, y0 - y1, facecolor="none", edgecolor=d.P["accent"], lw=2.2, zorder=6))


def draw(d):
    P = d.P
    for x0, title, indexed in ((1, "회원에 인덱스가 없을 때", False), (53, "기본 키로 찾을 때", True)):
        d.text(x0, TOP + 5.6, title, size=11.5, ha="left")
        oy = table(d, x0, TOP, "orders", ("id", "member_id"), ORDERS, W_O)
        xm = x0 + 26.4
        wanted = [no for _, no in ORDERS]
        my = table(d, xm, TOP, "member", ("id", "name"), MEMBER, W_M,
                   dim=[i for i, (no, _) in enumerate(MEMBER) if indexed and no not in wanted])
        right = x0 + sum(W_O)
        if indexed:
            bx, bw = right + 3.2, 3.6
            d.box(bx, my[-1] - ROW_H / 2, bw, my[0] - my[-1] + ROW_H, P["green"], lw=1.0, r=0.01)
            d.text(bx + bw / 2, my[0] + ROW_H / 2 + 1.5, "기본 키", size=9.5)
            for n, (_, no) in enumerate(ORDERS):
                y = my[[m for m, _ in MEMBER].index(no)]
                d.arrow(right + 0.2, oy[n], bx, oy[n], lw=1.7, style="-")
                d.ax.plot([bx, bx + bw], [oy[n], y], color=P["accent"], lw=1.7, zorder=4)
                d.arrow(bx + bw, y, xm, y, lw=1.7)
                read(d, xm, sum(W_M), y + ROW_H / 2, y - ROW_H / 2)
        else:
            read(d, xm, sum(W_M), my[0] + ROW_H / 2, my[-1] - ROW_H / 2)
            for n in range(3):
                x = right + 3.4 + n * 2.5
                d.arrow(x, my[0] + 0.9, x, my[-1] - 1.2, lw=1.9)
                badge(d, x, my[0] + 2.4, n + 1)
                badge(d, right + 0.9, oy[n], n + 1)
        d.text(xm + sum(W_M), 1.2, "읽은 회원 3행" if indexed else "읽은 회원 6행씩 세 번, 18행", size=10.5, ha="right")


diagram("43-nested-loop", draw, w=10, h=3.5, xmax=100, ymax=35)
