"""CH5 1절 물리 삭제와 논리 삭제: 전략 선택 흐름과 결과 행 (light/dark PNG)."""
from _common import diagram, FancyBboxPatch

CELL_H = 3.4


def mini_table(d, x, y, rows, w_id=6.5, w_flag=11.5):
    """rows: [(id, is_deleted 글자, 상태)] 상태: None | 'gone' | 'soft'. y는 머리칸 위쪽."""
    P = d.P
    d.box(x, y - CELL_H, w_id, CELL_H, P["gray"], lw=1.0)
    d.text(x + w_id / 2, y - CELL_H / 2, "id", size=8.6, weight="bold")
    d.box(x + w_id, y - CELL_H, w_flag, CELL_H, P["gray"], lw=1.0)
    d.text(x + w_id + w_flag / 2, y - CELL_H / 2, "is_deleted", size=8.6, weight="bold")
    for i, (rid, flag, state) in enumerate(rows):
        yy = y - CELL_H * (i + 2)
        if state == "gone":
            d.ax.add_patch(FancyBboxPatch(
                (x, yy), w_id + w_flag, CELL_H, boxstyle="round,pad=0.02,rounding_size=0.6",
                linewidth=1.4, edgecolor=P["orange"], facecolor=P["bg"], linestyle="--"))
            d.text(x + (w_id + w_flag) / 2, yy + CELL_H / 2, "42번 행이 사라짐", size=8.4,
                   color=P["orange"])
            continue
        ec = P["orange"] if state == "soft" else None
        lw = 1.6 if state == "soft" else 1.0
        d.box(x, yy, w_id, CELL_H, P["chip"], ec=ec, lw=lw)
        d.box(x + w_id, yy, w_flag, CELL_H, P["chip"], ec=ec, lw=lw)
        col = P["orange"] if state == "soft" else None
        d.text(x + w_id / 2, yy + CELL_H / 2, rid, size=8.6, color=col)
        d.text(x + w_id + w_flag / 2, yy + CELL_H / 2, flag, size=8.6, color=col,
               weight="bold" if state == "soft" else "normal")


def draw(d):
    P = d.P
    # 시작과 선택
    d.box(1, 22, 13, 7, P["blue"])
    d.text(7.5, 25.5, "DELETE 요청", size=10.5, weight="bold")
    d.arrow(14.2, 25.5, 19.3, 25.5)
    d.box(19.5, 21.5, 13, 8, P["purple"])
    d.text(26, 25.5, "전략 선택", size=10.5, weight="bold")

    # 물리 삭제 갈래
    d.ax.plot([26, 26], [29.7, 41.5], color=P["orange"], lw=1.8, zorder=4)
    d.arrow(25.9, 41.5, 37.8, 41.5, color=P["orange"])
    d.text(27, 35.5, "물리 삭제", size=9.6, color=P["orange"], weight="bold", ha="left")
    d.box(38, 37, 22, 9, P["brown"])
    d.text(49, 41.5, "DELETE FROM table\nWHERE id = ?", size=9.4)
    d.arrow(60.2, 41.5, 66.3, 41.5, color=P["orange"])
    mini_table(d, 66.5, 49, [("40", "false", None), ("41", "false", None),
                             ("42", "", "gone"), ("43", "false", None)])
    d.text(87, 41.5, "행 제거됨", size=10, weight="bold", ha="left")

    # 논리 삭제 갈래
    d.ax.plot([26, 26], [21.3, 10], color=P["accent"], lw=1.8, zorder=4)
    d.arrow(25.9, 10, 37.8, 10, color=P["accent"])
    d.text(27, 15.5, "논리 삭제", size=9.6, color=P["accent"], weight="bold", ha="left")
    d.box(38, 4, 22, 12, P["green"])
    d.text(49, 10, "UPDATE table\nSET is_deleted = true\nWHERE id = ?", size=9.4)
    d.arrow(60.2, 10, 66.3, 10, color=P["accent"])
    mini_table(d, 66.5, 19, [("40", "false", None), ("41", "false", None),
                             ("42", "true", "soft"), ("43", "false", None)])
    d.text(87, 13.5, "행 유지\n조회 불가", size=10, weight="bold", ha="left")
    d.arrow(91, 9.6, 91, 6.4, color=P["accent"])
    d.box(85.5, 1.2, 13.5, 5, P["chip"], ec=P["accent"], lw=1.4)
    d.text(92.25, 3.7, "감사 이력 보존", size=9.4, color=P["accent"], weight="bold")


diagram("05-delete-strategy", draw, w=13, h=6.5, xmax=100, ymax=50)
