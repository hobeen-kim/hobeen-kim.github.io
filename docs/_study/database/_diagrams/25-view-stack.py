"""25장 5절: 뷰를 두 겹 거치면 모든 주문의 합계를 낸 뒤 한 회원을 고르고, 바로 구하면 먼저 고른 뒤 더하는 모습 (light/dark PNG)."""
from _common import diagram, badge

H = 5.6   # 상자 높이. 폭은 다루는 주문의 양을 어림해 달리한다


def lane(d, cx, title, steps):
    P = d.P
    d.text(cx, 29.6, title, size=10.5)
    y = 21.0
    for n, (w, color, s) in enumerate(steps, 1):
        d.box(cx - w / 2, y, w, H, P[color])
        d.text(cx, y + H / 2, s, size=10)
        if n < len(steps):
            d.arrow(cx, y - 0.3, cx, y - 3.1, lw=1.8)
        if color != "gray":
            badge(d, cx - w / 2, y + H, n)
        y -= H + 3.6


def draw(d):
    P = d.P
    lane(d, 28, "뷰를 두 겹 거칠 때", [
        (52, "purple", "order_amount\n주문 970,779건의 합계를 모두 낸다"),
        (30, "purple", "member_amount\n1042번의 21건만 골라 더한다"),
        (22, "gray", "1042번 회원 한 행"),
    ])
    lane(d, 79, "테이블에서 바로 구할 때", [
        (30, "blue", "orders\n1042번의 주문 21건을 고른다"),
        (30, "blue", "order_item\n그 21건의 상품만 더한다"),
        (22, "gray", "1042번 회원 한 행"),
    ])
    d.ax.plot([58.8, 58.8], [2.0, 30.4], color=P["edge"], lw=1.0, zorder=1)


diagram("25-view-stack", draw, w=10, h=3.15, xmax=100, ymax=31.5)
