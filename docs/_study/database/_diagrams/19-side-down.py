"""19장 1절: JOIN은 두 테이블의 칸을 옆으로 잇고, UNION ALL은 두 결과의 행을 아래로 붙이는 모습 (light/dark PNG)."""
from _common import ROW_H, diagram, table


def draw(d):
    P = d.P
    top, down = 38.4, 21.0
    d.text(1, top + 5.4, "JOIN은 옆으로", size=11.5, weight="bold", ha="left")
    table(d, 1, top, "orders", ("id", "member_id"), [("20418", "1042"), ("20417", "1044")], (8, 11))
    table(d, 28, top, "member", ("id", "name"), [("1042", "민지네 농장"), ("1044", "햇살농협")], (7, 13))
    table(d, 5, down, "이은 결과 2행", ("id", "member_id", "id", "name"),
          [("20418", "1042", "1042", "민지네 농장"), ("20417", "1044", "1044", "햇살농협")], (8, 11, 7, 13))
    for x1, x2 in ((10.5, 16), (38, 32.5)):
        d.arrow(x1, top - 3 * ROW_H - 0.6, x2, down + 3.4, lw=1.7)

    d.ax.plot([52.5, 52.5], [1.5, top + 6.4], color=P["edge"], lw=1.0, ls=(0, (3, 3)), zorder=1)
    d.text(57, top + 5.4, "UNION ALL은 아래로", size=11.5, weight="bold", ha="left")
    old = [("1042", "민지네 농장"), ("1043", "초록영농조합")]
    new = [("1045", "들꽃마을"), ("1046", "바람골농장")]
    table(d, 57, top, "오래된 손님", ("id", "name"), old, (7, 12))
    table(d, 80, top, "새 손님", ("id", "name"), new, (7, 12))
    table(d, 68.5, down, "붙인 결과 4행", ("id", "name"), old + new, (7, 12))
    for x1, x2 in ((66.5, 73.5), (89.5, 82.5)):
        d.arrow(x1, top - 3 * ROW_H - 0.6, x2, down + 3.4, lw=1.7)


diagram("19-side-down", draw, w=10, h=4.55, xmax=100, ymax=45.5)
