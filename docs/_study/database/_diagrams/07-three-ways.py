"""7장 4절: 행 셋이 든 테이블을 DELETE, TRUNCATE, DROP으로 치운 뒤 남는 것 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram, table

HEAD = ("id", "member_id")
ROWS = [("1", "1042"), ("2", "1041"), ("3", "1046")]
W = (7, 12)


def draw(d):
    P = d.P
    top = 20.4
    xs = [1, 28, 54, 80]
    for x, s in zip(xs, ("처음", "DELETE", "TRUNCATE", "DROP")):
        d.text(x, 25.6, s, size=11, ha="left")

    # 처음: 행 셋
    table(d, xs[0], top, "restock_alert", HEAD, ROWS, W)
    d.text(xs[0] + 9.5, 2.6, "다음 번호 4", size=10, color=P["dim"])

    # DELETE: 테이블도, 행이 있던 자리도 남는다
    table(d, xs[1], top, "restock_alert", HEAD, [], W)
    for i in range(3):
        cell(d, xs[1], top - ROW_H * (i + 2), sum(W), "빈자리", P["bg"], color=P["dim"], ls=(0, (3, 3)))
    d.text(xs[1] + 9.5, 2.6, "다음 번호 4", size=10, color=P["accent"])

    # TRUNCATE: 새로 만든 빈 테이블
    table(d, xs[2], top, "restock_alert", HEAD, [], W)
    d.text(xs[2] + 9.5, 2.6, "다음 번호 1", size=10, color=P["accent"])

    # DROP: 아무것도 없다
    d.ax.add_patch(Rectangle((xs[3], top - ROW_H * 4), sum(W), ROW_H * 4, facecolor="none", edgecolor=P["edge"],
                             lw=1.2, ls=(0, (3, 3)), zorder=2))
    d.text(xs[3] + 9.5, top - ROW_H * 2, "테이블이 없다", size=10, color=P["dim"])

    d.ax.plot([23.7, 23.7], [1.6, 26.6], color=P["edge"], lw=1.0, zorder=1)


diagram("07-three-ways", draw, w=10, h=2.8, xmax=100, ymax=28)
