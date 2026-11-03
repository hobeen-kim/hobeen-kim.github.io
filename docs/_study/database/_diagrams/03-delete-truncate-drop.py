"""3장: DELETE, TRUNCATE, DROP을 실행한 뒤 테이블에 남는 것."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def dashed(d, x, y, w, h):
    d.ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6",
        linewidth=1.4, edgecolor=d.P["edge"], facecolor="none", linestyle="--"))


def table(d, x, top, w, rows, faded=()):
    """머리 행(id, title)과 데이터 행을 그린다. rows는 (id, title) 목록."""
    P = d.P
    d.box(x, top - 4, w, 4, P["gray"], lw=1.0)
    d.text(x + w * 0.28, top - 2, "id", size=9.5, weight="bold")
    d.text(x + w * 0.70, top - 2, "title", size=9.5, weight="bold")
    for i, (rid, title) in enumerate(rows):
        y = top - 8 - i * 4
        gone = rid in faded
        d.box(x, y, w, 4, P["chip"], lw=1.0, alpha=0.45 if gone else 1.0)
        color = P["dim"] if gone else P["text"]
        d.text(x + w * 0.28, y + 2, rid, size=9.5, color=color)
        d.text(x + w * 0.70, y + 2, title, size=9.5, color=color)
        if gone:
            d.ax.plot([x + 1.5, x + w - 1.5], [y + 2, y + 2], color=P["orange"], lw=1.6, zorder=6)


def draw(d):
    P = d.P
    panels = [
        (3, "DELETE ... WHERE id = 2", "blue"),
        (36, "TRUNCATE TABLE board", "green"),
        (69, "DROP TABLE board", "brown"),
    ]
    rows = [("1", "a"), ("2", "b"), ("3", "c")]
    w = 28
    for x, title, color in panels:
        d.box(x, 43, w, 5, P[color])
        d.text(x + w / 2, 45.5, title, size=10.5, weight="bold")

    tx, tw, top = 8, 18, 40
    # DELETE: 2번 행만 지워진다
    table(d, 3 + 5, top, tw, rows, faded=("2",))
    # TRUNCATE: 머리 행(구조)만 남는다
    table(d, 36 + 5, top, tw, [])
    dashed(d, 36 + 5, top - 16, tw, 12)
    d.text(36 + 5 + tw / 2, top - 10, "행 0개", size=9.5, color=P["dim"])
    # DROP: 테이블 자체가 없다
    dashed(d, 69 + 5, top - 16, tw, 16)
    d.text(69 + 5 + tw / 2, top - 8, "테이블 없음", size=10, color=P["dim"])

    labels = [
        (3, ["구조: 유지", "행: WHERE로 고른 것만 삭제", "다음 id: 4 (이어서 증가)",
             "롤백: 가능 (트랜잭션 안)"]),
        (36, ["구조: 유지", "행: 전부 삭제", "다음 id: 1 (MySQL)",
              "롤백: MySQL 불가, PostgreSQL 가능"]),
        (69, ["구조: 삭제", "행: 전부 삭제", "다음 id: 테이블과 함께 사라짐",
              "롤백: MySQL 불가, PostgreSQL 가능"]),
    ]
    for x, lines in labels:
        for i, s in enumerate(lines):
            d.text(x + 1, 19 - i * 4.4, s, size=9.2, ha="left",
                   color=P["text"] if i == 3 else P["dim"])


diagram("03-delete-truncate-drop", draw, w=12, h=6, xmax=100, ymax=50)
