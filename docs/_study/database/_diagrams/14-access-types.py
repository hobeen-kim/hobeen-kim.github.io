"""14장: type 값별로 인덱스(또는 테이블)의 어느 부분을 읽는지 (light/dark PNG)."""
from matplotlib.patches import Patch

from _common import diagram

N_INDEX = 24   # 인덱스 리프는 테이블보다 작다
N_TABLE = 32
CELL = 1.75

# (type, 칸 종류, 읽는 칸 범위, 예시 조건, 읽는 양)
ROWS = [
    ("const", "index", (11, 12), "WHERE id = 42", "1행"),
    ("eq_ref", "index", (6, 7), "JOIN ... ON c.id = o.customer_id", "앞 테이블 행마다 1행"),
    ("ref", "index", (9, 12), "WHERE customer_id = 42", "같은 값 11행"),
    ("range", "index", (7, 15), "WHERE customer_id BETWEEN 40 AND 50", "한 구간 120행"),
    ("index", "index", (0, N_INDEX), "SELECT customer_id FROM orders", "인덱스 전체"),
    ("ALL", "table", (0, N_TABLE), "인덱스 없는 컬럼 조건", "테이블 전체"),
]


def draw(d):
    P = d.P
    top, step = 47, 7.6
    for i, (name, kind, (a, b), cond, amount) in enumerate(ROWS):
        y = top - i * step
        d.text(7, y + 2.2, name, size=12.5, color=P["accent"], weight="bold")
        n = N_INDEX if kind == "index" else N_TABLE
        base = P["blue"] if kind == "index" else P["brown"]
        h = 3.4 if kind == "index" else 4.4
        yy = y + 2.2 - h / 2
        for k in range(n):
            hot = a <= k < b
            d.box(14 + k * CELL, yy, CELL - 0.35, h, base,
                  ec=P["orange"] if hot else None, lw=2.0 if hot else 0.6, r=0.004)
        # 읽는 범위 밑줄
        x1, x2 = 14 + a * CELL, 14 + b * CELL - 0.35
        d.ax.plot([x1, x2], [yy - 0.9, yy - 0.9], color=P["orange"], lw=3.2,
                  solid_capstyle="butt", zorder=4)
        if name == "eq_ref":
            d.text(14 + 6.5 * CELL, yy + h + 1.4, "× 앞 테이블 행 수", size=8.5, color=P["orange"])
        d.text(73, y + 3.4, cond, size=9.4, ha="left")
        d.text(73, y + 0.9, amount, size=9.4, ha="left", color=P["dim"])

    handles = [
        Patch(facecolor=P["blue"], edgecolor=P["edge"], label="인덱스 리프"),
        Patch(facecolor=P["brown"], edgecolor=P["edge"], label="테이블 페이지"),
        Patch(facecolor="none", edgecolor=P["orange"], linewidth=2.0, label="읽는 부분"),
    ]
    d.ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.12, -0.01), ncol=3,
                fontsize=9.5, framealpha=0.0, labelcolor=P["dim"])


diagram("14-access-types", draw, w=12, h=6.2, xmax=100, ymax=52)
