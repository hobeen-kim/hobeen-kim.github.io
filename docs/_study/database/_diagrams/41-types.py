"""41장 2절: type마다 인덱스나 테이블의 어디를 읽는지. 청록으로 칠한 칸이 읽는 자리다 (light/dark PNG).

칸의 수는 모양만 보인 것이고, 오른쪽의 rows는 shop_big에서 EXPLAIN으로 얻은 값이다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

CELL, GAP, X0 = 1.55, 0.34, 15.5
N_INDEX, N_TABLE = 22, 28

ROWS = [
    ("const", "index", [12], "1042번 회원", "1"),
    ("eq_ref", "index", [5, 11, 17], "주문마다 그 회원", "한 번에 1"),
    ("ref", "index", [9, 10], "1042번의 주문", "21"),
    ("range", "index", list(range(16, 22)), "마지막 주문 100건", "100"),
    ("index", "index", list(range(N_INDEX)), "회원의 수 세기", "298,685"),
    ("ALL", "table", list(range(N_TABLE)), "재고가 적은 상품", "1,000"),
]


def draw(d):
    P = d.P
    d.text(71, 40.6, "가게의 쿼리", size=9.8, color=P["dim"], ha="left")
    d.text(99, 40.6, "rows", size=9.8, color=P["dim"], ha="right")
    y = 34.4
    for name, kind, hot, query, rows in ROWS:
        n, base, where = (N_INDEX, P["green"], "인덱스") if kind == "index" else (N_TABLE, P["blue"], "테이블")
        d.text(7.4, y + 1.9, name, size=11.5, ha="right")
        d.text(14.2, y + 1.9, where, size=9.3, color=P["dim"], ha="right")
        for k in range(n):
            d.ax.add_patch(Rectangle((X0 + k * (CELL + GAP), y), CELL, 3.9, facecolor=P["accent"] if k in hot else base,
                                     edgecolor=P["edge"], lw=0.7, zorder=3))
        d.text(71, y + 1.9, query, size=10.5, ha="left")
        d.text(99, y + 1.9, rows, size=10.5, ha="right")
        y -= 6.5


diagram("41-types", draw, w=10, h=4.25, xmax=100, ymax=42.5)
