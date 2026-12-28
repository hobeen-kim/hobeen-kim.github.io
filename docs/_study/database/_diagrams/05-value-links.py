"""5장 4절: 여섯 테이블에서 행 하나씩을 세로로 세워, 같은 값끼리 이어지는 다섯 자리를 보인 그림 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

KW, VW = 10.2, 10.6      # 이름 칸과 값 칸의 폭
CARD = KW + VW
XS = [0.8 + i * (CARD + 5.07) for i in range(4)]
TOP, LOW = 32.6, 15.2    # 윗줄(주문 쪽)과 아랫줄(직원 쪽)의 꼭대기

CARDS = {  # 이름: (열, 꼭대기, 제목, [(컬럼, 값)])
    "member": (0, TOP, "member", [("id", "1042"), ("name", "민지네 농장"), ("region", "전북")]),
    "orders": (1, TOP, "orders", [("id", "20418"), ("member_id", "1042"), ("status", "paid")]),
    "item": (2, TOP, "order_item", [("order_id", "20418"), ("product_id", "1"), ("qty", "100")]),
    "product": (3, TOP, "product", [("id", "1"), ("name", "토마토 모종"), ("price", "1200")]),
    "dept": (0, LOW, "dept", [("id", "2"), ("name", "재배")]),
    "junho": (1, LOW, "staff", [("id", "3"), ("name", "준호"), ("dept_id", "2"), ("manager_id", "1")]),
    "yujin": (2, LOW, "staff", [("id", "1"), ("name", "유진"), ("dept_id", "NULL"), ("manager_id", "NULL")]),
}
LINKS = [("orders", "member_id", "member", "id"), ("item", "order_id", "orders", "id"),
         ("item", "product_id", "product", "id"), ("junho", "dept_id", "dept", "id"),
         ("junho", "manager_id", "yujin", "id")]


def draw(d):
    P = d.P
    mid = {}
    for key, (col, top, title, pairs) in CARDS.items():
        x = XS[col]
        d.text(x, top + 1.5, title, size=10.5, ha="left")
        for i, (name, value) in enumerate(pairs):
            y = top - ROW_H * (i + 1)
            cell(d, x, y, KW, name, P["gray"], size=9.5)
            cell(d, x + KW, y, VW, value, P["bg" if value == "NULL" else "blue"])
            mid[key, name] = y + ROW_H / 2
    for a, fk, b, pk in LINKS:
        xa, xb = XS[CARDS[a][0]], XS[CARDS[b][0]]
        ya, yb = mid[a, fk], mid[b, pk]
        if xa > xb:
            d.arrow(xa - 0.3, ya, xb + CARD + 0.4, yb, lw=1.8)
        else:
            d.arrow(xa + CARD + 0.3, ya, xb - 0.4, yb, lw=1.8)
        for x, y in ((xa, ya), (xb, yb)):
            d.ax.add_patch(Rectangle((x + KW, y - ROW_H / 2), VW, ROW_H, facecolor="none",
                                     edgecolor=P["accent"], lw=2.4, zorder=6))


diagram("05-value-links", draw, w=10, h=3.62, xmax=100, ymax=36.2)
