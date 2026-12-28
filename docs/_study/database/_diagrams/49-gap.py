"""49장 4절: member_id 인덱스에서 1045번 자리의 틈을 잠그면 들꽃마을과 햇살농협의 새 주문이 함께 기다리는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

CW, Y = 9.5, 3.4                        # 항목의 폭과 아래쪽 y. 축 한 단위는 0.1인치다
ENTRIES = [(9, "1043", "20415"), (22, "1044", "20409"), (33, "1044", "20412"), (44, "1044", "20417"), (77, "1046", "20416")]
GAP = (44 + CW, 77)
NEW = [(10.7, 20.2, "초록영농조합", "1043", True), (45.5, 59.0, "햇살농협", "1044", False),
       (68.0, 71.5, "들꽃마을", "1045", False), (90.0, 89.6, "바람골농장", "1046", True)]


def draw(d):
    P = d.P
    d.text(1, Y + ROW_H * 1.5, "회원", size=9.5, color=P["dim"], ha="left")
    d.text(1, Y + ROW_H * 0.5, "주문", size=9.5, color=P["dim"], ha="left")
    d.text(52, 1.4, "member_id 인덱스", size=9.5, color=P["dim"])
    d.text(1, 20.0 + ROW_H, "새 주문", size=9.5, color=P["dim"], ha="left")
    d.ax.plot([7, 96], [Y + ROW_H] * 2, color=P["edge"], lw=1.2, zorder=1)
    for x, member, order in ENTRIES:
        cell(d, x, Y + ROW_H, CW, member, P["green"])
        cell(d, x, Y, CW, order, P["green"])

    x1, x2 = GAP
    d.ax.add_patch(Rectangle((x1, Y), x2 - x1, 2 * ROW_H, facecolor=P["bg"], edgecolor=P["orange"], lw=1.8, hatch="///", zorder=2))
    d.ax.text((x1 + x2) / 2, Y + ROW_H, "잠긴 틈", fontsize=10.5, color=P["text"], ha="center", va="center", zorder=6,
              bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"))

    top = 20.0
    for cx, tx, name, member, ok in NEW:
        color = P["accent"] if ok else P["orange"]
        d.text(cx, top + 2 * ROW_H + 1.6, name, size=10)
        cell(d, cx - CW / 2, top + ROW_H, CW, member, P["blue"])
        cell(d, cx - CW / 2, top, CW, "20419", P["blue"])
        d.arrow(cx, top - 0.3, tx, Y + 2 * ROW_H + 0.3, color=color, ls="-" if ok else "--")
        d.ax.text((cx + tx) / 2, 15.2, "들어간다" if ok else "기다린다", fontsize=9.5, color=P["text"], ha="center", va="center",
                  zorder=6, bbox=dict(boxstyle="square,pad=0.2", fc=P["bg"], ec="none"))


diagram("49-gap", draw, w=10, h=3.1, xmax=100, ymax=31)
