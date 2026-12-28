"""2장 3절: 모종 가게의 여섯 테이블과, 번호로 다른 테이블의 행을 가리키는 컬럼 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

RH = 3.0   # 컬럼 한 칸의 높이. 축 한 단위는 0.1인치다
W = 18.0
# 이름: (x, 위쪽 y, 행 수, 컬럼, 행을 짚는 컬럼의 수)
TABLES = {
    "member": (4, 47, "회원 6행", ("id", "name", "region", "email", "joined_on"), 1),
    "orders": (29, 47, "주문 13행", ("id", "member_id", "ordered_at", "status"), 1),
    "order_item": (54, 47, "담긴 상품 21행", ("order_id", "product_id", "qty", "price"), 2),
    "product": (79, 47, "상품 8행", ("id", "name", "kind", "price", "stock"), 1),
    "staff": (4, 22.4, "직원 8행", ("id", "name", "dept_id", "manager_id", "salary", "hired_on"), 1),
    "dept": (29, 22.4, "부서 4행", ("id", "name"), 1),
}


def draw(d):
    P = d.P
    at = {}
    for name, (x, top, count, cols, keys) in TABLES.items():
        d.text(x, top + 1.5, name, size=11, ha="left")
        d.text(x + W, top + 1.4, count, size=9, color=P["dim"], ha="right")
        for i, col in enumerate(cols):
            y = top - RH * (i + 1)
            d.ax.add_patch(Rectangle((x, y), W, RH, facecolor=P["blue"] if i < keys else P["chip"],
                                     edgecolor=P["edge"], linewidth=1.0, zorder=2))
            d.text(x + W / 2, y + RH / 2 - 0.1, col, size=9.5)
            at[name, col] = y + RH / 2

    def link(a, b, right):
        """a의 칸에서 b의 칸으로. right면 오른쪽 이웃을 가리킨다."""
        (ta, ca), (tb, cb) = a, b
        xa = TABLES[ta][0] + (W + 0.4 if right else -0.4)
        xb = TABLES[tb][0] + (-0.4 if right else W + 0.4)
        d.arrow(xa, at[ta, ca], xb, at[tb, cb], lw=1.7)

    link(("orders", "member_id"), ("member", "id"), False)
    link(("order_item", "order_id"), ("orders", "id"), False)
    link(("order_item", "product_id"), ("product", "id"), True)
    link(("staff", "dept_id"), ("dept", "id"), True)
    d.path([(3.7, at["staff", "manager_id"]), (1.2, at["staff", "manager_id"]),
            (1.2, at["staff", "id"]), (3.8, at["staff", "id"])], lw=1.7)

    d.ax.add_patch(Rectangle((54, 14.2), 4, 2.4, facecolor=P["blue"], edgecolor=P["edge"], linewidth=1.0))
    d.text(60, 15.4, "행 하나를 짚는 번호", size=9.5, color=P["dim"], ha="left")
    d.arrow(53.6, 10.6, 58.6, 10.6, lw=1.7)
    d.text(60, 10.6, "번호로 다른 행을 가리킨다", size=9.5, color=P["dim"], ha="left")


diagram("02-six-tables", draw, w=10, h=5.1, xmax=100, ymax=51)
