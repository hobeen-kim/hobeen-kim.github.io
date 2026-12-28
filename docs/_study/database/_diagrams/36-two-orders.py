"""36장 1절: 같은 두 컬럼을 순서만 바꿔 담은 인덱스에서 1042번 회원의 항목이 놓이는 자리 (light/dark PNG).

값은 shop_big의 실제 항목이다. 청록으로 칠한 곳이 1042번 회원의 최근 주문 다섯 건을 찾으며 읽은 자리다.
"""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

TOP = 36.8
LEFT = [
    ("1041", "2026-12-11 16:06", "988962"),
    ("1042", "2025-01-18 18:52", "24787"),
    "…",
    ("1042", "2026-03-14 21:37", "610237"),
    ("1042", "2026-04-11 09:57", "648579"),
    ("1042", "2026-04-14 04:10", "652424"),
    ("1042", "2026-05-25 21:13", "710550"),
    ("1042", "2026-11-28 12:47", "970653"),
    ("1043", "2025-02-20 10:17", "70276"),
]
RIGHT = [
    ("2026-04-14 04:10", "1042", "652424"),
    ("2026-04-14 04:11", "4297", "652425"),
    "…",
    ("2026-05-25 21:12", "10201", "710549"),
    ("2026-05-25 21:13", "1042", "710550"),
    ("2026-05-25 21:15", "3990", "710551"),
    "…",
    ("2026-11-28 12:46", "126598", "970652"),
    ("2026-11-28 12:47", "1042", "970653"),
]


def listing(d, x, title, head, rows, widths, who):
    """머리칸과 항목을 그리고 항목마다 가운데 y를 돌려준다. who는 회원 번호가 든 칸의 자리다."""
    P = d.P
    d.text(x, TOP + 2.0, title, size=11, ha="left")
    y, ys = TOP - ROW_H, []
    cx = x
    for w, s in zip(widths, head):
        cell(d, cx, y, w, s, P["gray"], size=9.5)
        cx += w
    for row in rows:
        y -= ROW_H
        cx = x
        if row == "…":
            d.text(x + sum(widths) / 2, y + ROW_H / 2, "…", size=12, color=P["dim"])
        else:
            mine = row[who] == "1042"
            for w, s in zip(widths, row):
                cell(d, cx, y, w, s, P["green"] if mine else P["bg"], color=None if mine else P["dim"])
                cx += w
        ys.append(y + ROW_H / 2)
    return ys


def draw(d):
    P = d.P
    w1, w2 = (11, 18, 9), (18, 11, 9)
    x1, x2 = 6, 58
    ly = listing(d, x1, "(member_id, ordered_at)", ("member_id", "ordered_at", "id"), LEFT, w1, 0)
    ry = listing(d, x2, "(ordered_at, member_id)", ("ordered_at", "member_id", "id"), RIGHT, w2, 1)

    # 왼쪽: 1042번이 끝나는 자리에서 거꾸로 다섯 개
    for i in range(3, 8):
        d.ax.add_patch(Rectangle((x1, ly[i] - ROW_H / 2), sum(w1), ROW_H, facecolor=P["accent"], alpha=0.38, edgecolor="none", zorder=3))
    d.ax.add_patch(Rectangle((x1, ly[7] - ROW_H / 2), sum(w1), ROW_H * 5, facecolor="none", edgecolor=P["accent"], lw=2.2, zorder=6))
    d.arrow(x1 - 2.6, ly[7] - 0.6, x1 - 2.6, ly[3] + 0.8, lw=2.2)

    # 오른쪽: 같은 회원의 항목 사이에 끼어 있는 남의 주문
    for i, n in ((2, "58,123개"), (6, "260,100개")):
        d.text(x2 + sum(w2) / 2 + 2.2, ry[i], n, size=9.5, color=P["dim"], ha="left")


diagram("36-two-orders", draw, w=10, h=4.12, xmax=100, ymax=41.2)
